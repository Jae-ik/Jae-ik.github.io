#!/usr/bin/env python3
"""데일리 레이더 - 혜택 데이터 점검 스크립트.

data/benefits.json의 경품 이벤트와 상시 생활 혜택을 검사한다.

원칙:
- 공식 URL이 http(s)로 확인된 항목만 게시한다.
- 마감일이 지난 이벤트는 status를 ended로 바꾸고 아카이브에 남긴다.
- 링크 응답을 확인하되, 실패해도 기존 항목을 삭제하지 않고 link_status만 남긴다.
- 새로운 이벤트는 사람이 공고를 확인한 뒤 verified_at과 함께 추가한다.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
KST = timezone(timedelta(hours=9))
UA = "DailyRadarBot/1.0 (+https://github.com/Jae-ik/Jae-ik.github.io; kimji0129s@gmail.com)"
TIMEOUT = 20


def now_kst() -> datetime:
    return datetime.now(KST).replace(microsecond=0)


def iso(dt: datetime | None) -> str | None:
    return dt.astimezone(KST).isoformat(timespec="seconds") if dt else None


def parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    text = str(value).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=KST)
    return dt.astimezone(KST)


def check_link(url: str) -> str:
    """공식 페이지 응답을 가볍게 확인한다. 실패는 치명적이지 않다."""
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": UA,
                "Accept": "text/html,application/xhtml+xml,*/*",
                "Accept-Language": "ko-KR,ko;q=0.9",
            },
        )
        with urllib.request.urlopen(req, timeout=TIMEOUT) as res:
            return f"ok:{res.status}"
    except urllib.error.HTTPError as exc:
        return f"http:{exc.code}"
    except Exception as exc:  # noqa: BLE001 - 링크별 실패를 격리한다
        return f"error:{str(exc)[:80]}"


def validate(items: list[dict]) -> list[str]:
    errors: list[str] = []
    ids: set[str] = set()
    slugs: set[str] = set()
    for i, item in enumerate(items):
        where = f"items[{i}]"
        for key in ("id", "slug", "type", "title", "organizer", "url", "summary"):
            if not item.get(key):
                errors.append(f"{where}: '{key}' 누락")
        if item.get("id") in ids:
            errors.append(f"{where}: id 중복 '{item.get('id')}'")
        if item.get("slug") in slugs:
            errors.append(f"{where}: slug 중복 '{item.get('slug')}'")
        ids.add(item.get("id", ""))
        slugs.add(item.get("slug", ""))
        url = str(item.get("url", ""))
        if url and urlparse(url).scheme not in ("http", "https"):
            errors.append(f"{where}: url이 http(s)가 아님")
        if item.get("type") == "event" and not item.get("deadline"):
            errors.append(f"{where}: 이벤트인데 deadline 누락")
        if item.get("type") not in ("event", "service"):
            errors.append(f"{where}: type은 event 또는 service")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", default=str(DATA / "benefits.json"))
    parser.add_argument("--skip-link-check", action="store_true")
    args = parser.parse_args()

    path = Path(args.file)
    if not path.exists():
        print(f"[error] 혜택 데이터가 없습니다: {path}", file=sys.stderr)
        return 1

    payload = json.loads(path.read_text(encoding="utf-8"))
    items = payload.get("items", [])
    errors = validate(items)
    if errors:
        for error in errors:
            print(f"[error] {error}", file=sys.stderr)
        return 1

    now = now_kst()
    checked = 0
    for item in items:
        if not args.skip_link_check:
            item["link_status"] = check_link(item["url"])
            item["link_checked_at"] = iso(now)
            checked += 1

        if item.get("type") == "service":
            item["status"] = "always"
            item["days_left"] = None
            continue

        deadline = parse_dt(item.get("deadline"))
        start = parse_dt(item.get("start"))
        if deadline and now >= deadline:
            item["status"] = "ended"
            item["days_left"] = 0
        elif start and now < start:
            item["status"] = "upcoming"
            item["days_left"] = max(0, (deadline.date() - now.date()).days) if deadline else None
        else:
            item["status"] = "active"
            item["days_left"] = max(0, (deadline.date() - now.date()).days) if deadline else None

    active = sum(1 for i in items if i.get("status") == "active")
    upcoming = sum(1 for i in items if i.get("status") == "upcoming")
    ended = sum(1 for i in items if i.get("status") == "ended")
    always = sum(1 for i in items if i.get("status") == "always")

    payload["generated_at"] = iso(now)
    payload["checked_at"] = iso(now)
    payload["counts"] = {
        "active": active,
        "upcoming": upcoming,
        "ended": ended,
        "always": always,
        "total": len(items),
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[done] 혜택 {len(items)}건 | 진행 {active} · 예정 {upcoming} · 종료 {ended} · 상시 {always} | 링크 확인 {checked}건"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
