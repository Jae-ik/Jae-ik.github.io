#!/usr/bin/env python3
"""데일리 레이더 - 무료 게임 공식 소스 수집 스크립트.

에픽게임즈 스토어의 무료 게임 프로모션 JSON과 스팀 스토어의 100% 할인 검색/앱 정보를
수집해 data/deals.json(진행 중·예정)과 data/history.json(종료 기록)을 만든다.

원칙:
- 공식 URL이 확인된 항목만 게시한다.
- 가격·기간은 공식 응답(원화/KST 변환)만 사용한다.
- 기간이 확인되지 않은 항목은 제외하고 로그에 남긴다.
- 수집에 실패한 소스는 마지막 정상 데이터를 유지하고 stale 로 표시한다.
- 커버 이미지는 static/covers/에 내려받아 640×360으로 줄여 둔다(외부 CDN 핫링크 의존 제거).
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
COVER_DIR = BASE / "static" / "covers"
COVER_TARGET = (640, 360)
COVER_MIN_BYTES = 5_000
COVER_MAX_ORIGINAL = 700_000  # Pillow 없이 원본을 그대로 쓸 때 허용하는 최대 크기

KST = timezone(timedelta(hours=9))

EPIC_API = (
    "https://store-site-backend-static.ak.epicgames.com/freeGamesPromotions"
    "?locale=ko&country=KR&allowCountries=KR"
)
EPIC_FREE_PAGE = "https://store.epicgames.com/ko/free-games"
STEAM_SEARCH = (
    "https://store.steampowered.com/search/results/"
    "?specials=1&maxprice=free&infinite=1&cc=kr&l=koreana"
)
STEAM_APPDETAILS = "https://store.steampowered.com/api/appdetails?appids={appid}&cc=kr&l=koreana"
STEAM_APP_PAGE = "https://store.steampowered.com/app/{appid}/?cc=kr&l=koreana"

BOT_UA = "DailyRadarBot/1.0 (+https://github.com/Jae-ik/Jae-ik.github.io; kimji0129s@gmail.com)"
BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

MAX_STEAM_ITEMS = 24
REQUEST_TIMEOUT = 40


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def now_kst() -> datetime:
    return datetime.now(KST).replace(microsecond=0)


def iso(dt: datetime | None) -> str | None:
    return dt.astimezone(KST).isoformat(timespec="seconds") if dt else None


def parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    # '[]' 같은 깨진 값 방어
    if not re.match(r"^\d{4}-\d{2}-\d{2}", text):
        return None
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(KST)


def won(n: int | None) -> str | None:
    if n is None:
        return None
    return f"₩{n:,}"


def http_get(url: str, ua: str = BOT_UA, retries: int = 2) -> tuple[int, bytes]:
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": ua,
                "Accept": "application/json, text/html, */*",
                "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.6",
                "Accept-Encoding": "gzip",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as res:
                raw = res.read()
                if res.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
                return res.status, raw
        except urllib.error.HTTPError as exc:
            last_error = exc
            if exc.code in (403, 429) and attempt == 0:
                time.sleep(2)
                continue
            if exc.code >= 500 and attempt < retries:
                time.sleep(2 * (attempt + 1))
                continue
            return exc.code, b""
        except (urllib.error.URLError, TimeoutError) as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(2 * (attempt + 1))
                continue
    print(f"[warn] 요청 실패: {url} ({last_error})", file=sys.stderr)
    return 0, b""


def slugify(text: str) -> str:
    s = text.lower()
    s = s.replace("'", "").replace("’", "")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return re.sub(r"-{2,}", "-", s).strip("-")[:70]


def load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


# --------------------------------------------------------------------------- #
# cover images (외부 CDN 핫링크 대신 로컬 사본 사용)
# --------------------------------------------------------------------------- #
def sniff_image_ext(raw: bytes) -> str | None:
    if raw[:3] == b"\xff\xd8\xff":
        return "jpg"
    if raw[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
        return "webp"
    if raw[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    return None


def crop_16_9(image):
    """가운데를 기준으로 16:9로 자른다. CSS object-fit:cover와 같은 결과."""
    width, height = image.size
    target = 16 / 9
    if width / height > target:
        new_width = max(1, int(height * target))
        left = (width - new_width) // 2
        return image.crop((left, 0, left + new_width, height))
    new_height = max(1, int(width / target))
    top = (height - new_height) // 2
    return image.crop((0, top, width, top + new_height))


def cover_name(deal: dict) -> str:
    url = deal.get("cover_url") or ""
    stem = f"{deal.get('source', 'game')}-{deal.get('slug') or deal.get('key') or 'cover'}"
    stem = re.sub(r"[^a-z0-9-]+", "-", stem.lower()).strip("-")[:56] or "game-cover"
    digest = hashlib.sha1(url.encode("utf-8")).hexdigest()[:8]
    return f"{stem}-{digest}.jpg"


def load_pillow():
    """커버 축소용 Pillow를 확보한다.

    없으면 임시 폴더에 설치해 본다(CI에서 워크플로를 고치지 않아도 되게).
    설치도 안 되면 None을 돌려주고 호출부가 원본·외부 URL로 물러난다.
    """
    try:
        from PIL import Image  # type: ignore

        return Image
    except ImportError:
        pass
    target = Path(tempfile.gettempdir()) / "daily-radar-pil"
    if target.exists():
        sys.path.insert(0, str(target))
        try:
            from PIL import Image  # type: ignore

            return Image
        except ImportError:
            sys.path.remove(str(target))
    print("[cover] Pillow 없음 — 축소용으로 설치를 시도합니다")
    try:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "--quiet",
                "--disable-pip-version-check",
                "--target",
                str(target),
                "pillow",
            ],
            check=True,
            timeout=240,
            stdout=subprocess.DEVNULL,
        )
        sys.path.insert(0, str(target))
        from PIL import Image  # type: ignore

        return Image
    except Exception as exc:  # noqa: BLE001 - 축소 불가해도 수집은 계속한다
        print(f"[warn] Pillow 확보 실패, 원본/외부 URL로 대체: {exc}")
        return None


def cache_cover(deal: dict) -> str | None:
    """커버를 내려받아 static/covers/에 저장하고 웹 경로를 돌려준다.

    이미 같은 URL의 사본이 있으면 다시 받지 않는다. 실패하면 None을 돌려
    빌더가 활자 폴백을 쓰게 한다(깨진 이미지 아이콘이 나오지 않는다).
    """
    url = (deal.get("cover_url") or "").strip()
    if not url.startswith("http"):
        return None
    name = cover_name(deal)
    path = COVER_DIR / name
    if path.exists() and path.stat().st_size > COVER_MIN_BYTES:
        return f"/assets/covers/{name}"

    status, raw = http_get(url, ua=BROWSER_UA, retries=1)
    if status != 200 or len(raw) < COVER_MIN_BYTES:
        print(f"[warn] 커버 내려받기 실패({status}): {url}")
        return None
    source_ext = sniff_image_ext(raw)
    if not source_ext:
        print(f"[warn] 커버 형식 확인 불가: {url}")
        return None

    data: bytes | None = None
    out_ext = "jpg"
    Image = load_pillow()
    if Image is not None:
        try:
            with Image.open(io.BytesIO(raw)) as image:
                image = crop_16_9(image.convert("RGB"))
                image = image.resize(COVER_TARGET, Image.LANCZOS)
                buffer = io.BytesIO()
                image.save(buffer, "JPEG", quality=82, optimize=True, progressive=True)
                data = buffer.getvalue()
        except Exception as exc:  # noqa: BLE001 - 변환 실패는 폴백으로 처리
            print(f"[warn] 커버 변환 실패({exc}): {url}")
            data = None
    if data is None:
        # Pillow가 없으면 원본을 그대로 쓸 수 있는 경우에만 보관한다.
        if source_ext != "jpg" or len(raw) > COVER_MAX_ORIGINAL:
            print(f"[warn] 커버 축소 불가 — 외부 URL 유지: {url}")
            return None
        data = raw

    COVER_DIR.mkdir(parents=True, exist_ok=True)
    path = COVER_DIR / (name if out_ext == "jpg" else name.rsplit(".", 1)[0] + "." + out_ext)
    path.write_bytes(data)
    print(f"[cover] {path.name} ({len(data) // 1024}KB)")
    return f"/assets/covers/{path.name}"


def prune_covers(used: set[str]) -> None:
    """지금 게시 중인 게임이 쓰지 않는 커버 파일을 지운다(저장소 비대화 방지)."""
    if not COVER_DIR.exists():
        return
    removed = 0
    for file in COVER_DIR.glob("*"):
        if file.is_file() and file.name not in used:
            file.unlink()
            removed += 1
    if removed:
        print(f"[cover] 사용하지 않는 커버 {removed}개 정리")


# --------------------------------------------------------------------------- #
# Epic Games Store
# --------------------------------------------------------------------------- #
def epic_key(element: dict) -> str:
    for mapping in element.get("offerMappings") or []:
        if mapping.get("pageSlug"):
            return mapping["pageSlug"]
    for mapping in (element.get("catalogNs") or {}).get("mappings") or []:
        if mapping.get("pageSlug"):
            return mapping["pageSlug"]
    return element.get("urlSlug") or element.get("id", "")


def epic_free_windows(element: dict) -> list[dict]:
    """0% 할인(무료) 프로모션 창만 뽑는다."""
    promotions = element.get("promotions") or {}
    windows: list[dict] = []
    groups = []
    groups += promotions.get("promotionalOffers") or []
    groups += promotions.get("upcomingPromotionalOffers") or []
    for group in groups:
        for offer in group.get("promotionalOffers") or []:
            setting = offer.get("discountSetting") or {}
            if setting.get("discountType") == "PERCENTAGE" and setting.get("discountPercentage") == 0:
                windows.append(offer)
    return windows


def epic_cover(element: dict) -> str | None:
    """공식 표지 이미지 — 가로형(keyImages) 우선, 없으면 썸네일."""
    by_type: dict[str, str] = {}
    for image in element.get("keyImages") or []:
        url = (image.get("url") or "").strip()
        if url.startswith("http"):
            by_type.setdefault(image.get("type") or "", url)
    for key in ("OfferImageWide", "DieselStoreFrontWide", "Thumbnail", "OfferImageTall"):
        if by_type.get(key):
            return by_type[key]
    return next(iter(by_type.values()), None)


def fetch_epic(now: datetime) -> list[dict]:
    status, raw = http_get(EPIC_API)
    if status != 200 or not raw:
        raise RuntimeError(f"에픽 API 응답 {status}")
    payload = json.loads(raw.decode("utf-8", errors="replace"))
    elements = payload["data"]["Catalog"]["searchStore"]["elements"]
    deals: list[dict] = []
    for element in elements:
        windows = epic_free_windows(element)
        if not windows:
            continue
        key = epic_key(element)
        title = (element.get("title") or "").strip()
        price = ((element.get("price") or {}).get("totalPrice") or {})
        original = price.get("originalPrice")
        original = int(original) if isinstance(original, (int, float)) else None
        if original == 0:
            original = None
        is_mystery = "mystery game" in title.lower()
        page_slug = key if key and not key.startswith("holidaysale-mystery") else ""
        official_url = f"https://store.epicgames.com/ko/p/{page_slug}" if page_slug else EPIC_FREE_PAGE
        for window in windows:
            start = parse_dt(window.get("startDate"))
            end = parse_dt(window.get("endDate"))
            if not start or not end or end <= start:
                print(f"[skip] 에픽 기간 확인 불가: {title}")
                continue
            if now >= end:
                continue  # 지난 창은 history 담당
            status_name = "active" if start <= now < end else "upcoming"
            deal = {
                "id": f"epic:{key}:{start.strftime('%Y%m%d')}",
                "key": key,
                "source": "epic",
                "store_name": "에픽게임즈 스토어",
                "slug": slugify(key) or f"epic-{element.get('id', '')[:8]}",
                "title": title,
                "title_original": title,
                "kind": "mystery" if is_mystery else "game",
                "status": status_name,
                "start_kst": iso(start),
                "end_kst": iso(end),
                "price_krw": original,
                "price_text": won(original),
                "cover_url": epic_cover(element),
                "official_url": official_url,
                "official_label": "에픽게임즈 스토어" if page_slug else "에픽게임즈 무료 게임 페이지",
                "official_description": (element.get("description") or "").strip() or None,
                "publisher": (
                    None
                    if ((element.get("seller") or {}).get("name") or "")
                    .lower()
                    .startswith("epic dev test")
                    else ((element.get("seller") or {}).get("name") or None)
                ),
                "platforms": ["PC"],
                "korean_support": None,
                "base_game": None,
                "verified_at": iso(now),
                "source_name": "Epic Games Store freeGamesPromotions (KR)",
            }
            deals.append(deal)
    return deals


# --------------------------------------------------------------------------- #
# Steam
# --------------------------------------------------------------------------- #
def steam_search_appids() -> list[tuple[int, str]]:
    status, raw = http_get(STEAM_SEARCH, ua=BROWSER_UA)
    if status != 200 or not raw:
        raise RuntimeError(f"스팀 검색 응답 {status}")
    html = raw.decode("utf-8", errors="replace")
    payload = json.loads(html) if html.lstrip().startswith("{") else None
    body = payload.get("results_html", "") if payload else html
    found: list[tuple[int, str]] = []
    for block in re.split(r'<a href="https://store\.steampowered\.com/app/', body)[1:]:
        m = re.search(r'(\d+)', block)
        if not m:
            continue
        appid = int(m.group(1))
        t = re.search(r'<span class="title">([^<]+)</span>', block)
        name = (t.group(1) if t else "").strip()
        if appid not in [a for a, _ in found]:
            found.append((appid, name))
    return found[:MAX_STEAM_ITEMS]


def steam_korean_support(html: str) -> dict | None:
    m = re.search(r">\s*한국어\s*</td>(.*?)</tr>", html, re.S)
    if not m:
        return None
    cells = re.findall(r'<td class="checkcol">(.*?)</td>', m.group(1), re.S)
    if len(cells) < 3:
        return None
    return {
        "interface": "<span" in cells[0],
        "voice": "<span" in cells[1],
        "subtitle": "<span" in cells[2],
    }


def steam_free_end(html: str) -> datetime | None:
    patterns = [
        r"(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일\s*(오전|오후)\s*(\d{1,2})시\s*(\d{1,2})분\s*전에",
        r"(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일\s*(오전|오후)\s*(\d{1,2})시\s*(\d{1,2})분까지",
    ]
    for pattern in patterns:
        m = re.search(pattern, html)
        if not m:
            continue
        year, month, day, ampm, hour, minute = m.groups()
        hour_i = int(hour) % 12
        if ampm == "오후":
            hour_i += 12
        try:
            return datetime(int(year), int(month), int(day), hour_i, int(minute), tzinfo=KST)
        except ValueError:
            continue
    return None


def steam_base_game(html: str) -> dict | None:
    m = re.search(
        r'플레이하려면 Steam 버전인\s*<a href="([^"]+)"[^>]*>([^<]+)</a>', html
    )
    if not m:
        return None
    url = m.group(1).split("?")[0]
    return {"name": m.group(2).strip(), "url": url}


def fetch_steam(now: datetime) -> list[dict]:
    deals: list[dict] = []
    for appid, search_name in steam_search_appids():
        time.sleep(1.0)
        status, raw = http_get(
            STEAM_APPDETAILS.format(appid=appid), ua=BROWSER_UA
        )
        if status != 200 or not raw:
            print(f"[skip] 스팀 appdetails {appid}: HTTP {status}")
            continue
        detail = json.loads(raw.decode("utf-8", errors="replace")).get(str(appid)) or {}
        if not detail.get("success"):
            print(f"[skip] 스팀 appdetails {appid}: success=false")
            continue
        data = detail.get("data") or {}
        kind = data.get("type", "")
        price = data.get("price_overview") or {}
        discount = price.get("discount_percent", 0)
        final_text = (price.get("final_formatted") or "").strip()
        if discount != 100 and final_text != "무료":
            print(f"[skip] 스팀 {appid}: 100% 할인 아님 ({discount}%, {final_text})")
            continue
        if kind not in ("game", "dlc"):
            print(f"[skip] 스팀 {appid}: 유형 {kind}")
            continue
        time.sleep(1.0)
        page_status, page_raw = http_get(
            STEAM_APP_PAGE.format(appid=appid), ua=BROWSER_UA
        )
        if page_status != 200 or not page_raw:
            print(f"[skip] 스팀 앱 페이지 {appid}: HTTP {page_status}")
            continue
        html = page_raw.decode("utf-8", errors="replace")
        end = steam_free_end(html)
        if not end:
            print(f"[skip] 스팀 {appid}: 무료 종료 시각 미확인")
            continue
        if end <= now:
            print(f"[skip] 스팀 {appid}: 이미 종료({iso(end)})")
            continue
        name = (data.get("name") or search_name or "").strip()
        original_minor = price.get("initial")
        original = int(original_minor // 100) if isinstance(original_minor, int) else None
        if original == 0:
            original = None
        deals.append(
            {
                "id": f"steam:{appid}:{end.strftime('%Y%m%d')}",
                "key": str(appid),
                "source": "steam",
                "store_name": "스팀",
                "slug": slugify(name) or f"steam-{appid}",
                "title": name,
                "title_original": name,
                "kind": "dlc" if kind == "dlc" else "game",
                "status": "active",
                "start_kst": None,
                "end_kst": iso(end),
                "price_krw": original,
                "price_text": won(original),
                "cover_url": (data.get("header_image") or "").strip() or None,
                "official_url": f"https://store.steampowered.com/app/{appid}/",
                "official_label": "스팀 스토어",
                "official_description": (data.get("short_description") or "").strip() or None,
                "publisher": ", ".join(data.get("publishers") or []) or None,
                "developer": ", ".join(data.get("developers") or []) or None,
                "platforms": [
                    label
                    for key, label in (("windows", "PC"), ("mac", "macOS"), ("linux", "Linux"))
                    if (data.get("platforms") or {}).get(key)
                ] or ["PC"],
                "korean_support": steam_korean_support(html),
                "base_game": steam_base_game(html),
                "genres": [
                    g.get("description")
                    for g in (data.get("genres") or [])
                    if g.get("description")
                ],
                "categories": [
                    c.get("description")
                    for c in (data.get("categories") or [])
                    if c.get("description")
                ],
                "release_date": (data.get("release_date") or {}).get("date") or None,
                "short_description": (data.get("short_description") or "").strip() or None,
                "verified_at": iso(now),
                "source_name": "Steam Store search + appdetails (KR)",
            }
        )
    return deals


# --------------------------------------------------------------------------- #
# merge / history
# --------------------------------------------------------------------------- #
def apply_overrides(deals: list[dict], overrides: dict) -> None:
    for deal in deals:
        ov = overrides.get(f"{deal['source']}:{deal['key']}") or {}
        if ov.get("slug"):
            deal["slug"] = ov["slug"]
        if ov.get("title_ko"):
            deal["title"] = ov["title_ko"]
        for field in ("summary_ko", "tags_ko", "who_for_ko", "note_ko"):
            if ov.get(field):
                deal[field] = ov[field]
        if ov.get("korean_support"):
            deal["korean_support"] = ov["korean_support"]


def dedupe(deals: list[dict]) -> list[dict]:
    by_id: dict[str, dict] = {}
    for deal in deals:
        current = by_id.get(deal["id"])
        if current is None or len(json.dumps(deal, ensure_ascii=False)) > len(
            json.dumps(current, ensure_ascii=False)
        ):
            by_id[deal["id"]] = deal
    return list(by_id.values())


def sort_deals(deals: list[dict]) -> list[dict]:
    def sort_key(deal: dict):
        return (0 if deal["status"] == "active" else 1, deal.get("end_kst") or "")

    return sorted(deals, key=sort_key)


def update_history(previous: list[dict], history: list[dict], now: datetime) -> list[dict]:
    known = {entry["id"] for entry in history}
    for deal in previous:
        end = parse_dt(deal.get("end_kst"))
        if not end or end > now or deal["id"] in known:
            continue
        entry = dict(deal)
        entry["status"] = "expired"
        entry["archived_at"] = iso(now)
        entry.pop("cover_local", None)  # 지난 기록에는 커버를 보관하지 않는다
        history.append(entry)
        known.add(deal["id"])
        print(f"[archive] 종료 기록 추가: {deal['title']} ({iso(end)})")
    history = dedupe(history)
    history.sort(key=lambda d: d.get("end_kst") or "", reverse=True)
    return history


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(DATA / "deals.json"))
    parser.add_argument("--history", default=str(DATA / "history.json"))
    parser.add_argument("--overrides", default=str(DATA / "overrides.json"))
    args = parser.parse_args()

    now = now_kst()
    previous = load_json(Path(args.out), {}).get("deals", [])
    previous_sources = {
        s.get("name", ""): s for s in load_json(Path(args.out), {}).get("sources", [])
    }
    history = load_json(Path(args.history), [])
    overrides = load_json(Path(args.overrides), {})

    deals: list[dict] = []
    sources: list[dict] = []

    for name, fetcher, url in (
        ("epic", fetch_epic, EPIC_API),
        ("steam", fetch_steam, STEAM_SEARCH),
    ):
        try:
            fetched = fetcher(now)
            deals += fetched
            sources.append(
                {
                    "name": name,
                    "url": url,
                    "status": "ok",
                    "checked_at": iso(now),
                    "count": len(fetched),
                    "stale": False,
                }
            )
            print(f"[ok] {name}: {len(fetched)}건")
        except Exception as exc:  # noqa: BLE001 - 소스별 실패를 격리한다
            retained = [d for d in previous if d.get("source") == name]
            retained = [
                d
                for d in retained
                if (parse_dt(d.get("end_kst")) or now) > now
            ]
            deals += retained
            prev = previous_sources.get(name) or {}
            sources.append(
                {
                    "name": name,
                    "url": url,
                    "status": "error",
                    "checked_at": prev.get("checked_at"),
                    "count": len(retained),
                    "stale": True,
                    "detail": str(exc)[:300],
                }
            )
            print(f"[warn] {name} 수집 실패, 마지막 정상 데이터 {len(retained)}건 유지: {exc}")

    deals = sort_deals(dedupe(deals))
    apply_overrides(deals, overrides)

    # 커버 사본 — 외부 CDN이 느리거나 막혀도 카드 이미지가 깨지지 않게 로컬 사본을 쓴다.
    used_covers: set[str] = set()
    for deal in deals:
        if not deal.get("cover_url"):
            deal.pop("cover_local", None)
            continue
        local = cache_cover(deal)
        if local:
            deal["cover_local"] = local
            used_covers.add(local.rsplit("/", 1)[-1])
        else:
            deal.pop("cover_local", None)
    prune_covers(used_covers)

    history = update_history(previous, history, now)

    # 같은 슬러그 충돌 방지
    seen: dict[str, int] = {}
    for deal in deals + history:
        slug = deal.get("slug") or ""
        if not slug:
            continue
        seen[slug] = seen.get(slug, 0) + 1

    payload = {
        "generated_at": iso(now),
        "generator": "scripts/fetch_deals.py",
        "sources": sources,
        "deals": deals,
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    Path(args.history).write_text(
        json.dumps(history, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    active = sum(1 for d in deals if d["status"] == "active")
    upcoming = sum(1 for d in deals if d["status"] == "upcoming")
    print(
        f"[done] 진행 중 {active}건 / 예정 {upcoming}건 / 아카이브 {len(history)}건 "
        f"-> {args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
