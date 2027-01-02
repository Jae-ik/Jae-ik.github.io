#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""요긴데이 - 정적 사이트 빌더.

data/deals.json, data/history.json, data/benefits.json과 content_*.py를 읽어
templates/ + static/ 로 dist/를 만든다. 표준 라이브러리만 사용한다.

사용법:
    python3 scripts/build.py [--dist dist]
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

import content_support
import content_tools
import icons

BASE = Path(__file__).resolve().parent.parent
TEMPLATES = BASE / "templates"
STATIC = BASE / "static"
DATA = BASE / "data"
KST = timezone(timedelta(hours=9))
WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]

CATEGORY_INFO = {
    "calculator": {
        "url": "/calculators/",
        "name": "금융·생활 계산기",
        "nav": "계산기",
        "eyebrow": "금융·생활 계산기 8종",
        "h1": "금융·생활 계산기 8종",
        "lead": "연봉 실수령액부터 대출 상환, 전월세 전환, 시급·주휴수당, 부동산 중개보수·취득세, 청약가점까지. 매달 헷갈리는 돈 계산을 한 화면에서 끝냅니다.",
        "meta": "2026년 요율 기준 · 회원가입 없이 브라우저에서 계산",
        "description": "2026년 4대보험·세율 기준 연봉 실수령액, 예금·적금 이자, 대출 상환, 전월세 전환율, 시급·주휴수당, 중개보수·취득세, 청약가점을 계산하는 무료 계산기 8종입니다.",
    },
    "tool": {
        "url": "/tools/",
        "name": "취업·실용 툴",
        "nav": "실용 툴",
        "eyebrow": "취업·실용 툴 7종",
        "h1": "취업·실용 툴 7종",
        "lead": "글자수 세기, 학점 변환, 어학 점수 비교, 날짜 계산, 공휴일·연차, 전역일·복무율, 졸업 필요학점까지. 지원서와 일정 관리에 필요한 도구를 모았습니다.",
        "meta": "입력값은 서버로 전송되지 않습니다 · 브라우저에서만 계산",
        "description": "자소서 글자수 세기, 학점 변환, 토익·오픽 비교, D-day, 2026·2027 공휴일과 연차, 전역일·복무율, 졸업 필요학점 계산을 무료로 이용하세요.",
    },
    "games": {
        "url": "/games/",
        "name": "무료 게임",
        "nav": "무료 게임",
        "eyebrow": "무료 게임·할인 레이더",
        "h1": "이번 주 무료 게임 3건",
        "lead": "에픽게임즈와 스팀의 공식 데이터를 하루 세 번 확인합니다. 시작·종료 시각은 한국시간(KST)으로 표시합니다.",
        "meta": "공식 스토어 응답 확인 · 영구 소장과 무료 주말 구분",
        "description": "에픽게임즈·스팀에서 지금 무료로 받을 수 있는 게임과 다음 무료 배포 일정을 한국시간(KST) 기준으로 정리합니다.",
    },
    "benefits": {
        "url": "/benefits/",
        "name": "혜택",
        "nav": "혜택",
        "eyebrow": "공공·대기업 경품 & 생활 혜택",
        "h1": "공공기관 경품과 생활 혜택",
        "lead": "공공기관이 공고한 경품 이벤트와 카드 포인트·환급금처럼 매달 챙길 수 있는 생활 혜택을 정리합니다.",
        "meta": "공식 공고 확인 · 마감일과 경품 수량 표시",
        "description": "공공기관·대기업 경품 이벤트와 카드 포인트, 국세·건강보험 환급금 같은 생활 혜택을 마감일과 함께 정리합니다.",
    },
    "support": {
        "url": "/support/",
        "name": "정부지원금",
        "nav": "지원금",
        "eyebrow": "정부지원금·청년혜택 가이드",
        "h1": "청년·대학생 지원금 5편",
        "lead": "청년월세지원, 청년미래적금, 국민취업지원제도, 국가장학금, 대중교통 환급을 2026년 공식 기준으로 정리했습니다.",
        "meta": "2026년 공식 자료 확인 · 금액·일정·신청 링크",
        "description": "2026년 청년 주거·금융·취업 지원, 대학생 국가장학금, K-패스(모두의 카드)까지 공식 기준과 신청 방법을 정리한 가이드입니다.",
    },
}

CATEGORY_LABEL = {"calculator": "금융·생활 계산기", "tool": "취업·실용 툴"}

# 이모지 타일 대신 쓰는 lucide 아이콘 이름 (scripts/icons.py)
TOOL_ICON = {
    "salary": "banknote",
    "savings": "piggy-bank",
    "loan": "trending-down",
    "rent-conversion": "key-round",
    "hourly-pay": "clock",
    "brokerage-fee": "hand-coins",
    "acquisition-tax": "receipt",
    "housing-score": "building-2",
    "char-count": "type",
    "gpa": "graduation-cap",
    "english-score": "languages",
    "dday": "calendar-days",
    "holiday-leave": "calendar-check",
    "military-discharge": "shield",
    "graduation-credit": "list-checks",
}

SUPPORT_ICON = {
    "youth-housing": "house",
    "youth-finance": "credit-card",
    "job-support": "briefcase",
    "transport-pass": "bus",
    "student-scholarship": "graduation-cap",
}


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"[error] JSON 파싱 실패: {path} ({exc})")


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def parse_dt(value) -> datetime | None:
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


def fmt_dt(value, year: bool = False) -> str:
    dt = parse_dt(value)
    if not dt:
        return "미확인"
    label = f"{dt.month}월 {dt.day}일 ({WEEKDAYS[dt.weekday()]}) {dt.hour:02d}:{dt.minute:02d}"
    return f"{dt.year}년 {label}" if year else label


def fmt_date(value, year: bool = False) -> str:
    dt = parse_dt(value)
    if not dt:
        return "미확인"
    label = f"{dt.month}월 {dt.day}일 ({WEEKDAYS[dt.weekday()]})"
    return f"{dt.year}년 {label}" if year else label


def fmt_full(value) -> str:
    dt = parse_dt(value)
    if not dt:
        return "미확인"
    return f"{dt.year}년 {dt.month}월 {dt.day}일 {dt.hour:02d}:{dt.minute:02d} (KST)"


def won(value) -> str:
    if not isinstance(value, (int, float)) or value <= 0:
        return ""
    return f"₩{int(value):,}"


def clip(text: str, limit: int = 156) -> str:
    body = re.sub(r"\s+", " ", text or "").strip()
    if len(body) <= limit:
        return body
    cut = body[:limit]
    for mark in ("다. ", ". ", " ", ","):
        idx = cut.rfind(mark)
        if idx > limit * 0.55:
            return cut[: idx + len(mark)].strip()
    return cut.strip()


def remaining_text(end_value) -> str:
    end = parse_dt(end_value)
    if not end:
        return "기간 확인"
    diff = int((end - datetime.now(KST)).total_seconds())
    if diff <= 0:
        return "종료됨"
    days, hours = diff // 86400, (diff % 86400) // 3600
    minutes = (diff % 3600) // 60
    if days:
        return f"{days}일 {hours}시간 남음"
    if hours:
        return f"{hours}시간 {minutes}분 남음"
    return f"{minutes}분 남음"


def days_left(end_value) -> int | None:
    end = parse_dt(end_value)
    if not end:
        return None
    return max(0, (end.date() - datetime.now(KST).date()).days)


def paras(items, indent: str = "        ") -> str:
    return "\n".join(f"{indent}<p>{esc(item)}</p>" for item in items)


def bullets(items, indent: str = "          ") -> str:
    return "\n".join(f"{indent}<li>{esc(item)}</li>" for item in items)


def steps_html(items, indent: str = "          ") -> str:
    return "\n".join(
        f"{indent}<li><strong>{esc(title)}</strong>{esc(body)}</li>" for title, body in items
    )


def steps_plain(items, indent: str = "          ") -> str:
    return "\n".join(f"{indent}<li>{esc(item)}</li>" for item in items)


def faq_html(items, indent: str = "          ") -> str:
    return "\n".join(
        f'{indent}<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in items
    )


def examples_html(items) -> str:
    """계산 예시 목록을 h3 + 단계 + 결과 블록으로 렌더링한다."""
    parts = []
    for ex in items:
        lines = [f'        <h3>{esc(ex["title"])}</h3>']
        if ex.get("setup"):
            lines.append(f'        <p>{esc(ex["setup"])}</p>')
        if ex.get("steps"):
            lines.append('        <ol class="steps">')
            lines.append(steps_html(ex["steps"]))
            lines.append("        </ol>")
        if ex.get("result"):
            lines.append(f'        <p class="result-note-line"><strong>결과</strong> {esc(ex["result"])}</p>')
        parts.append("\n".join(lines))
    return "\n".join(parts)


def sources_html(items, indent: str = "          ") -> str:
    return "\n".join(
        f'{indent}<li><a href="{esc(url)}" target="_blank" rel="noopener">{esc(label)} ↗</a>'
        f'<small>{esc(desc)}</small></li>'
        for label, url, desc in items
    )


def table_html(headers, rows, indent: str = "          ") -> str:
    head = "".join(f"<th scope=\"col\">{esc(h)}</th>" for h in headers)
    body = []
    for row in rows:
        cells = "".join(f"<td>{esc(cell)}</td>" for cell in row)
        body.append(f"{indent}  <tr>{cells}</tr>")
    return (
        f'{indent}<div class="table-scroll">\n'
        f'{indent}  <table class="data-table">\n'
        f"{indent}    <thead><tr>{head}</tr></thead>\n"
        f"{indent}    <tbody>\n" + "\n".join(body) + f"\n{indent}    </tbody>\n"
        f"{indent}  </table>\n"
        f"{indent}</div>"
    )


def jsonld_script(obj: dict) -> str:
    payload = json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{payload}</script>'


def render(template: str, context: dict) -> str:
    text = (TEMPLATES / template).read_text(encoding="utf-8")
    for key, value in context.items():
        text = text.replace("{{" + key + "}}", str(value))
    leftover = sorted(set(re.findall(r"\{\{([A-Z_]+)\}\}", text)))
    if leftover:
        raise SystemExit(f"[error] {template}: 채우지 않은 자리표시자 {leftover}")
    return text


ADSENSE_CERT = "f08c47fec0942fa0"


def adsense_script(cfg: dict) -> str:
    """site.config.json의 ads 설정이 켜져 있으면 <head>에 넣을 AdSense 스크립트를 돌려준다."""
    ads = cfg.get("ads") or {}
    client = str(ads.get("adsense_client") or "").strip()
    if not ads.get("enabled") or not re.fullmatch(r"ca-pub-\d+", client):
        return ""
    return (
        "<!-- Google AdSense -->\n"
        f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={client}" crossorigin="anonymous"></script>'
    )


def ads_txt(cfg: dict) -> str:
    """ads.txt 내용. ads 설정이 꺼져 있으면 빈 문자열."""
    ads = cfg.get("ads") or {}
    client = str(ads.get("adsense_client") or "").strip()
    if not ads.get("enabled") or not re.fullmatch(r"ca-pub-\d+", client):
        return ""
    pub = "pub-" + client[len("ca-pub-") :]
    return f"google.com, {pub}, DIRECT, {ADSENSE_CERT}\n"


def write_page(dist: Path, path: str, text: str) -> None:
    out = dist / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")


def breadcrumb_jsonld(base_url: str, items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": base_url + url}
            for i, (name, url) in enumerate(items)
        ],
    }


def site_node(cfg: dict) -> dict:
    return {"@type": "WebSite", "name": cfg["site_name"], "url": cfg["base_url"].rstrip("/") + "/"}


# --------------------------------------------------------------------------- #
# cards
# --------------------------------------------------------------------------- #
def tool_card(tool: dict) -> str:
    cat = CATEGORY_LABEL[tool["category"]]
    url = f"/{tool['category'] == 'calculator' and 'calculators' or 'tools'}/{tool['slug']}.html"
    haystack = " ".join([tool["title"], tool["summary"], cat, " ".join(tool.get("keywords", []))])
    icon = icons.icon(TOOL_ICON.get(tool["slug"], "file-text"), 18)
    return f"""      <a class="tool-card" href="{url}" data-category="{esc(tool['category'])}" data-search="{esc(haystack)}">
        <span class="tool-icon" aria-hidden="true">{icon}</span>
        <h3>{esc(tool['title'])}</h3>
        <p>{esc(tool['summary'])}</p>
        <span class="card-foot"><span>{esc(cat)}</span><span>바로 쓰기 →</span></span>
      </a>"""


# --------------------------------------------------------------------------- #
# deadline gauge (시그니처: 72×8 마감 눈금)
# --------------------------------------------------------------------------- #
def gauge_html(start, end, now: datetime | None = None, soon_ok: bool = True) -> str:
    """시작~마감 사이 오늘 위치를 표시하는 눈금. 시작이 없으면 마감 전 14일을 창으로 쓴다."""
    now = now or datetime.now(KST)
    end_dt = parse_dt(end)
    if not end_dt:
        return ""
    start_dt = parse_dt(start)
    if start_dt and end_dt > start_dt:
        ratio = (now - start_dt) / (end_dt - start_dt)
    else:
        ratio = 1 - (end_dt - now) / timedelta(days=14)
    pct = max(6.0, min(100.0, ratio * 100))  # 0%에서도 눈금이 비어 보이지 않게
    left = days_left(end)
    soon = " is-soon" if soon_ok and left is not None and 0 <= left <= 3 else ""
    return (
        f'<span class="gauge{soon}" style="--p:{pct:.1f}%" aria-hidden="true">'
        '<span class="gauge-fill"></span></span>'
    )


def dday_label(end, now: datetime | None = None) -> str:
    now = now or datetime.now(KST)
    left = days_left(end)
    if left is None:
        return ""
    if left < 0:
        return "종료"
    if left == 0:
        return "오늘 마감"
    return f"D-{left}"


def game_haystack(deal: dict) -> str:
    parts = [
        deal.get("title", ""),
        deal.get("store_name", ""),
        deal.get("publisher") or "",
        deal.get("summary_ko") or "",
        "무료 게임",
    ]
    return re.sub(r"\s+", " ", " ".join(parts)).strip()


def game_art(deal: dict) -> str:
    """커버(로컬 사본 우선, 없으면 공식 스토어 URL). 없거나 실패하면 활자 폴백."""
    flag = "예정" if deal.get("status") == "upcoming" else "무료"
    flag_html = f'<span class="art-flag{" is-upcoming" if deal.get("status") == "upcoming" else ""}">{flag}</span>'
    cover = deal.get("cover_local") or deal.get("cover_url")
    if cover:
        # 이미지가 실패해도 app.js가 is-missing으로 바꿔 활자 폴백을 보여 준다.
        fallback = (
            '<div class="art-fallback" aria-hidden="true">'
            f'<span class="art-store">{esc(deal.get("store_name", ""))}</span>'
            f'<span class="art-mark">{esc(deal.get("title", ""))}</span></div>'
        )
        return (
            f'<div class="game-art is-cover">{flag_html}{fallback}'
            f'<img src="{esc(cover)}" alt="{esc(deal.get("title", ""))} 커버 이미지" width="640" height="360" '
            'loading="lazy" decoding="async" referrerpolicy="no-referrer"></div>'
        )
    return (
        '<div class="game-art is-fallback">'
        + flag_html
        + f'<span class="art-store">{esc(deal.get("store_name", ""))}</span>'
        + f'<span class="art-mark">{esc(deal.get("title", ""))}</span></div>'
    )


def game_card(deal: dict) -> str:
    store = deal.get("store_name", "")
    price = won(deal.get("price_krw"))
    if deal.get("status") == "upcoming":
        when = f"{fmt_dt(deal.get('start_kst'))} 공개"
        countdown = f'<span class="countdown">{esc(when)}</span>'
        gauge = gauge_html(deal.get("verified_at"), deal.get("start_kst"), soon_ok=False)
    else:
        countdown = (
            f'<span class="countdown" data-countdown data-end="{esc(deal.get("end_kst"))}">'
            f'{esc(remaining_text(deal.get("end_kst")))}</span>'
        )
        gauge = gauge_html(deal.get("start_kst"), deal.get("end_kst"))
    price_html = f'<span>정가 {esc(price)}</span>' if price else "<span>정가 미정</span>"
    summary = deal.get("summary_ko") or deal.get("official_description") or (
        f"{store}에서 {fmt_dt(deal.get('end_kst'))}까지 무료로 받을 수 있는 게임입니다."
    )
    badge_cls = "is-steam" if deal.get("source") == "steam" else "is-epic"
    badges = f'<div class="badges"><span class="badge {badge_cls}">{esc(store)}</span>'
    if deal.get("kind") == "dlc":
        badges += '<span class="badge is-dlc">추가 콘텐츠</span>'
    badges += "</div>"
    return f"""      <article class="game-card" data-search="{esc(game_haystack(deal))}">
        {game_art(deal)}
        <div class="game-body">
          {badges}
          <h3><a href="/games/{esc(deal['slug'])}.html">{esc(deal['title'])}</a></h3>
          <p class="game-summary">{esc(clip(summary, 110))}</p>
          <div class="game-facts">{price_html}<span>{esc(fmt_dt(deal.get('end_kst')))} 마감</span></div>
          <div class="game-foot">
            <span class="deadline">{gauge}{countdown}</span>
            <a class="btn btn-ghost btn-sm" href="/games/{esc(deal['slug'])}.html">자세히</a>
          </div>
        </div>
      </article>"""


def benefit_status(item: dict) -> tuple[str, str]:
    if item.get("type") == "service":
        return "always", "상시"
    deadline = parse_dt(item.get("deadline"))
    if deadline and datetime.now(KST) >= deadline:
        return "ended", "종료"
    left = days_left(item.get("deadline"))
    if left is not None and left <= 3:
        return "active", f"마감 임박 D-{left}"
    return "active", "진행 중"


def benefit_row(item: dict) -> str:
    status, label = benefit_status(item)
    deadline = parse_dt(item.get("deadline"))
    if status == "always":
        when = "상시 이용"
        countdown = '<span class="countdown is-ended">상시</span>'
        gauge = ""
    elif status == "ended":
        when = f"{fmt_date(item.get('deadline'))} 마감"
        countdown = '<span class="countdown is-ended">종료</span>'
        gauge = ""
    else:
        when = f"{fmt_date(item.get('deadline'))} 마감"
        left = days_left(item.get("deadline"))
        soon = left is not None and left <= 3
        countdown = f'<span class="countdown{" is-soon" if soon else ""}">{dday_label(item.get("deadline"))}</span>'
        gauge = gauge_html(None, item.get("deadline"))
    badge_class = "is-soon" if label.startswith("마감 임박") else ""
    return f"""      <article class="benefit-row" data-search="{esc(' '.join([item['title'], item['organizer'], item.get('prize_summary',''), ' '.join(item.get('tags', []))]))}">
        <div>
          <div class="badges">
            <span class="badge {badge_class}">{esc(label)}</span>
            <span class="badge">{esc(item.get('type') == 'service' and '생활 혜택' or '경품 이벤트')}</span>
          </div>
          <h3><a href="/benefits/{esc(item['slug'])}.html">{esc(item['title'])}</a></h3>
          <p>{esc(item['summary'])}</p>
          <div class="benefit-meta">
            <span>{esc(item['organizer'])}</span>
            <span>{esc(item.get('prize_summary', ''))}</span>
            <span>{esc(when)}</span>
          </div>
        </div>
        <div class="benefit-side">
          {countdown}
          {gauge}
          <a class="btn btn-ghost btn-sm" href="/benefits/{esc(item['slug'])}.html">자세히</a>
        </div>
      </article>"""


def support_card(guide: dict) -> str:
    icon = icons.icon(SUPPORT_ICON.get(guide["slug"], "file-text"), 18)
    return f"""      <a class="tool-card" href="/support/{guide['slug']}.html" data-search="{esc(' '.join([guide['title'], guide['summary'], ' '.join(guide.get('keywords', []))]))}">
        <span class="tool-icon" aria-hidden="true">{icon}</span>
        <h3>{esc(guide['title'])}</h3>
        <p>{esc(guide['summary'])}</p>
        <span class="card-foot"><span>2026년 기준</span><span>가이드 보기 →</span></span>
      </a>"""


# --------------------------------------------------------------------------- #
# home
# --------------------------------------------------------------------------- #
HOME_FAQ = [
    (
        "계산 결과가 실제 급여명세서와 다른 이유는 무엇인가요?",
        "계산기는 2026년 4대보험 요율과 단순화한 소득세 공식을 사용합니다. 상여금·수당의 과세 여부, 회사별 보험 신고 기준, 연말정산 공제 항목에 따라 실제 금액이 달라질 수 있습니다. 급여명세서의 과세 대상 급여를 기준으로 다시 계산해 보세요.",
    ),
    (
        "무료 게임 정보는 얼마나 자주 갱신되나요?",
        "하루 세 번(09:00·15:00·21:00 KST) 에픽게임즈와 스팀의 공식 데이터를 확인합니다. 수집에 실패하면 마지막으로 정상 확인된 내용을 유지하고 화면에 지연 안내를 표시합니다.",
    ),
    (
        "경품 이벤트는 아무거나 올라오나요?",
        "아닙니다. 주최 기관이 공식 페이지에 공고한 이벤트만, 확인 시점과 공식 링크를 함께 표시해 게시합니다. 기간이 끝나면 자동으로 종료 처리해 아카이브로 보냅니다.",
    ),
    (
        "지원금 금액은 믿어도 되나요?",
        "정부 부처·공공기관의 2026년 안내를 기준으로 정리했고, 페이지마다 확인 시점과 공식 링크를 표시합니다. 다만 제도는 매년 바뀌므로 신청 전 공식 공고를 반드시 다시 확인하세요.",
    ),
    (
        "회원가입이나 앱 설치가 필요한가요?",
        "필요 없습니다. 모든 계산기와 툴은 브라우저에서 바로 동작하며, 입력한 내용은 서버로 전송되지 않습니다. 다시 방문했을 때 이어서 쓰도록 최근 입력값과 화면 테마만 이용자의 브라우저(로컬 저장소)에 저장되며, 초기화 버튼으로 언제든 지울 수 있습니다.",
    ),
    (
        "정보 오류는 어디에 알리면 되나요?",
        "문의 페이지의 이메일로 페이지 주소와 공식 출처를 보내 주세요. 확인 후 수정하고, 수정된 확인 시점을 페이지에 반영합니다.",
    ),
]


def hero_radar(deals: list[dict], benefits: list[dict], now: datetime, limit: int = 5) -> str:
    """홈 히어로 오른쪽 '이번 주 레이더' — 실제 마감만 시간순으로."""
    rows: list[dict] = []
    for deal in deals:
        if deal.get("status") not in ("active", "upcoming"):
            continue
        active = deal.get("status") == "active"
        target = deal.get("end_kst") if active else deal.get("start_kst")
        at = parse_dt(target)
        if not at or at <= now:
            continue
        rows.append(
            {
                "at": at,
                "title": deal.get("title", ""),
                "kind": (
                    f"무료 게임 · {fmt_date(target)} 마감"
                    if active
                    else f"무료 게임 · {fmt_date(target)} 공개"
                ),
                "url": f"/games/{deal['slug']}.html",
                "start": deal.get("start_kst") if active else deal.get("verified_at"),
                "end": target,
                "deadline": active,
            }
        )
    for item in benefits:
        if item.get("type") != "event" or item.get("status") != "active":
            continue
        at = parse_dt(item.get("deadline"))
        if not at or at <= now:
            continue
        rows.append(
            {
                "at": at,
                "title": item.get("title", ""),
                "kind": f"경품 이벤트 · {fmt_date(item.get('deadline'))} 마감",
                "url": f"/benefits/{item['slug']}.html",
                "start": item.get("start"),
                "end": item.get("deadline"),
                "deadline": True,
            }
        )
    rows.sort(key=lambda row: row["at"])
    picked = rows[:limit]
    if not picked:
        return ""
    items = []
    for row in picked:
        left = (row["at"].date() - now.date()).days
        soon = " is-soon" if row["deadline"] and 0 <= left <= 3 else ""
        items.append(
            f'<li><a class="radar-row" href="{esc(row["url"])}">'
            f'<span><span class="radar-title">{esc(clip(row["title"], 34))}</span>'
            f'<span class="radar-kind">{esc(row["kind"])}</span></span>'
            f'<span class="radar-dday{soon}">{esc(dday_label(row["end"]))}</span>'
            f'{gauge_html(row.get("start"), row["end"], soon_ok=row["deadline"])}</a></li>'
        )
    return (
        '<aside class="radar" aria-labelledby="radar-title">'
        '<div class="radar-head"><h2 id="radar-title">이번 주 레이더</h2>'
        '<span class="radar-meta">KST 기준</span></div>'
        '<ul class="radar-list">' + "".join(items) + "</ul>"
        f'<p class="radar-foot">마감 {len(rows)}건 중 임박 순 {len(picked)}건 · 매일 09:00 · 15:00 · 21:00 갱신</p>'
        "</aside>"
    )


def build_home(dist: Path, cfg: dict, ctx: dict, deals: list[dict], benefits: list[dict], generated_at: str) -> None:
    active = [d for d in deals if d.get("status") == "active"]
    upcoming = [d for d in deals if d.get("status") == "upcoming"]
    week_events = [
        b for b in benefits
        if b.get("type") == "event" and b.get("status") == "active" and (days_left(b.get("deadline")) or 0) <= 7
    ]
    home_games = (active + upcoming)[:3]
    game_cards = "\n".join(game_card(d) for d in home_games)
    if not game_cards:
        game_cards = (
            '<div class="empty-state"><strong>지금 확인된 무료 배포가 없습니다.</strong>'
            "공식 스토어에 다음 배포가 공개되면 자동으로 표시됩니다. "
            '<a href="/games/">무료 게임 페이지</a>에서 확인하세요.</div>'
        )

    rows = [b for b in benefits if b.get("type") == "event" and b.get("status") == "active"]
    rows.sort(key=lambda b: b.get("deadline") or "")
    if not rows:
        rows = [b for b in benefits if b.get("type") == "service"][:4]
    benefit_list = '<div class="benefit-list">\n' + "\n".join(benefit_row(b) for b in rows[:4]) + "\n    </div>"
    if not rows:
        benefit_list = (
            '<div class="empty-state"><strong>진행 중인 경품 이벤트가 없습니다.</strong>'
            "새 공고가 확인되면 이 목록에 표시됩니다.</div>"
        )

    home_ctx = dict(ctx)
    now = datetime.now(KST)
    home_ctx.update(
        {
            "TITLE": f"요긴데이 — 생활 계산기·무료 게임·청년 혜택 한 곳에",
            "DESCRIPTION": clip(
                "연봉 실수령액·대출·전월세 계산기, 글자수 세기, 무료 게임, 공공 경품과 청년 지원금까지. 매일 확인하는 생활 도구를 한 사이트에 정리했습니다.",
                156,
            ),
            "CANONICAL": cfg["base_url"].rstrip("/") + "/",
            "OG_TYPE": "website",
            "NAV_HOME": ' class="is-active"',
            "BODY_CLASS": "home",
            "RADAR_HTML": hero_radar(deals, benefits, now),
            "STAT_GAMES": len(active),
            "STAT_BENEFITS": len(week_events),
            "STAT_GUIDES": len(content_support.SUPPORT),
            "TOOL_COUNT": len(content_tools.TOOLS),
            "TOOL_CARDS": "\n".join(tool_card(t) for t in content_tools.TOOLS),
            "TOOL_REGISTRY": json.dumps(
                [
                    {
                        "slug": tool["slug"],
                        "nav": tool["nav"],
                        "title": tool["title"],
                        "category": tool["category"],
                        "url": f"/{tool['category'] == 'calculator' and 'calculators' or 'tools'}/{tool['slug']}.html",
                    }
                    for tool in content_tools.TOOLS
                ],
                ensure_ascii=False,
            ).replace("</", "<\\/"),
            "GAME_CARDS": game_cards,
            "BENEFIT_LIST": benefit_list,
            "SUPPORT_CARDS": "\n".join(support_card(g) for g in content_support.SUPPORT),
            "HOME_FAQ": faq_html(HOME_FAQ),
            "JSONLD": jsonld_script(
                {
                    "@context": "https://schema.org",
                    "@graph": [
                        {
                            "@type": "WebSite",
                            "name": cfg["site_name"],
                            "alternateName": cfg["site_name_en"],
                            "url": cfg["base_url"].rstrip("/") + "/",
                            "inLanguage": "ko",
                            "description": cfg["description"],
                        },
                        {
                            "@type": "ItemList",
                            "name": "요긴데이 생활 도구",
                            "numberOfItems": len(content_tools.TOOLS),
                            "itemListElement": [
                                {
                                    "@type": "ListItem",
                                    "position": i + 1,
                                    "name": tool["title"],
                                    "url": cfg["base_url"].rstrip("/")
                                    + f"/{tool['category'] == 'calculator' and 'calculators' or 'tools'}/{tool['slug']}.html",
                                }
                                for i, tool in enumerate(content_tools.TOOLS)
                            ],
                        },
                        {
                            "@type": "FAQPage",
                            "mainEntity": [
                                {
                                    "@type": "Question",
                                    "name": q,
                                    "acceptedAnswer": {"@type": "Answer", "text": a},
                                }
                                for q, a in HOME_FAQ
                            ],
                        },
                    ],
                }
            ),
        }
    )
    home_ctx["CONTENT"] = render("home.html", home_ctx)
    write_page(dist, "index.html", render("base.html", home_ctx))


# --------------------------------------------------------------------------- #
# category pages
# --------------------------------------------------------------------------- #
def build_category(
    dist: Path,
    cfg: dict,
    ctx: dict,
    key: str,
    h1: str,
    lead: str,
    eyebrow: str,
    page_meta: str,
    cards: str,
    cards_class: str,
    intro: list[str],
    aside: str,
    faq: list[tuple[str, str]],
    related: list[str],
    description: str,
    extra: str = "",
    featured: str = "",
) -> None:
    info = CATEGORY_INFO[key]
    base = cfg["base_url"].rstrip("/")
    cat_ctx = dict(ctx)
    rel = []
    for other in related:
        other_info = CATEGORY_INFO[other]
        rel.append(f'<a href="{other_info["url"]}">{esc(other_info["name"])}</a>')
    cat_ctx.update(
        {
            "TITLE": f"{info['name']} — {cfg['site_name']}",
            "DESCRIPTION": clip(description, 156),
            "CANONICAL": base + info["url"],
            "OG_TYPE": "website",
            {
                "calculator": "NAV_CALC",
                "tool": "NAV_TOOLS",
                "games": "NAV_GAMES",
                "benefits": "NAV_BENEFITS",
                "support": "NAV_SUPPORT",
            }.get(key, "NAV_HOME"): ' class="is-active"',
            "BREADCRUMB": info["name"],
            "CATEGORY_EYEBROW": eyebrow,
            "H1": h1,
            "LEAD": lead,
            "PAGE_META": page_meta,
            "CARDS_CLASS": cards_class,
            "CATEGORY_CARDS": cards,
            "CATEGORY_FEATURED": featured,
            "CATEGORY_INTRO": "\n".join(f"<p>{esc(p)}</p>" for p in intro) + extra,
            "ASIDE_HTML": aside,
            "CATEGORY_FAQ": faq_html(faq),
            "RELATED_LINKS": "\n".join(rel),
            "JSONLD": jsonld_script(
                {
                    "@context": "https://schema.org",
                    "@graph": [
                        {
                            "@type": "CollectionPage",
                            "name": h1,
                            "url": base + info["url"],
                            "description": description,
                            "inLanguage": "ko",
                            "isPartOf": site_node(cfg),
                        },
                        breadcrumb_jsonld(base, [("홈", "/"), (info["name"], info["url"])]),
                        {
                            "@type": "FAQPage",
                            "mainEntity": [
                                {
                                    "@type": "Question",
                                    "name": q,
                                    "acceptedAnswer": {"@type": "Answer", "text": a},
                                }
                                for q, a in faq
                            ],
                        },
                    ],
                }
            ),
        }
    )
    cat_ctx["CONTENT"] = render("category.html", cat_ctx)
    write_page(dist, info["url"].strip("/") + "/index.html", render("base.html", cat_ctx))


def aside_links(title: str, links: list[tuple[str, str]]) -> str:
    items = "\n".join(f'<li><a href="{url}">{esc(label)}</a></li>' for label, url in links)
    return (
        '<div class="aside-card"><h2>' + esc(title) + '</h2><ul class="aside-links">' + items + "</ul></div>"
    )


def build_categories(dist: Path, cfg: dict, ctx: dict, deals: list[dict], benefits: list[dict]) -> None:
    base = cfg["base_url"].rstrip("/")

    # ---------------------------------------------------------- calculators
    calc_intro = [
        "계산기는 매달 반복해서 확인하는 돈 문제를 빠르게 정리하기 위해 만들었습니다. 연봉 계약서의 숫자와 통장에 들어오는 금액이 왜 다른지, 예금과 적금 중 어느 쪽 이자가 유리한지, 전세보증금을 월세로 바꾸면 적정선이 어디인지, 집을 사고팔 때 복비와 취득세가 얼마인지 한 화면에서 비교할 수 있습니다.",
        "모든 계산은 회원가입 없이 브라우저에서 이뤄지며, 입력한 값은 서버로 전송되지 않습니다. 결과는 2026년 4대보험 요율, 최저임금, 기준금리, 현행 세율을 기준으로 하되, 회사·금융기관·계약 조건에 따라 달라질 수 있는 부분은 참고값으로 표시합니다.",
        "각 계산기 페이지에는 계산 공식과 주의사항, 자주 묻는 질문을 함께 실었습니다. 결과 숫자만 보지 말고 어떤 가정이 들어갔는지 확인하면 실제 급여명세서나 계약서와 비교할 때 도움이 됩니다.",
    ]
    calc_faq = [
        ("계산기에 입력한 정보가 저장되나요?", "계산은 브라우저 안에서만 이뤄지며 입력값을 서버로 보내거나 서버에 저장하지 않습니다. 다만 다시 방문했을 때 이어서 쓸 수 있도록 최근 입력값만 이 브라우저에 저장되며, 각 계산기의 초기화 버튼이나 브라우저 설정에서 지울 수 있습니다."),
        ("2026년 기준 요율은 어디서 확인했나요?", "4대보험은 4대사회보험 정보연계센터와 보건복지부 고시, 최저임금은 고용노동부 고시, 기준금리는 한국은행 공시를 확인했습니다. 각 페이지의 확인 시점과 공식을 함께 표시합니다."),
        ("결과와 실제 금액이 다르면 어떻게 하나요?", "급여명세서의 과세 대상 급여, 금융기관의 상품설명서, 계약서의 실제 조건을 기준으로 다시 계산해 보세요. 차이가 큰 경우 문의 페이지로 알려 주시면 확인하겠습니다."),
        ("부동산 계산기는 어떤 기준을 쓰나요?", "중개보수는 공인중개사법 시행규칙 별표 1의 상한요율(2021년 10월 개정, 2026년 현재 동일)과 시·도 조례를, 취득세는 지방세법 제11조·제13조의2와 지방세특례제한법 제36조의3을 기준으로 계산합니다. 조정대상지역 지정은 수시로 바뀌므로 계약 전 국토교통부 고시를 확인하세요."),
        ("모바일에서도 쓸 수 있나요?", "네. 화면 크기에 맞춰 입력창과 결과 표가 반응형으로 배치됩니다. 표가 넓으면 좌우로 스크롤할 수 있습니다."),
    ]
    calc_extra = (
        "<h2>2026년 기준 요율 한눈에 보기</h2>"
        "<p>계산기들이 쓰는 주요 기준값을 한 표로 모았습니다. 요율과 금액은 각 계산기 페이지에서 2026년 12월 7일 기준으로 확인한 값이며, 페이지마다 공식 출처와 확인 시점을 표시합니다.</p>"
        + table_html(
            ["항목", "2026년 기준", "적용 계산기"],
            [
                ["국민연금 (직장가입자 본인)", "4.75% (총 9.5%)", "연봉 실수령액"],
                ["건강보험 (직장가입자 본인)", "3.595% (총 7.19%)", "연봉 실수령액"],
                ["장기요양보험", "건강보험료의 13.14% (보수 대비 0.9448%)", "연봉 실수령액"],
                ["고용보험 (근로자)", "0.9% (총 1.8%)", "연봉 실수령액"],
                ["최저임금", "시간당 10,320원", "시급·주휴수당"],
                ["한국은행 기준금리", "연 3.25% (2026-12-07 확인 기준)", "전월세 전환"],
                ["전월세 전환율 법정 상한", "연 5.25% (기준금리 + 2%p)", "전월세 전환"],
                ["이자소득세 (일반과세)", "15.4% (소득세 14% + 지방소득세 1.4%)", "예금·적금 이자"],
                ["중개보수 상한요율 (매매)", "0.4~0.7% (거래금액 구간별, 5천만 원 미만 0.6%·한도 25만 원)", "중개보수"],
                ["중개보수 상한요율 (임대차)", "0.3~0.6% (월세는 환산보증금 기준)", "중개보수"],
                ["취득세 (1주택)", "6억 원 이하 1% · 6~9억 원 구간 1~3% · 9억 원 초과 3%", "취득세"],
                ["청약가점", "84점 만점 (무주택 32 + 부양가족 35 + 통장 17)", "청약가점"],
            ],
        )
        + '<p class="aside-note">기준금리처럼 시장 상황에 따라 바뀌는 값은 한국은행 공시가 바뀌면 전환율 상한도 달라집니다. 세율·요율은 매년 바뀔 수 있으므로 계산 전에 페이지의 확인 시점을 꼭 보세요.</p>'
        + '<h2>어떤 계산기를 언제 쓰나요</h2>'
        + '<ul class="bullets">'
        + '<li><strong>연봉 협상·이직·급여 확인</strong> — 연봉 실수령액 계산기로 세전 연봉과 통장에 들어오는 월 급여의 차이를 확인합니다. 부양가족 수와 식대 비과세를 넣으면 더 가까운 값이 나옵니다.</li>'
        + '<li><strong>목돈 굴리기·적금 비교</strong> — 예금·적금 이자 계산기로 단리·복리, 일반과세·비과세의 차이를 비교합니다. 우대금리는 조건을 충족했을 때의 최종 금리를 넣으세요.</li>'
        + '<li><strong>대출 비교·상환 계획</strong> — 대출 상환 계산기로 원리금균등·원금균등·만기일시의 월 납입액과 총 이자를 비교합니다.</li>'
        + '<li><strong>전세·월세 협상</strong> — 전월세 전환 계산기로 보증금과 월세를 서로 바꿔 환산보증금과 법정 상한을 확인합니다.</li>'
        + '<li><strong>아르바이트·단기 근로</strong> — 시급·주휴수당 계산기로 주급·월급과 최저임금 위반 여부를 확인합니다.</li>'
        + '<li><strong>집을 사고팔 때</strong> — 중개보수 계산기와 취득세 계산기로 계약 전에 내야 할 비용을 미리 가늠합니다.</li>'
        + '<li><strong>청약 준비</strong> — 청약가점 계산기로 무주택기간·부양가족·청약통장 점수를 합산해 84점 만점 기준 내 위치를 확인합니다.</li>'
        + "</ul>"
        + '<h2>계산 결과를 더 정확하게 쓰려면</h2>'
        + "<p>계산기는 회사·금융기관·계약 조건을 단순화한 공식을 씁니다. 결과 숫자와 함께 어떤 가정이 들어갔는지(예: 상여금 제외, 우대금리 미반영, 연말정산 공제 미반영)를 확인하고, 중요한 계약이나 신고 전에는 담당 기관의 공식 계산기와 안내를 함께 확인하세요. 각 계산기 페이지에는 계산 공식, 입력값에 따른 계산 예시, 자주 틀리는 포인트, 공식 자료 링크를 함께 실었습니다.</p>"
    )
    build_category(
        dist, cfg, ctx, "calculator",
        f'금융·생활 계산기 {len(content_tools.of_category("calculator"))}종',
        CATEGORY_INFO["calculator"]["lead"],
        CATEGORY_INFO["calculator"]["eyebrow"],
        CATEGORY_INFO["calculator"]["meta"],
        "\n".join(tool_card(t) for t in content_tools.of_category("calculator")),
        "card-grid",
        calc_intro,
        aside_links("계산기 바로가기", [(t["nav"], f"/calculators/{t['slug']}.html") for t in content_tools.of_category("calculator")])
        + '<div class="aside-card"><h2>이용 전 확인</h2><ul class="bullets"><li>결과는 참고용이며 법적·금융적 판단의 근거가 되지 않습니다.</li><li>세율·요율은 매년 바뀌므로 페이지의 확인 시점을 보세요.</li><li>입력값은 서버로 전송되지 않습니다.</li></ul></div>',
        calc_faq,
        ["tool", "support", "benefits"],
        CATEGORY_INFO["calculator"]["description"],
        extra=calc_extra,
    )

    # ---------------------------------------------------------- tools
    tools_intro = [
        "취업 준비와 일정 관리에 필요한 도구를 모았습니다. 자기소개서 글자수 제한, 학교별로 다른 학점 만점, 토익·오픽·토익스피킹 점수 비교, 시험일·전역일까지 남은 날짜, 2026·2027년 공휴일과 연차, 졸업까지 필요한 학점처럼 손으로 세면 헷갈리는 일을 바로 계산합니다.",
        "글자수 세기는 공백 포함·제외, UTF-8 바이트, 단어 수, 읽기 시간을 동시에 보여주고 1,000자 기준 진행률을 표시합니다. 학점 변환과 어학 점수 환산은 공식 환산표가 아니므로 참고 범위로만 사용하고, 지원 기관의 기준을 우선하세요.",
        "D-day 계산기는 목표일까지 남은 날짜와 100일·1주년·1,000일째 날짜를 함께 보여줍니다. 공휴일·연차 계산기는 관공서 공휴일 규정과 근로기준법 제60조를, 전역일 계산기는 병무청 복무기간을, 졸업학점 계산기는 학점 가중평균을 기준으로 합니다. 모든 도구는 설치 없이 동작하며 입력한 내용은 서버로 전송되지 않습니다. 최근 입력값은 다시 쓰기 편하도록 이 브라우저에만 저장되고, 초기화 버튼으로 지울 수 있습니다.",
    ]
    tools_faq = [
        ("글자수는 어떤 기준으로 세나요?", "공백 포함 글자수, 공백 제외 글자수, UTF-8 바이트, 단어 수, 줄 수를 함께 표시합니다. 지원 기관의 기준이 공백 포함인지 바이트인지 확인한 뒤 해당 수치를 보세요."),
        ("학점 변환 결과를 지원서에 그대로 써도 되나요?", "지원 기관이 자체 환산표를 안내하면 그 기준을 우선해야 합니다. 이 도구의 결과는 단순 비례 환산이라 학교·기업별 공식 환산과 차이가 날 수 있습니다."),
        ("어학 점수 환산은 공식인가요?", "공식 환산표가 아닙니다. 토익·오픽·토익스피킹은 평가 방식이 달라 1:1 변환이 불가능하며, 이 도구는 채용 시장에서 통용되는 참고 범위를 보여줍니다."),
        ("공휴일은 어떤 기준으로 정리했나요?", "관공서의 공휴일에 관한 규정(대통령령 제36290호)과 우주항공청의 2026·2027년 월력요항을 기준으로 정리했습니다. 2026년부터 노동절과 제헌절이 공휴일로 추가되었고, 임시공휴일과 선거일은 정부가 따로 정합니다."),
        ("입력한 글이 저장되나요?", "모든 계산은 브라우저에서만 이뤄지고 서버로 전송되지 않습니다. 다시 방문했을 때 이어서 쓸 수 있도록 최근 입력값만 이 브라우저에 저장되며, 초기화 버튼으로 지울 수 있습니다."),
    ]
    tools_extra = (
        "<h2>상황별로 골라 쓰는 도구</h2>"
        "<ul class=\"bullets\">"
        "<li><strong>자기소개서·지원서 작성</strong> — 글자수 세기로 공백 포함·제외·바이트 수를 확인하고, 학점 환산·어학 점수 비교로 지원 자격선을 가늠합니다.</li>"
        "<li><strong>시험·면접·여행 준비</strong> — D-day 계산기로 목표일까지 남은 날짜와 100일·1주년 날짜를 확인합니다.</li>"
        "<li><strong>휴가 계획</strong> — 공휴일·연차 계산기로 2026·2027년 공휴일, 내 연차 발생일수와 남은 연차를 함께 확인합니다.</li>"
        "<li><strong>군 복무 중</strong> — 전역일·복무율 계산기로 전역일, 복무 진행률, 진급 예정일을 확인합니다.</li>"
        "<li><strong>졸업 준비</strong> — 졸업학점 계산기로 남은 학기에 필요한 평균 평점을 계산하고, 학점 환산으로 목표 평점을 확인합니다.</li>"
        "</ul>"
        "<h2>도구별 기준과 한계</h2>"
        + table_html(
            ["도구", "기준", "결과를 쓸 때 주의할 점"],
            [
                ["글자수 세기", "공백 포함·제외 글자, UTF-8 바이트, 단어·줄 수", "지원 기관의 기준(공백 포함/제외, 바이트)을 먼저 확인"],
                ["학점 환산", "만점을 100으로 놓은 단순 비례 환산", "학교·기업의 공식 환산표가 있으면 그 기준을 우선"],
                ["어학 점수 비교", "채용 시장에서 통용되는 참고 구간", "공식 환산표가 아니므로 공고의 지정 시험·기준 점수를 우선"],
                ["D-day", "한국 시간 자정 기준 양력 계산, 100일은 목표일을 1일로 셈", "음력 기념일·법정 기한은 별도로 확인"],
                ["공휴일·연차", "관공서의 공휴일에 관한 규정, 근로기준법 제60조", "회사가 회계연도 기준으로 연차를 부여하면 일수가 달라짐"],
                ["전역일·복무율", "병역법상 육군·해병 18개월, 해군 20개월, 공군·사회복무 21개월", "실제 전역일·진급일은 부대 복무기록·인사명령이 우선"],
                ["졸업 필요학점", "모든 과목의 학점 수가 같다고 가정한 가중평균", "P/NP 과목과 재수강, 학교별 졸업 요건은 별도 확인"],
            ],
        )
        + '<p class="aside-note">모든 도구는 설치 없이 브라우저에서 동작하며 입력값을 서버로 보내지 않습니다. 각 도구 페이지에는 계산 예시, 공식과 기준, 주의할 점, 공식 자료 링크가 함께 있습니다.</p>'
    )
    build_category(
        dist, cfg, ctx, "tool",
        f'취업·실용 툴 {len(content_tools.of_category("tool"))}종',
        CATEGORY_INFO["tool"]["lead"],
        CATEGORY_INFO["tool"]["eyebrow"],
        CATEGORY_INFO["tool"]["meta"],
        "\n".join(tool_card(t) for t in content_tools.of_category("tool")),
        "card-grid",
        tools_intro,
        aside_links("툴 바로가기", [(t["nav"], f"/tools/{t['slug']}.html") for t in content_tools.of_category("tool")])
        + '<div class="aside-card"><h2>이용 전 확인</h2><ul class="bullets"><li>글자수 기준은 지원 기관마다 다릅니다.</li><li>학점·어학 환산은 참고용입니다.</li><li>입력값은 서버로 전송되지 않습니다.</li></ul></div>',
        tools_faq,
        ["calculator", "support", "games"],
        CATEGORY_INFO["tool"]["description"],
        extra=tools_extra,
    )

    # ---------------------------------------------------------- games
    games = [d for d in deals if d.get("status") in ("active", "upcoming")]
    game_cards = "\n".join(game_card(d) for d in games)
    if not game_cards:
        game_cards = (
            '<div class="empty-state" style="grid-column:1/-1"><strong>지금 확인된 무료 배포가 없습니다.</strong>'
            "공식 스토어에 다음 배포가 공개되면 자동으로 표시됩니다.</div>"
        )
    schedule_rows = []
    for deal in games:
        schedule_rows.append(
            (
                deal.get("title", ""),
                deal.get("store_name", ""),
                fmt_dt(deal.get("start_kst")) if deal.get("start_kst") else "—",
                fmt_dt(deal.get("end_kst")),
                "진행 중" if deal.get("status") == "active" else "예정",
            )
        )
    schedule_html = ""
    if schedule_rows:
        schedule_html = (
            '<h2>이번 무료 배포 일정</h2>'
            + table_html(["게임", "스토어", "시작 (KST)", "종료 (KST)", "상태"], schedule_rows)
        )
    games_intro = [
        "무료 게임 페이지는 에픽게임즈 스토어와 스팀 스토어의 공식 응답을 그대로 사용합니다. 게임 이름과 정가, 무료 시작·종료 시각, 한국어 지원 여부를 확인하고 한국시간(KST)으로 변환해 표시합니다.",
        "에픽게임즈의 주간 무료 게임은 보통 금요일 오전 1시(KST)에 바뀌고, 기간 안에 받으면 계정에 남습니다. 스팀의 100% 할인도 기간 내에 받으면 소장되지만, 무료 주말처럼 기간에만 플레이할 수 있는 형태와는 다릅니다. 이 사이트는 확인 가능한 100% 할인 항목만 싣습니다.",
        "기간이 확인되지 않은 항목, 지역 제한이 불명확한 항목은 게시하지 않습니다. 수집에 실패하면 마지막으로 확인된 데이터를 유지하고 화면에 지연 안내를 표시합니다.",
    ]
    games_faq = [
        ("무료 게임은 언제 바뀌나요?", "에픽게임즈 주간 무료 게임은 보통 금요일 오전 1시(KST)에 다음 게임으로 바뀝니다. 목록의 시작·종료 시각을 확인하세요."),
        ("받은 게임은 계속 내 계정에 남나요?", "기간 내에 받으면 계정에 남는 영구 소장 형태입니다. 다만 무료 주말이나 기간 한정 플레이는 소장이 아니므로 상세 페이지의 안내를 확인하세요."),
        ("한국 계정으로도 받을 수 있나요?", "이 사이트는 처음부터 한국(KR) 기준으로 데이터를 요청합니다. 에픽게임즈는 country=KR, 스팀은 cc=kr로 확인한 항목만 싣습니다. 게임별 지역 제한은 공식 페이지를 확인하세요."),
        ("왜 스팀 무료 주말은 보이지 않나요?", "스팀 무료 주말은 100% 할인과 별개로 운영되어 공식 검색에 같은 방식으로 잡히지 않습니다. 확인 가능한 100% 할인 항목만 게시합니다."),
        ("정보가 실제 스토어와 다르면 어떻게 하나요?", "상세 페이지의 공식 링크와 확인 시각을 확인한 뒤, 문의 페이지로 알려 주세요. 가격과 기간은 항상 공식 스토어 안내를 우선합니다."),
    ]
    games_calendar = (
        '<section class="aside-card" aria-labelledby="calendar-heading"><h2 id="calendar-heading">무료 게임 마감 알림</h2>'
        '<p>캘린더에서 마감 일정을 확인하세요. 새 일정은 이 사이트가 자동으로 갱신합니다.</p>'
        f'<p><a class="btn btn-ghost btn-sm" href="{esc(base.replace("https://", "webcal://", 1))}/games/deadlines.ics" '
        'onclick="if (typeof gtag === \'function\') gtag(\'event\', \'game_calendar_subscribe_click\');">캘린더 구독</a></p>'
        '<details><summary>구독 버튼이 열리지 않나요?</summary>'
        '<p>iPhone은 캘린더 앱의 캘린더 → 캘린더 추가 → 구독 캘린더 추가에 아래 주소를 붙여넣으세요.</p>'
        f'<p><input type="url" readonly aria-label="무료 게임 캘린더 구독 주소" style="max-width:100%;width:25rem" value="{esc(base)}/games/deadlines.ics"></p></details>'
        '<p class="aside-note">반영 시점과 알림은 캘린더 앱 설정에 따라 달라요. 특정 게임만 챙기려면 상세 페이지에서 일정을 저장하세요.</p></section>'
    )
    games_aside = (
        '<div class="aside-card"><h2>데이터 기준</h2><dl class="fact-list">'
        f"<div><dt>마지막 수집</dt><dd>{esc(fmt_full(ctx.get('GENERATED_AT_ISO')))}</dd></div>"
        f"<div><dt>진행 중</dt><dd>{len([d for d in games if d.get('status') == 'active'])}건</dd></div>"
        f"<div><dt>예정</dt><dd>{len([d for d in games if d.get('status') == 'upcoming'])}건</dd></div>"
        "<div><dt>갱신</dt><dd>09·15·21시</dd></div>"
        "</dl></div>"
        + aside_links("바로가기", [("지난 배포 기록", "/archive.html"), ("무료 게임 받는 방법", "/guide.html"), ("홈", "/")])
    )
    games_extra = (
        "<h2>무료 게임, 이렇게 받으세요</h2>"
        '<ol class="steps">'
        "<li><strong>공식 페이지 접속·로그인</strong>상세 페이지의 공식 스토어 링크를 열고 에픽게임즈 계정 또는 스팀 계정으로 로그인합니다.</li>"
        "<li><strong>가격이 0원인지 확인</strong>게임 페이지의 가격 표시가 무료(0원)인지 확인합니다. 정가 표시가 그대로라면 기간이 끝났거나 지역·계정 조건이 맞지 않는 것입니다.</li>"
        "<li><strong>‘받기’를 눌러 라이브러리 추가</strong>무료 소장 배포는 카드 정보를 새로 입력하지 않습니다. 스토어가 결제 수단을 요구하면 가격이 0원인지 다시 확인하고, 이상하면 진행하지 마세요.</li>"
        "<li><strong>라이브러리에서 확인</strong>받은 뒤 바로 설치하지 않아도 소장 상태는 유지됩니다. 무료 기간이 끝나면 정가로 돌아가므로 마감 전에 받아 두는 것이 안전합니다.</li>"
        "</ol>"
        "<h2>에픽게임즈와 스팀, 무엇이 다른가요</h2>"
        + table_html(
            ["구분", "에픽게임즈 스토어", "스팀"],
            [
                ["주요 무료 배포", "매주 주간 무료 게임(보통 금요일 오전 1시 KST 교체)", "기간 한정 100% 할인 및 무료 배포"],
                ["소장 방식", "기간 내 받으면 계정에 영구 소장", "기간 내 받으면 계정에 영구 소장"],
                ["이 사이트 수집 기준", "국가 KR·언어 ko 무료 게임 응답", "cc=kr·한국어 검색 결과 중 100% 할인 항목"],
                ["제외하는 것", "기간·지역이 확인되지 않은 항목", "무료 주말(기간 플레이만 가능)은 100% 할인과 달라 미게시"],
                ["확인 시각", "하루 3회 09·15·21시(KST) 갱신", "하루 3회 09·15·21시(KST) 갱신"],
            ],
        )
        + "<h2>무료 소장과 무료 주말은 다릅니다</h2>"
        + "<p>이 페이지에 올라오는 항목은 기간 안에 받으면 계정에 남는 <strong>무료 소장</strong> 형태입니다. 스팀의 ‘무료 주말’처럼 정해진 기간에만 플레이할 수 있고 기간이 끝나면 다시 구매해야 하는 형태는 무료 소장과 다르므로 따로 구분해 싣지 않습니다. 추가 콘텐츠(DLC)는 본편이 있어야 이용할 수 있는 경우가 많으니 상세 페이지의 요구 사항을 확인하세요.</p>"
        + "<h2>놓치기 쉬운 주의사항</h2>"
        + '<ul class="bullets">'
        + "<li>마감 시각은 한국시간(KST) 기준입니다. 스토어 화면과 다르면 공식 스토어의 표시를 우선하세요.</li>"
        + "<li>게임별 지역 제한이나 계정 정책에 따라 한국 계정에서 받을 수 없는 경우가 있습니다.</li>"
        + "<li>게임 이름이 공개되지 않은 ‘미스터리’ 예고는 공개 시각이 지나면 실제 게임 정보로 바뀝니다.</li>"
        + "<li>가격·기간은 공식 스토어 응답을 바탕으로 하며, 스토어 사정에 따라 예고 없이 바뀔 수 있습니다.</li>"
        + "</ul>"
        + "<h2>마감 일정을 놓치지 않는 방법</h2>"
        + "<p>위의 ‘캘린더 구독’ 버튼을 누르면 앞으로의 무료 게임 마감 일정을 캘린더 앱에 추가할 수 있고, 각 게임 상세 페이지에서는 ‘마감 일정 저장(.ics)’ 링크로 해당 게임의 마감 알림만 따로 저장할 수 있습니다. 이미 끝난 배포는 <a href=\"/archive.html\">지난 기록</a>에서 확인할 수 있고, 같은 게임이 다시 무료로 풀리면 이 페이지에 새로 올라옵니다.</p>"
    )
    schedule_html = games_extra + schedule_html
    build_category(
        dist, cfg, ctx, "games",
        f"이번 주 무료 게임 {len(games)}건",
        CATEGORY_INFO["games"]["lead"],
        CATEGORY_INFO["games"]["eyebrow"],
        f"마지막 확인 {fmt_full(ctx.get('GENERATED_AT_ISO'))} · 에픽게임즈·스팀 공식 응답",
        game_cards,
        "card-grid",
        games_intro,
        games_aside,
        games_faq,
        ["benefits", "tool", "calculator"],
        CATEGORY_INFO["games"]["description"],
        extra=schedule_html,
        featured=games_calendar,
    )

    # ---------------------------------------------------------- benefits
    events = [b for b in benefits if b.get("type") == "event"]
    services = [b for b in benefits if b.get("type") == "service"]
    events.sort(key=lambda b: (b.get("status") == "ended", b.get("deadline") or ""))
    ordered = events + services
    benefit_rows = "\n".join(benefit_row(b) for b in ordered)
    benefits_intro = [
        "혜택 페이지는 공공기관·대기업이 공식 페이지에 공고한 경품 이벤트와, 누구나 이용할 수 있는 상시 생활 혜택을 구분해 보여줍니다. 경품은 마감일과 경품 수량을 함께 표시하고, 마감이 지나면 자동으로 종료 처리합니다.",
        "생활 혜택은 카드 포인트 통합조회, 국세·건강보험 환급금 조회, 복지로·고용24·정부24 보조금24처럼 매달 확인할 가치가 있는 서비스입니다. 가입이나 결제를 유도하지 않고 공식 페이지로만 연결합니다.",
        "이 사이트는 경품 응모를 대신 해 주지 않습니다. 응모에 필요한 개인정보는 주최 기관의 공식 페이지에서만 입력하고, 당첨자 발표와 경품 지급은 공고의 안내를 따르세요.",
    ]
    benefits_faq = [
        ("경품 이벤트는 어떻게 확인하나요?", "주최 기관의 공식 공고 페이지에서 기간·경품·응모 자격을 직접 확인한 뒤, 확인 시점과 공식 링크를 함께 게시합니다. 공고가 사라지거나 기간이 끝나면 종료 처리합니다."),
        ("응모를 대신 해 주나요?", "아니요. 이 사이트는 정보만 제공하며, 응모는 공식 페이지에서 본인이 진행해야 합니다. 개인정보를 대신 입력하거나 대신 제출하지 않습니다."),
        ("마감이 지난 이벤트는 어디로 가나요?", "자동으로 종료 상태로 바뀌어 혜택 목록 아래에 표시되고, 지난 기록 페이지에서도 확인할 수 있습니다."),
        ("생활 혜택은 어떤 기준으로 골랐나요?", "누구나 이용할 수 있고 공식 기관이 운영하며, 개인정보 입력이 최소화된 서비스를 우선했습니다. 카드 포인트·환급금·복지 서비스처럼 실제로 돈이나 시간을 아낄 수 있는 항목입니다."),
        ("경품 당첨 확률을 높이는 방법이 있나요?", "확률을 보장할 수는 없습니다. 응모 자격을 정확히 확인하고, 중복 응모 제한을 지키며, 마감 전에 여유 있게 제출하는 것이 안전합니다."),
    ]
    benefits_aside = (
        '<div class="aside-card"><h2>한눈에 보기</h2><dl class="fact-list">'
        f"<div><dt>진행 중 경품</dt><dd>{len([b for b in events if b.get('status') == 'active'])}건</dd></div>"
        f"<div><dt>상시 혜택</dt><dd>{len(services)}건</dd></div>"
        f"<div><dt>마지막 확인</dt><dd>{esc(fmt_full(ctx.get('GENERATED_AT_ISO')))}</dd></div>"
        "</dl></div>"
        + aside_links("바로가기", [("지난 혜택 기록", "/archive.html"), ("청년 지원금 가이드", "/support/"), ("홈", "/")])
    )
    benefits_extra = (
        "<h2>상시 생활 혜택, 어디서 무엇을 확인하나요</h2>"
        "<p>경품 이벤트와 달리 마감 없이 언제든 이용할 수 있는 공식 조회·신청 서비스입니다. 아래 순서로 하나씩 확인하면 놓친 돈을 찾기 쉽습니다.</p>"
        + table_html(
            ["확인할 것", "공식 창구", "준비물·포인트"],
            [
                ["카드 포인트 통합조회", "카드포인트 통합조회 (여신금융협회)", "카드·본인인증, 1원 이상 포인트를 계좌로 환급"],
                ["국세 환급금", "국세청 홈택스", "본인인증, 종합소득세·부가세 환급 계좌 확인"],
                ["건강보험 환급금", "국민건강보험공단", "본인인증, 착오·과오납 보험료 조회 및 신청"],
                ["복지 서비스", "복지로", "맞춤형 급여·서민금융·주거 지원 안내 확인"],
                ["취업·고용 지원", "고용24", "구직 등록, 실업급여·직업훈련·취업 지원금 확인"],
                ["정부 보조금", "정부24 보조금24", "나이·가구·소득 조건으로 받을 수 있는 혜택 조회"],
            ],
        )
        + "<h2>공식 경품 이벤트인지 확인하는 방법</h2>"
        + '<ul class="bullets">'
        + "<li><strong>주소가 공식 도메인인지 확인</strong> 주최 기관·기업의 공식 홈페이지 도메인(.go.kr, .or.kr, 공식 기업 도메인)에서 공고가 열리는지 봅니다.</li>"
        + "<li><strong>공고문에 기간·경품·발표일이 있는지 확인</strong> 기간, 경품 수량, 당첨자 발표 방법이 적혀 있지 않으면 공식 이벤트로 보기 어렵습니다.</li>"
        + "<li><strong>과도한 개인정보를 요구하지 않는지 확인</strong> 이름·연락처 외에 주민등록번호 전체, 계좌 비밀번호, 카드번호, 인증번호를 요구하면 응모하지 마세요.</li>"
        + "<li><strong>수수료·송금을 요구하지 않는지 확인</strong> 당첨을 이유로 세금·수수료·배송비를 먼저 내라는 연락은 사칭일 수 있습니다.</li>"
        + "<li><strong>당첨 발표를 공식 채널에서 확인</strong> 문자나 전화만으로 당첨을 알리고 링크를 누르게 하면 공식 홈페이지 공지를 먼저 확인하세요.</li>"
        + "</ul>"
        + "<h2>응모 전 체크리스트</h2>"
        + '<ol class="steps">'
        + "<li><strong>자격 확인</strong>연령·거주지·회원 여부 등 응모 자격을 공고에서 확인합니다.</li>"
        + "<li><strong>마감 시각 확인</strong>마감일의 ‘23:59’ 같은 정확한 시각과 시간대(KST)를 확인합니다.</li>"
        + "<li><strong>중복 응모 제한 확인</strong>같은 이벤트에 여러 번 응모하면 모두 무효가 될 수 있습니다.</li>"
        + "<li><strong>개인정보 동의 항목 확인</strong>필수 항목만 동의하고, 광고·마케팅 수신 동의는 원하지 않으면 체크하지 않습니다.</li>"
        + "<li><strong>공식 페이지에서 직접 응모</strong>요긴데이는 정보만 제공하며 응모를 대행하지 않습니다.</li>"
        + "</ol>"
        + "<h2>청년·대학생이라면 함께 챙길 것</h2>"
        + "<p>경품·환급금 외에 매년 모집하는 정부지원금은 금액이 크고 신청 기간이 짧습니다. <a href=\"/support/\">정부지원금 가이드</a>에서 청년월세지원·청년미래적금·국민취업지원제도·국가장학금·K-패스(모두의 카드)의 2026년 기준 조건과 신청 방법을 확인하세요. 자세한 활용 방법은 <a href=\"/guide.html\">사이트 이용 안내</a>에도 정리해 두었습니다.</p>"
    )
    build_category(
        dist, cfg, ctx, "benefits",
        f"공공기관 경품과 생활 혜택 {len(ordered)}건",
        CATEGORY_INFO["benefits"]["lead"],
        CATEGORY_INFO["benefits"]["eyebrow"],
        f"마지막 확인 {fmt_full(ctx.get('GENERATED_AT_ISO'))} · 공식 공고 기준",
        benefit_rows or '<div class="empty-state"><strong>확인된 혜택이 없습니다.</strong>새 공고가 확인되면 표시됩니다.</div>',
        "benefit-list",
        benefits_intro,
        benefits_aside,
        benefits_faq,
        ["support", "games", "calculator"],
        CATEGORY_INFO["benefits"]["description"],
        extra=benefits_extra,
    )

    # ---------------------------------------------------------- support
    support_intro = [
        "정부지원금 가이드는 청년·대학생이 실제로 신청할 수 있는 제도를 골라 2026년 공식 자료로 정리했습니다. 청년월세지원과 버팀목 전세자금대출, 청년미래적금과 청년내일저축계좌, 국민취업지원제도, 국가장학금, 모두의 카드(K-패스)를 다룹니다.",
        "각 가이드에는 대상·금액·신청 기간·필요 서류와 공식 링크를 함께 실었습니다. 금액과 일정은 매년 바뀌므로 페이지의 확인 시점을 보고, 신청 전에는 반드시 공식 공고를 다시 확인하세요.",
        "이 사이트는 지원금 신청을 대행하지 않습니다. 신청은 정부24·복지로·고용24·한국장학재단 같은 공식 창구에서 본인이 진행하고, 수수료를 요구하는 업체는 이용하지 마세요.",
    ]
    support_faq = [
        ("지원금 금액은 정확한가요?", "2026년 12월 7일 공식 기관 안내를 기준으로 정리했습니다. 제도는 매년 바뀌므로 신청 전 공식 공고의 최신 금액과 일정을 확인하세요."),
        ("신청을 대신 해 주나요?", "아니요. 정보와 링크만 제공하며, 신청은 정부24·복지로·고용24 등 공식 창구에서 본인이 진행해야 합니다."),
        ("내가 받을 수 있는 지원금을 한 번에 알 수 있나요?", "정부24 보조금24에서 나이·가구·소득 조건으로 조회할 수 있습니다. 이 사이트의 가이드는 대표 제도의 조건과 신청 방법을 자세히 설명하는 보조 자료입니다."),
        ("청년도약계좌는 아직 가입할 수 있나요?", "2025년 12월 31일로 신규 가입이 종료되었습니다. 2026년에는 후속 상품인 청년미래적금을 확인하세요."),
        ("지원금을 받으면 세금을 내나요?", "제도별로 다릅니다. 대부분의 복지 지원금은 비과세이지만, 일부 사업소득·근로소득과 합산되는 경우가 있으니 국세청 안내를 확인하세요."),
    ]
    support_aside = (
        '<div class="aside-card"><h2>가이드 목록</h2><ul class="aside-links">'
        + "".join(f'<li><a href="/support/{g["slug"]}.html">{esc(g["nav"])}</a></li>' for g in content_support.SUPPORT)
        + "</ul></div>"
        '<div class="aside-card"><h2>확인 원칙</h2><ul class="bullets">'
        "<li>2026년 공식 기관 자료 기준</li>"
        "<li>금액·일정·자격을 함께 표시</li>"
        "<li>신청은 공식 창구에서만</li>"
        "</ul></div>"
    )
    support_extra = (
        "<h2>지원금, 이 순서로 찾으면 놓치지 않습니다</h2>"
        '<ol class="steps">'
        "<li><strong>내 조건으로 한 번에 조회</strong>정부24 보조금24에서 나이·가구·소득 조건을 넣으면 받을 수 있는 중앙부처·지자체 혜택이 나옵니다.</li>"
        "<li><strong>분야별 공식을 확인</strong>주거는 마이홈·기금e든든, 금융은 서민금융진흥원, 취업은 고용24, 장학금은 한국장학재단, 교통은 K-패스 홈페이지를 봅니다.</li>"
        "<li><strong>모집 기간과 예산 확인</strong>같은 제도라도 해마다 신청 기간과 인원이 바뀝니다. 2026년에 마감된 사업은 다음 모집을 기다려야 합니다.</li>"
        "<li><strong>서류 미리 준비</strong>주민등록등본·가족관계증명서·소득 증빙·임대차계약서·통장 사본처럼 반복해서 쓰는 서류를 먼저 챙깁니다.</li>"
        "<li><strong>신청 후 상태 확인</strong>신청만으로 끝나지 않습니다. 심사 결과·보완 요청·지급 일정을 공식 창구에서 확인합니다.</li>"
        "</ol>"
        "<h2>공식 신청·확인 창구</h2>"
        + table_html(
            ["창구", "확인할 수 있는 것"],
            [
                ["정부24 보조금24", "내 조건에 맞는 중앙부처·지자체 지원금 통합 조회"],
                ["복지로", "청년월세지원·복지 급여 신청 및 진행 상태 확인"],
                ["마이홈포털·기금e든든", "청년 주거 지원 안내, 버팀목 전세자금대출 한도·금리"],
                ["고용24", "국민취업지원제도·실업급여·직업훈련 신청"],
                ["한국장학재단", "국가장학금 신청, 구간·성적 기준 확인"],
                ["K-패스(모두의 카드)", "대중교통 환급 카드 등록과 환급 조건 확인"],
            ],
        )
        + "<h2>읽을 때 꼭 확인할 것</h2>"
        + '<ul class="bullets">'
        + "<li><strong>확인 시점</strong> 각 가이드에는 공식 자료를 확인한 날짜가 표시됩니다. 그 뒤 제도가 바뀌었을 수 있으니 신청 전 공고를 다시 확인하세요.</li>"
        + "<li><strong>2026년 기준</strong> 금액·소득 기준·모집 일정은 2026년 안내를 기준으로 정리했습니다. 2027년 공고가 나오면 바꿔야 할 수 있습니다.</li>"
        + "<li><strong>중복 수혜·환수 조건</strong> 비슷한 지원금을 동시에 받으면 환수·제한 대상이 될 수 있습니다. 신청 전에 중복 가능 여부를 확인하세요.</li>"
        + "<li><strong>사칭·수수료 주의</strong> 정부지원금 신청을 이유로 수수료를 요구하거나 개인정보를 대신 입력해 주는 업체는 공식 창구가 아닙니다.</li>"
        + "<li><strong>세금·소득 합산</strong> 지원금에 따라 소득으로 합산되거나 과세될 수 있으니 국세청 안내를 확인하세요.</li>"
        + "</ul>"
        + '<p class="aside-note">각 가이드 페이지에는 대상·금액·신청 기간을 담은 표, 신청 순서, 준비 서류, 놓치기 쉬운 주의사항, 공식 링크, 자주 묻는 질문이 함께 있습니다.</p>'
    )
    build_category(
        dist, cfg, ctx, "support",
        f"청년·대학생 지원금 {len(content_support.SUPPORT)}편",
        CATEGORY_INFO["support"]["lead"],
        CATEGORY_INFO["support"]["eyebrow"],
        f"공식 자료 확인 {fmt_full(ctx.get('GENERATED_AT_ISO'))} · 2026년 기준",
        "\n".join(support_card(g) for g in content_support.SUPPORT),
        "card-grid",
        support_intro,
        support_aside,
        support_faq,
        ["calculator", "benefits", "tool"],
        CATEGORY_INFO["support"]["description"],
        extra=support_extra,
    )


# --------------------------------------------------------------------------- #
# tool pages
# --------------------------------------------------------------------------- #
def build_tools(dist: Path, cfg: dict, ctx: dict) -> None:
    base = cfg["base_url"].rstrip("/")
    for tool in content_tools.TOOLS:
        cat_key = tool["category"]
        cat_info = CATEGORY_INFO[cat_key]
        url = f"/{'calculators' if cat_key == 'calculator' else 'tools'}/{tool['slug']}.html"
        related = [content_tools.by_slug(s) for s in tool["related"] if s != tool["slug"]]
        related_cards = "\n".join(tool_card(t) for t in related[:3])
        if tool.get("guide"):
            try:
                related_cards += "\n" + support_card(content_support.by_slug(tool["guide"]))
            except KeyError:
                pass
        cat_links = "\n".join(
            f'<li><a href="/{cat_key == "calculator" and "calculators" or "tools"}/{t["slug"]}.html">{esc(t["nav"])}</a></li>'
            for t in content_tools.of_category(cat_key)
            if t["slug"] != tool["slug"]
        )
        tool_word = "계산기" if cat_key == "calculator" else "도구"
        aside_facts = (
            f"<div><dt>업데이트</dt><dd>{esc(tool['updated'])}</dd></div>"
            f"<div><dt>분류</dt><dd>{esc(cat_info['name'])}</dd></div>"
            "<div><dt>이용</dt><dd>무료·회원가입 없음</dd></div>"
            "<div><dt>입력값</dt><dd>서버 전송 없음</dd></div>"
        )
        page_ctx = dict(ctx)
        page_ctx.update(
            {
                "TITLE": tool["meta_title"],
                "DESCRIPTION": clip(tool["meta_description"], 158),
                "CANONICAL": base + url,
                "OG_TYPE": "website",
                "NAV_CALC" if cat_key == "calculator" else "NAV_TOOLS": ' class="is-active"',
                "BODY_CLASS": "page-tool",
                "BREADCRUMB": tool["title"],
                "CATEGORY_URL": cat_info["url"],
                "CATEGORY_NAME": cat_info["name"],
                "H1": tool["title"],
                "EMOJI": tool["emoji"],
                "LEAD": tool["lead"],
                "UPDATED": tool["updated"],
                "SOURCE_NOTE": "공식 요율·공식 자료 기준",
                "TOOL_UI": tool["ui"],
                "EXTRA_SECTION": tool.get("extra_section", ""),
                "TOOL_WORD": tool_word,
                "EXAMPLE_HEADING": "계산 예시" if cat_key == "calculator" else "활용 예시",
                "INTRO_PARAS": paras(tool["intro"]),
                "HOW_STEPS": steps_html(tool["how"]),
                "FORMULA_INTRO": esc(tool["formula_intro"]),
                "FORMULA_PARAS": bullets(tool["formula"]),
                "EXAMPLES_INTRO": esc(
                    tool.get("examples_intro")
                    or "아래 예시는 이 페이지의 계산 공식과 기준값을 그대로 적용한 결과입니다. 입력값을 바꾸면 결과도 달라지니, 내 상황과 비슷한 예시로 감을 잡은 뒤 직접 계산해 보세요."
                ),
                "EXAMPLES_HTML": examples_html(tool.get("examples", [])),
                "PITFALL_ITEMS": bullets(tool.get("pitfalls") or tool["cautions"]),
                "SOURCE_LINKS": sources_html(tool.get("sources") or []),
                "CAUTION_ITEMS": bullets(tool["cautions"]),
                "FAQ_HTML": faq_html(tool["faq"]),
                "RELATED_CARDS": related_cards,
                "ASIDE_FACTS": aside_facts,
                "ASIDE_NOTE": "계산 결과는 참고용입니다. 공식 기준과 계약 조건을 함께 확인하세요.",
                "CATEGORY_LINKS": cat_links,
                "JSONLD": jsonld_script(
                    {
                        "@context": "https://schema.org",
                        "@graph": [
                            breadcrumb_jsonld(base, [("홈", "/"), (cat_info["name"], cat_info["url"]), (tool["title"], url)]),
                            {
                                "@type": "WebApplication",
                                "name": tool["title"],
                                "url": base + url,
                                "description": tool["meta_description"],
                                "applicationCategory": tool["app_category"],
                                "operatingSystem": "All",
                                "inLanguage": "ko",
                                "isAccessibleForFree": True,
                                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
                                "isPartOf": site_node(cfg),
                            },
                            {
                                "@type": "FAQPage",
                                "mainEntity": [
                                    {
                                        "@type": "Question",
                                        "name": q,
                                        "acceptedAnswer": {"@type": "Answer", "text": a},
                                    }
                                    for q, a in tool["faq"]
                                ],
                            },
                        ],
                    }
                ),
            }
        )
        page_ctx["CONTENT"] = render("tool.html", page_ctx)
        write_page(dist, url.lstrip("/"), render("base.html", page_ctx))


# --------------------------------------------------------------------------- #
# game detail pages
# --------------------------------------------------------------------------- #
def game_faq(deal: dict) -> list[tuple[str, str]]:
    end = fmt_dt(deal.get("end_kst"), year=True)
    store = deal.get("store_name", "")
    price = won(deal.get("price_krw")) or "정가 미정"
    faq = [
        (
            "무료로 받으면 계속 내 계정에 남나요?",
            "이 배포는 기간 내에 받으면 계정에 남는 무료 소장 형태로 안내되어 있습니다. 무료 주말처럼 기간에만 플레이할 수 있는 형태가 아니며, 받은 뒤 설치를 미뤄도 소장 상태는 유지됩니다.",
        ),
        (
            "언제까지 받을 수 있나요?",
            f"{end}까지 받을 수 있습니다. 마감 시각은 한국시간(KST) 기준이며, 스토어 화면과 다르면 공식 페이지의 표시를 우선하세요.",
        ),
        (
            "한국 계정으로도 받을 수 있나요?",
            f"이 항목은 {store}의 한국(KR) 기준 응답으로 확인했습니다. 게임별 지역 제한이나 계정 정책에 따라 받을 수 없는 경우가 있으니 공식 페이지의 안내를 확인하세요.",
        ),
        (
            "결제 정보를 입력해야 하나요?",
            "무료 배포는 가격이 0원으로 표시되며, 일반적으로 카드 정보를 새로 입력하지 않습니다. 스토어가 결제 수단을 요구하면 가격이 0원인지 다시 확인하고, 이상하면 진행하지 마세요.",
        ),
    ]
    if deal.get("base_game"):
        faq.append(
            (
                "본편이 필요한가요?",
                f"이 항목은 {deal['base_game']['name']}의 추가 콘텐츠입니다. 이용하려면 본편을 보유해야 할 수 있으니 공식 페이지의 요구 사항을 확인하세요.",
            )
        )
    if deal.get("kind") == "mystery":
        faq.append(
            (
                "게임 이름이 왜 공개되지 않았나요?",
                "에픽게임즈가 다음 무료 게임을 미스터리로 예고한 상태입니다. 공개 시각이 지나면 실제 게임 이름과 상세 정보가 이 페이지에 반영됩니다.",
            )
        )
    return faq


def ical_text(value: str) -> str:
    return (
        value.replace("\\", "\\\\").replace("\r\n", "\n").replace("\r", "\n")
        .replace("\n", "\\n").replace(";", "\\;").replace(",", "\\,")
    )


def ical_fold(line: str) -> str:
    chunks = []
    current = ""
    size = 0
    for char in line:
        width = len(char.encode("utf-8"))
        if size + width > 75:
            chunks.append(current)
            current = " "
            size = 1
        current += char
        size += width
    return "\r\n".join([*chunks, current])


def build_game_calendars(dist: Path, base: str, deals: list[dict], now: datetime) -> dict[str, str]:
    def utc(value: datetime) -> str:
        return value.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    def write(path: str, events: list[list[str]]) -> None:
        lines = [
            "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//YoginDay//Free Games//KO",
            "CALSCALE:GREGORIAN", "X-WR-CALNAME:요긴데이 무료 게임 마감",
            *[line for event in events for line in event], "END:VCALENDAR",
        ]
        out = dist / path.lstrip("/")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(("\r\n".join(ical_fold(line) for line in lines) + "\r\n").encode("utf-8"))

    files = {}
    events = []
    for deal in deals:
        slug = deal["slug"]
        if not re.fullmatch(r"[A-Za-z0-9_-]+", slug):
            continue
        end = parse_dt(deal.get("end_kst"))
        if not end or end <= now:
            continue
        start = parse_dt(deal.get("start_kst"))
        lead = "PT1H" if (start and end - start <= timedelta(hours=24)) or end - now <= timedelta(hours=24) else "P1D"
        if (start and end - start <= timedelta(hours=1)) or end - now <= timedelta(hours=1):
            lead = "PT10M"
        stamp = parse_dt(deal.get("verified_at")) or now
        identity = str(deal["id"])
        uid = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:32] + "@yoginday"
        detail = f"{base}/games/{slug}.html?utm_source=game_calendar&utm_medium=calendar&utm_campaign=free_game_deadline"
        event = [
            "BEGIN:VEVENT", f"UID:{uid}", f"DTSTAMP:{utc(stamp)}",
            f"DTSTART:{utc(end)}", "DURATION:PT5M", "TRANSP:TRANSPARENT",
            "SUMMARY:" + ical_text(deal["title"] + " 무료 배포 마감"),
            "DESCRIPTION:" + ical_text("마감 전에 공식 스토어에서 받으세요. 최신 일정과 받는 법: " + detail),
            "URL:" + detail, "BEGIN:VALARM", f"TRIGGER:-{lead}", "ACTION:DISPLAY",
            "DESCRIPTION:무료 게임 마감이 다가옵니다.", "END:VALARM", "END:VEVENT",
        ]
        path = f"/games/{slug}-deadline.ics"
        write(path, [event])
        files[identity] = path
        events.append(event)

    write("/games/deadlines.ics", events)
    return files


def build_ended_games(dist: Path, cfg: dict, ctx: dict, history: list[dict]) -> int:
    """기간이 끝난 무료 배포를 ‘종료’ 기록 페이지로 다시 만든다.

    예전에 배포됐던 상세 페이지가 ‘무료·D-day’ 표시 그대로 남지 않도록
    histories를 기반으로 매 빌드마다 덮어쓴다. 검색 색인에서는 제외(noindex)한다.
    """
    base = cfg["base_url"].rstrip("/")
    written = 0
    for entry in history:
        slug = re.sub(r"[^a-z0-9\-]+", "-", str(entry.get("slug") or entry.get("key") or "").lower()).strip("-")
        if not slug:
            continue
        if (dist / "games" / f"{slug}.html").exists():
            continue
        title = entry.get("title") or slug
        store = entry.get("store_name") or "공식 스토어"
        start = fmt_dt(entry.get("start_kst"), year=True) if entry.get("start_kst") else None
        end = fmt_dt(entry.get("end_kst"), year=True)
        price = won(entry.get("price_krw")) or "당시 정가 미확인"
        kind = {"game": "게임", "dlc": "추가 콘텐츠(DLC)", "mystery": "미스터리 무료 배포"}.get(entry.get("kind"), "게임")
        platforms = " · ".join(entry.get("platforms") or ["PC"])
        url = f"/games/{slug}.html"
        period = f"{start}부터 {end}까지" if start else f"{end}까지"
        lead = f"{title}은(는) {store}에서 {period} 무료로 배포되었던 {kind}입니다. 무료 배포는 종료되었습니다."
        notice = (
            f"{title}은(는) {store}에서 {period} 무료로 받을 수 있었던 {kind}입니다. "
            "무료 기간이 끝나 지금은 정가로 판매되거나 판매가 종료되었을 수 있습니다. "
            "이 페이지는 당시 배포 정보를 기록으로 남긴 것이며, 현재 무료로 받을 수 있는 항목이 아닙니다."
        )
        notice2 = (
            "무료 배포는 게임별로 다시 열리기도 하고, 한 번 끝나면 다시 오지 않기도 합니다. "
            "지금 받을 수 있는 항목은 무료 게임 페이지에서, 비슷한 시기에 다시 열렸던 기록은 지난 기록 페이지에서 확인하세요."
        )
        facts = (
            f"<div><dt>스토어</dt><dd>{esc(store)}</dd></div>"
            f"<div><dt>당시 정가</dt><dd>{esc(price)}</dd></div>"
            f"<div><dt>시작</dt><dd>{esc(start or '—')}</dd></div>"
            f"<div><dt>종료</dt><dd>{esc(end)}</dd></div>"
            f"<div><dt>유형</dt><dd>{esc(kind)}</dd></div>"
            f"<div><dt>플랫폼</dt><dd>{esc(platforms)}</dd></div>"
        )
        if entry.get("publisher"):
            facts += f"<div><dt>배급</dt><dd>{esc(entry['publisher'])}</dd></div>"
        if entry.get("genres"):
            facts += f"<div><dt>장르</dt><dd>{esc(' · '.join(entry['genres']))}</dd></div>"
        official_url = entry.get("official_url") or base + "/games/"
        official_label = entry.get("official_label") or "공식 스토어"
        page_ctx = dict(ctx)
        page_ctx.update(
            {
                "TITLE": f"{title} 무료 배포 종료 — {fmt_date(entry.get('end_kst'), year=True)} 마감 | {cfg['site_name']}",
                "DESCRIPTION": clip(lead + " 종료 이후 기록과 다시 무료로 풀릴 때 확인하는 방법입니다.", 156),
                "CANONICAL": base + url,
                "OG_TYPE": "article",
                "ROBOTS": "noindex,follow",
                "NAV_GAMES": ' class="is-active"',
                "H1": title,
                "LEAD": lead,
                "ENDED_AT": fmt_full(entry.get("end_kst")),
                "VERIFIED_AT": fmt_full(entry.get("verified_at")),
                "ARCHIVED_AT": fmt_date(entry.get("archived_at"), year=True),
                "STORE_NAME": esc(store),
                "NOTICE": esc(notice),
                "NOTICE2": esc(notice2),
                "FACTS": facts,
                "OFFICIAL_URL": esc(official_url),
                "OFFICIAL_LABEL": esc(official_label),
                "SOURCE_NAME": esc(entry.get("source_name") or store),
                "JSONLD": jsonld_script(
                    {
                        "@context": "https://schema.org",
                        "@graph": [
                            breadcrumb_jsonld(
                                base,
                                [("홈", "/"), ("무료 게임", "/games/"), (title, url)],
                            ),
                            {
                                "@type": "WebPage",
                                "name": f"{title} 무료 배포 종료 기록",
                                "url": base + url,
                                "description": lead,
                                "inLanguage": "ko",
                                "isPartOf": site_node(cfg),
                            },
                        ],
                    }
                ),
            }
        )
        page_ctx["CONTENT"] = render("game_ended.html", page_ctx)
        write_page(dist, url.lstrip("/"), render("base.html", page_ctx))
        written += 1
    return written


def build_games(dist: Path, cfg: dict, ctx: dict, deals: list[dict]) -> None:
    base = cfg["base_url"].rstrip("/")
    base_games = [d for d in deals if d.get("status") in ("active", "upcoming")]
    calendars = build_game_calendars(dist, base, base_games, datetime.now(KST))
    for deal in base_games:
        url = f"/games/{deal['slug']}.html"
        calendar_path = calendars.get(str(deal["id"]))
        calendar_link = (
            f'<p><a class="btn btn-ghost btn-sm" href="{esc(calendar_path)}" '
            'onclick="if (typeof gtag === \'function\') gtag(\'event\', \'game_calendar_save_click\');">'
            '마감 일정 저장 (.ics)</a></p>'
            '<p class="aside-note">파일을 캘린더에서 열어 추가하세요. 알림이 켜져 있는지 확인하고, 일정이 바뀌면 공식 스토어를 우선하세요.</p>'
            if calendar_path else ""
        )
        store = deal.get("store_name", "공식 스토어")
        price = won(deal.get("price_krw"))
        status_label = "지금 무료" if deal.get("status") == "active" else "곧 무료"
        if deal.get("status") == "upcoming":
            when = f"{fmt_dt(deal.get('start_kst'), year=True)} 공개"
            countdown = "공개까지 " + remaining_text(deal.get("start_kst"))
            aside_note = "아직 받을 수 없습니다. 공개 시각이 지나면 공식 페이지에서 받을 수 있습니다."
            lead = f"{store}에서 {fmt_dt(deal.get('start_kst'))}에 공개되는 무료 배포입니다. 정가는 {price or '미정'}입니다."
        else:
            when = f"{fmt_dt(deal.get('end_kst'), year=True)} 마감"
            countdown = remaining_text(deal.get("end_kst"))
            aside_note = "기간 안에 공식 페이지에서 받으면 계정에 남습니다. 마감은 한국시간(KST) 기준입니다."
            lead = f"{store}에서 {fmt_dt(deal.get('end_kst'), year=True)}까지 무료로 받을 수 있습니다. 정가는 {price or '미정'}입니다."

        period = (
            f"{fmt_dt(deal.get('start_kst'))}부터 {fmt_dt(deal.get('end_kst'))}까지"
            if deal.get("start_kst")
            else f"{fmt_dt(deal.get('end_kst'))}까지"
        )
        intro = [
            f"{deal['title']}, {store}에서 기간 한정으로 무료 배포되는 "
            + ("게임입니다." if deal.get("kind") != "dlc" else "추가 콘텐츠(DLC)입니다.")
            + f" 공식 응답 기준 정가는 {price or '확인되지 않음'}이며, 무료 기간은 {period}입니다.",
            "받는 데 결제 정보를 새로 입력할 필요가 없는 0원 배포입니다. 기간이 지나면 정가로 돌아가므로, 관심이 있으면 마감 전에 라이브러리에 추가해 두는 편이 좋습니다.",
            "아래 설명은 공식 스토어가 제공한 소개 문구와 확인된 메타데이터를 바탕으로 정리했습니다. 게임의 실제 플레이 방식과 요구 사양은 공식 페이지에서 확인하세요.",
        ]
        if deal.get("publisher"):
            intro.append(f"배급사는 {deal['publisher']}이며, 플랫폼은 {', '.join(deal.get('platforms') or ['PC'])}입니다.")
        how_steps = [
            (f"{store} 접속·로그인", "공식 페이지를 열고 계정으로 로그인합니다."),
            ("가격이 0원인지 확인", "게임 페이지의 가격 표시가 무료(0원)인지 확인합니다."),
            ("‘받기’를 눌러 라이브러리 추가", "0원 결제이므로 카드 정보를 새로 입력하지 않습니다."),
            ("라이브러리에서 확인", "설치를 미뤄도 소장 상태는 유지됩니다."),
        ]
        cautions = [
            "마감 시각은 한국시간(KST) 기준입니다. 스토어 화면과 다르면 공식 페이지를 우선하세요.",
            "무료 소장과 무료 주말은 다릅니다. 이 항목은 기간 내에 받으면 계정에 남는 형태입니다.",
            "게임별 지역 제한이나 계정 정책에 따라 받을 수 없는 경우가 있습니다.",
            "추가 콘텐츠(DLC)는 본편이 필요할 수 있습니다.",
            "스토어가 결제 수단을 요구하면 가격이 0원인지 다시 확인하고, 이상하면 진행하지 마세요.",
        ]
        detail_facts = (
            f"<div><dt>스토어</dt><dd>{esc(store)}</dd></div>"
            f"<div><dt>정가</dt><dd>{esc(price or '미정')}</dd></div>"
            f"<div><dt>시작</dt><dd>{esc(fmt_dt(deal.get('start_kst'), year=True) if deal.get('start_kst') else '—')}</dd></div>"
            f"<div><dt>종료</dt><dd>{esc(fmt_dt(deal.get('end_kst'), year=True))}</dd></div>"
            f"<div><dt>플랫폼</dt><dd>{esc(' · '.join(deal.get('platforms') or ['PC']))}</dd></div>"
            f"<div><dt>유형</dt><dd>{esc({'game': '게임', 'dlc': 'DLC', 'mystery': '미스터리 예고'}.get(deal.get('kind'), '게임'))}</dd></div>"
        )
        if deal.get("publisher"):
            detail_facts += f"<div><dt>배급</dt><dd>{esc(deal['publisher'])}</dd></div>"
        source_rows = (
            f"<div><dt>데이터</dt><dd>{esc(deal.get('source_name', store))}</dd></div>"
            f"<div><dt>확인</dt><dd>{esc(fmt_full(deal.get('verified_at')))}</dd></div>"
            f'<div><dt>공식 페이지</dt><dd><a href="{esc(deal["official_url"])}" target="_blank" rel="noopener nofollow">{esc(deal.get("official_label", "공식 스토어"))} ↗</a></dd></div>'
        )
        related = [d for d in base_games if d["id"] != deal["id"]][:3]
        related_html = "\n".join(
            f'      <div class="related-item"><a href="/games/{esc(d["slug"])}.html">{esc(d["title"])}</a>'
            f'<span>{esc(d.get("store_name", ""))} · {esc(fmt_dt(d.get("end_kst")))} 마감</span></div>'
            for d in related
        ) or '      <div class="related-item"><span>다른 무료 배포가 없습니다.</span><a href="/games/">전체 목록 →</a></div>'

        page_ctx = dict(ctx)
        page_ctx.update(
            {
                "TITLE": f"{deal['title']} 무료 배포 — {fmt_date(deal.get('end_kst'))}까지 | {cfg['site_name']}",
                "DESCRIPTION": clip(
                    f"{deal['title']} 무료 배포. {store}에서 {fmt_dt(deal.get('end_kst'))}까지 0원에 받을 수 있습니다. "
                    f"정가 {price or '미정'}, 받는 방법과 주의사항을 한국시간(KST) 기준으로 정리했습니다."
                ),
                "CANONICAL": base + url,
                "OG_TYPE": "article",
                "NAV_GAMES": ' class="is-active"',
                "H1": deal["title"],
                "BADGES": (
                    f'<span class="badge {"is-steam" if deal.get("source") == "steam" else "is-epic"}">{esc(store)}</span>'
                    f'<span class="badge {"is-upcoming" if deal.get("status") == "upcoming" else "is-free"}">{esc(status_label)}</span>'
                ),
                "LEAD": lead,
                "VERIFIED_AT": fmt_full(deal.get("verified_at")),
                "STORE_NAME": store,
                "INTRO_PARAS": paras(intro),
                "OFFICIAL_DESC": esc(deal.get("official_description") or "공식 스토어가 별도의 소개 문구를 제공하지 않았습니다."),
                "OFFICIAL_LABEL": esc(deal.get("official_label", "공식 스토어")),
                "HOW_INTRO": "아래 순서대로 진행하면 됩니다. 버튼을 누르면 공식 스토어 페이지가 새 창으로 열립니다.",
                "HOW_STEPS": steps_html(how_steps),
                "CAUTIONS": bullets(cautions),
                "DETAIL_FACTS": detail_facts,
                "FAQ_HTML": faq_html(game_faq(deal)),
                "RELATED": related_html,
                "STATUS_LABEL": status_label,
                "PRICE_HTML": '<span class="free">무료</span>' + (f'<span class="was">{esc(price)}</span>' if price else ""),
                "COUNTDOWN_TEXT": esc(countdown),
                "OFFICIAL_URL": esc(deal["official_url"]),
                "CTA_LABEL": (
                    f"{deal.get('official_label', '공식 스토어')} 공개 페이지 열기"
                    if deal.get("status") == "upcoming"
                    else f"{deal.get('official_label', '공식 스토어')}에서 받기"
                ),
                "ASIDE_NOTE": aside_note,
                "SOURCE_ROWS": source_rows,
                "CALENDAR_LINK": calendar_link,
                "JSONLD": jsonld_script(
                    {
                        "@context": "https://schema.org",
                        "@graph": [
                            breadcrumb_jsonld(base, [("홈", "/"), ("무료 게임", "/games/"), (deal["title"], url)]),
                            {
                                "@type": "VideoGame",
                                "name": deal["title"],
                                "url": base + url,
                                "description": clip(deal.get("official_description") or lead, 300),
                                "applicationCategory": "GameApplication",
                                "operatingSystem": ", ".join(deal.get("platforms") or ["PC"]),
                                "inLanguage": "ko",
                                "offers": {
                                    "@type": "Offer",
                                    "price": "0",
                                    "priceCurrency": "KRW",
                                    "availability": "https://schema.org/InStock",
                                    "url": deal["official_url"],
                                    **({"validFrom": deal["start_kst"]} if deal.get("start_kst") else {}),
                                    **({"priceValidUntil": deal["end_kst"]} if deal.get("end_kst") else {}),
                                },
                            },
                            {
                                "@type": "FAQPage",
                                "mainEntity": [
                                    {
                                        "@type": "Question",
                                        "name": q,
                                        "acceptedAnswer": {"@type": "Answer", "text": a},
                                    }
                                    for q, a in game_faq(deal)
                                ],
                            },
                        ],
                    }
                ),
            }
        )
        page_ctx["CONTENT"] = render("game_detail.html", page_ctx)
        write_page(dist, url.lstrip("/"), render("base.html", page_ctx))


# --------------------------------------------------------------------------- #
# benefit detail pages
# --------------------------------------------------------------------------- #
def benefit_faq(item: dict) -> list[tuple[str, str]]:
    if item.get("type") == "service":
        return [
            (
                "이용에 비용이 드나요?",
                "아니요. 공식 기관의 무료 조회·신청 서비스입니다. 수수료를 요구하는 업체는 공식 창구가 아닐 수 있으니 주의하세요.",
            ),
            (
                "어떤 정보를 준비해야 하나요?",
                "본인 인증 수단과 조회할 서비스에 따라 필요한 정보가 다릅니다. 공식 페이지의 안내를 따르고, 주민등록번호 전체나 계좌 비밀번호는 요구하지 않는 경우가 대부분입니다.",
            ),
            (
                "모바일에서도 이용할 수 있나요?",
                "대부분의 공식 서비스는 모바일 앱이나 모바일 웹을 제공합니다. 앱스토어에서 공식 앱인지 확인한 뒤 설치하세요.",
            ),
        ]
    deadline = fmt_date(item.get("deadline"), year=True)
    faq = [
        (
            "언제까지 응모할 수 있나요?",
            f"{deadline}까지 응모할 수 있습니다. 마감 시각은 공고에 따라 다를 수 있으니 공식 페이지를 확인하세요.",
        ),
        (
            "당첨자는 언제 발표되나요?",
            f"{item.get('announce', '공고 확인')}으로 안내되어 있습니다. 발표일 이후 공식 공지와 개별 연락을 함께 확인하세요.",
        ),
        (
            "응모를 대신 해 주나요?",
            "아니요. 이 사이트는 정보만 제공하며, 응모는 공식 페이지에서 본인이 진행해야 합니다. 개인정보를 대신 입력하지 않습니다.",
        ),
        (
            "여러 번 응모해도 되나요?",
            "공고에 중복 응모 제한이 있는 경우가 많습니다. 같은 이벤트에 여러 번 응모하면 모두 무효가 될 수 있으니 공고의 유의사항을 확인하세요.",
        ),
        (
            "경품은 어떻게 받나요?",
            "모바일 쿠폰·포인트·상품권 등 지급 방식이 공고마다 다릅니다. 당첨 안내에 적힌 방법을 따르고, 경품을 이유로 비밀번호나 인증번호를 요구하는 연락은 사칭일 수 있습니다.",
        ),
    ]
    return faq


def build_benefits(dist: Path, cfg: dict, ctx: dict, benefits: list[dict]) -> None:
    base = cfg["base_url"].rstrip("/")
    for item in benefits:
        url = f"/benefits/{item['slug']}.html"
        status, status_label = benefit_status(item)
        is_event = item.get("type") == "event"
        if is_event:
            left = days_left(item.get("deadline"))
            if status == "ended":
                countdown = "종료된 이벤트"
                status_class = "is-ended"
                aside_note = "응모 기간이 지났습니다. 다음 모집 공고는 주최 기관 페이지에서 확인하세요."
            else:
                countdown = f"D-{left} · {fmt_date(item.get('deadline'))} 마감"
                status_class = "is-free" if left and left > 3 else "is-upcoming"
                aside_note = "응모 전 공식 공고에서 기간·자격·경품을 다시 확인하세요. 이 사이트는 응모를 대행하지 않습니다."
            how_title = "응모 방법"
            how_intro = "아래 순서는 공고에 안내된 일반적인 절차입니다. 세부 문항과 입력 항목은 공식 페이지에서 확인하세요."
        else:
            countdown = "상시 이용"
            status_class = "is-free"
            aside_note = "공식 기관의 무료 서비스입니다. 본인 인증은 공식 페이지에서만 진행하세요."
            how_title = "이용 방법"
            how_intro = "아래 순서대로 공식 페이지에서 이용할 수 있습니다. 조회 결과는 참고용이며 실제 지급·신청 가능 여부는 기관 심사를 따릅니다."

        prize_rows = ""
        if item.get("prizes"):
            prize_rows = "".join(
                f"<tr><td>{esc(p.get('name', ''))}</td><td>{esc(p.get('count', ''))}</td></tr>"
                for p in item["prizes"]
            )
        else:
            prize_rows = f"<tr><td>{esc(item.get('prize_summary', '상시 이용'))}</td><td>—</td></tr>"

        related_items = [b for b in benefits if b["id"] != item["id"]][:3]
        related_html = "\n".join(
            f'      <div class="related-item"><a href="/benefits/{esc(b["slug"])}.html">{esc(b["title"])}</a>'
            f'<span>{esc(b.get("organizer", ""))}</span></div>'
            for b in related_items
        )

        aside_facts = (
            f"<div><dt>주최</dt><dd>{esc(item['organizer'])}</dd></div>"
            f"<div><dt>유형</dt><dd>{'경품 이벤트' if is_event else '상시 생활 혜택'}</dd></div>"
            f"<div><dt>마감</dt><dd>{esc(fmt_date(item.get('deadline'), year=True) if item.get('deadline') else '상시')}</dd></div>"
        )
        if is_event:
            aside_facts += f"<div><dt>발표</dt><dd>{esc(item.get('announce', '공고 확인'))}</dd></div>"
        aside_facts += f"<div><dt>확인</dt><dd>{esc(fmt_date(item.get('verified_at'), year=True))}</dd></div>"

        head_extra = ""
        if is_event and item.get("deadline"):
            head_extra = (
                f'<meta property="article:modified_time" content="{esc(item.get("verified_at"))}">'
                '<meta name="twitter:label1" content="응모 마감">'
                f'<meta name="twitter:data1" content="{esc(fmt_date(item.get("deadline"), year=True))}">'
            )

        ended_event = is_event and status == "ended"
        status_banner = ""
        if ended_event:
            status_banner = (
                '<div class="panel">'
                f'<p><strong>이 이벤트는 {esc(fmt_date(item.get("deadline"), year=True))}에 응모가 마감되었습니다.</strong> '
                "당시 공고 내용을 기록으로 남긴 페이지이며, 지금은 응모할 수 없습니다. "
                '다음 모집이나 비슷한 공고는 <a href="/benefits/">혜택 페이지</a>와 주최 기관의 공식 페이지에서 확인하세요.</p>'
                "</div>"
            )

        page_ctx = dict(ctx)
        page_ctx.update(
            {
                "TITLE": f"{item['title']} — {item['organizer']} | {cfg['site_name']}",
                "DESCRIPTION": clip(item["summary"] + " 마감일과 경품, 응모 방법을 확인하세요.", 156),
                "CANONICAL": base + url,
                "OG_TYPE": "article",
                "HEAD_EXTRA": head_extra,
                "ROBOTS": "noindex,follow" if ended_event else ctx["ROBOTS"],
                "STATUS_BANNER": status_banner,
                "NAV_BENEFITS": ' class="is-active"',
                "H1": item["title"],
                "BADGES": (
                    f'<span class="badge {status_class}">{esc(status_label)}</span>'
                    f'<span class="badge">{esc("경품 이벤트" if is_event else "생활 혜택")}</span>'
                    f'<span class="badge">{esc(item["organizer"])}</span>'
                ),
                "LEAD": item["summary"],
                "ORGANIZER": esc(item["organizer"]),
                "VERIFIED_AT": fmt_full(item.get("verified_at")),
                "INTRO_PARAS": paras(item["intro"]),
                "PRIZE_ROWS": prize_rows,
                "HOW_TITLE": how_title,
                "HOW_INTRO": how_intro,
                "HOW_STEPS": steps_plain(item["how"]),
                "CAUTIONS": bullets(item["cautions"]),
                "TIPS_SECTION": (
                    '<section class="panel">\n        <h2>요긴데이 이용 팁</h2>\n        <ul class="bullets">\n'
                    + bullets(item["tips"], indent="          ")
                    + "\n        </ul>\n      </section>\n"
                    if item.get("tips")
                    else ""
                ),
                "FAQ_HTML": faq_html(benefit_faq(item)),
                "RELATED": related_html,
                "STATUS_CLASS": status_class,
                "STATUS_LABEL": "상시 이용" if not is_event else ("마감 임박" if status == "active" and (days_left(item.get("deadline")) or 99) <= 3 else "진행 중" if status == "active" else "종료"),
                "PRIZE_SUMMARY": esc(item.get("prize_summary", "상시 이용")),
                "COUNTDOWN_TEXT": esc(countdown),
                "OFFICIAL_URL": esc(item["url"]),
                "OFFICIAL_LABEL": esc(item.get("official_label", "공식 페이지")),
                "ASIDE_NOTE": aside_note,
                "ASIDE_FACTS": aside_facts,
                "SOURCE_NAME": esc(item.get("source_name", "공식 페이지")),
                "JSONLD": jsonld_script(
                    {
                        "@context": "https://schema.org",
                        "@graph": [
                            breadcrumb_jsonld(base, [("홈", "/"), ("혜택", "/benefits/"), (item["title"], url)]),
                            (
                                {
                                    "@type": "Event",
                                    "name": item["title"],
                                    "url": base + url,
                                    "description": item["summary"],
                                    "startDate": item.get("start") or item.get("verified_at"),
                                    "endDate": item.get("deadline"),
                                    "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode",
                                    "eventStatus": (
                                        "https://schema.org/EventScheduled"
                                        if status == "active"
                                        else "https://schema.org/EventCancelled"
                                        if status == "ended"
                                        else "https://schema.org/EventScheduled"
                                    ),
                                    "location": {"@type": "VirtualLocation", "url": item["url"]},
                                    "organizer": {"@type": "Organization", "name": item["organizer"], "url": item["url"]},
                                }
                                if is_event
                                else {
                                    "@type": "WebPage",
                                    "name": item["title"],
                                    "url": base + url,
                                    "description": item["summary"],
                                    "inLanguage": "ko",
                                }
                            ),
                            {
                                "@type": "FAQPage",
                                "mainEntity": [
                                    {
                                        "@type": "Question",
                                        "name": q,
                                        "acceptedAnswer": {"@type": "Answer", "text": a},
                                    }
                                    for q, a in benefit_faq(item)
                                ],
                            },
                        ],
                    }
                ),
            }
        )
        page_ctx["CONTENT"] = render("benefit_detail.html", page_ctx)
        write_page(dist, url.lstrip("/"), render("base.html", page_ctx))


# --------------------------------------------------------------------------- #
# support pages
# --------------------------------------------------------------------------- #
KEY_POINTS = {
    "youth-housing": [
        "청년월세지원: 월 최대 20만 원 × 최대 24회, 2026년 신청은 5월 29일 마감",
        "버팀목 전세자금대출: 무주택 세대주, 보증금 일부를 저리로 대출",
        "청년 매입·전세임대: LH·SH 공고를 수시 확인",
        "다음 모집 전 소득·재산·서류를 미리 점검",
    ],
    "youth-finance": [
        "청년미래적금: 3년·월 50만 원·정부기여금 6% 또는 12%·비과세",
        "청년도약계좌: 2025년 12월 31일 신규 가입 종료, 기존 가입자만 유지",
        "청년내일저축계좌: 중위 50% 이하 청년, 월 10만 원 저축 시 30만 원 매칭",
        "모집 기간과 가구원 동의를 먼저 확인",
    ],
    "job-support": [
        "Ⅰ유형: 구직촉진수당 월 60만 원 × 최대 6개월",
        "청년 특례: 중위 120% 이하·재산 5억 원 이하",
        "Ⅱ유형: 취업지원 + 참여수당 최대 25만 원",
        "고용24에서 구직 등록 후 신청",
    ],
    "transport-pass": [
        "2026년 K-패스가 모두의 카드로 확대",
        "청년 기본형 30% 환급, 월 15회 이상 이용",
        "수도권 청년 정액형: 일반 5만 5천 원·플러스 9만 원",
        "카드를 앱에 등록해야 환급",
    ],
    "student-scholarship": [
        "Ⅰ유형: 1~3구간 600만 원, 4~6구간 440만 원",
        "기초·차상위는 등록금 전액, 성적 70점 이상",
        "8구간 이하 다자녀 셋째 이상 등록금 전액",
        "재학생은 1차 신청이 원칙",
    ],
}


def build_support(dist: Path, cfg: dict, ctx: dict) -> None:
    base = cfg["base_url"].rstrip("/")
    for guide in content_support.SUPPORT:
        url = f"/support/{guide['slug']}.html"
        toc = "".join(f'<a href="#s{i+1}">{esc(s["title"].split("—")[0].split(" - ")[0].strip())}</a>' for i, s in enumerate(guide["sections"]))
        sections_html = []
        for i, section in enumerate(guide["sections"]):
            body = paras(section.get("paras", []))
            if section.get("table"):
                body += table_html(section["table"]["headers"], section["table"]["rows"])
            if section.get("bullets"):
                body += '<ul class="bullets">\n' + bullets(section["bullets"]) + "\n        </ul>"
            sections_html.append(
                f'      <section class="panel" id="s{i+1}">\n'
                f"        <h2>{esc(section['title'])}</h2>\n"
                f"{body}\n"
                f"      </section>"
            )
        links_html = "\n".join(
            f'          <li><a href="{esc(link_url)}" target="_blank" rel="noopener">{esc(label)} ↗</a><small>{esc(desc)}</small></li>'
            for label, link_url, desc in guide["links"]
        )
        related = [content_support.by_slug(s) for s in guide["related"]]
        related_html = "\n".join(
            f'      <div class="related-item"><a href="/support/{esc(g["slug"])}.html">{esc(g["nav"])}</a>'
            f'<span>2026년 기준</span></div>'
            for g in related
        )
        aside_facts = (
            f"<div><dt>확인 시점</dt><dd>{esc(fmt_date(guide['verified_at'], year=True))}</dd></div>"
            f"<div><dt>최종 수정</dt><dd>{esc(guide['updated'])}</dd></div>"
            "<div><dt>분류</dt><dd>정부지원금·청년혜택</dd></div>"
            f"<div><dt>공식 링크</dt><dd>{len(guide['links'])}개</dd></div>"
        )
        page_ctx = dict(ctx)
        page_ctx.update(
            {
                "TITLE": guide["meta_title"],
                "DESCRIPTION": clip(guide["meta_description"], 158),
                "CANONICAL": base + url,
                "OG_TYPE": "article",
                "NAV_SUPPORT": ' class="is-active"',
                "H1": guide["title"],
                "LEAD": guide["lead"],
                "EMOJI": guide["emoji"],
                "UPDATED": guide["updated"],
                "VERIFIED_AT": fmt_full(guide["verified_at"]),
                "INTRO_PARAS": paras(guide["intro"]),
                "TOC": toc,
                "SECTIONS": "\n".join(sections_html),
                "STEPS": steps_html(guide["steps"]),
                "LINKS": links_html,
                "CAUTIONS": bullets(guide["cautions"]),
                "FAQ_HTML": faq_html(guide["faq"]),
                "RELATED": related_html,
                "KEY_POINTS": bullets(KEY_POINTS.get(guide["slug"], [guide["summary"]])),
                "ASIDE_FACTS": aside_facts,
                "JSONLD": jsonld_script(
                    {
                        "@context": "https://schema.org",
                        "@graph": [
                            breadcrumb_jsonld(base, [("홈", "/"), ("정부지원금", "/support/"), (guide["title"], url)]),
                            {
                                "@type": "Article",
                                "headline": guide["title"],
                                "description": guide["meta_description"],
                                "url": base + url,
                                "inLanguage": "ko",
                                "datePublished": "2026-12-07",
                                "dateModified": guide["updated"],
                                "author": {"@type": "Organization", "name": cfg["site_name"]},
                                "publisher": {"@type": "Organization", "name": cfg["site_name"]},
                                "isPartOf": site_node(cfg),
                            },
                            {
                                "@type": "FAQPage",
                                "mainEntity": [
                                    {
                                        "@type": "Question",
                                        "name": q,
                                        "acceptedAnswer": {"@type": "Answer", "text": a},
                                    }
                                    for q, a in guide["faq"]
                                ],
                            },
                        ],
                    }
                ),
            }
        )
        page_ctx["CONTENT"] = render("support.html", page_ctx)
        write_page(dist, url.lstrip("/"), render("base.html", page_ctx))


# --------------------------------------------------------------------------- #
# static pages
# --------------------------------------------------------------------------- #
def build_static(dist: Path, cfg: dict, ctx: dict, deals: list[dict], history: list[dict], benefits: list[dict]) -> None:
    base = cfg["base_url"].rstrip("/")

    # guide
    def _guide_list(items, base_path: str) -> str:
        rows = "".join(
            f'<li><a href="{base_path}{esc(t["slug"])}.html">{esc(t["title"])}</a> — {esc(t["summary"])}</li>'
            for t in items
        )
        return f'<ul class="bullets">{rows}</ul>'

    page_ctx = dict(ctx)
    page_ctx.update(
        {
            "TITLE": f"사이트 이용 안내 — {cfg['site_name']}",
            "DESCRIPTION": "요긴데이의 계산기·툴·무료 게임·혜택·지원금 정보를 이용하는 방법과 정보 확인 원칙을 안내합니다.",
            "CANONICAL": base + "/guide.html",
            "OG_TYPE": "website",
            "UPDATED": "2027-01-02",
            "GUIDE_CALC_COUNT": len(content_tools.of_category("calculator")),
            "GUIDE_TOOL_COUNT": len(content_tools.of_category("tool")),
            "GUIDE_SUPPORT_COUNT": len(content_support.SUPPORT),
            "GUIDE_CALC_LIST": _guide_list(content_tools.of_category("calculator"), "/calculators/"),
            "GUIDE_TOOL_LIST": _guide_list(content_tools.of_category("tool"), "/tools/"),
            "GUIDE_SUPPORT_LIST": _guide_list(content_support.SUPPORT, "/support/"),
            "JSONLD": jsonld_script(
                {
                    "@context": "https://schema.org",
                    "@graph": [
                        {"@type": "WebPage", "name": "사이트 이용 안내", "url": base + "/guide.html", "inLanguage": "ko", "isPartOf": site_node(cfg)},
                        breadcrumb_jsonld(base, [("홈", "/"), ("사이트 이용 안내", "/guide.html")]),
                    ],
                }
            ),
        }
    )
    page_ctx["CONTENT"] = render("guide.html", page_ctx)
    write_page(dist, "guide.html", render("base.html", page_ctx))

    # about
    page_ctx = dict(ctx)
    page_ctx.update(
        {
            "TITLE": f"사이트 소개·편집 원칙 — {cfg['site_name']}",
            "DESCRIPTION": "요긴데이의 운영자, 콘텐츠 제작·검증 방식, 데이터 출처, 자동화 범위, 광고·제휴 원칙과 정정 절차를 안내합니다.",
            "CANONICAL": base + "/about.html",
            "OG_TYPE": "website",
            "UPDATED": "2027-01-02",
            "JSONLD": jsonld_script(
                {
                    "@context": "https://schema.org",
                    "@graph": [
                        {
                            "@type": "AboutPage",
                            "name": "사이트 소개·편집 원칙",
                            "url": base + "/about.html",
                            "inLanguage": "ko",
                            "isPartOf": site_node(cfg),
                            "author": {"@type": "Person", "name": "김재익"},
                            "publisher": {"@type": "Organization", "name": cfg["site_name"]},
                        },
                        breadcrumb_jsonld(base, [("홈", "/"), ("소개", "/about.html")]),
                    ],
                }
            ),
        }
    )
    page_ctx["CONTENT"] = render("about.html", page_ctx)
    write_page(dist, "about.html", render("base.html", page_ctx))

    # privacy
    page_ctx = dict(ctx)
    page_ctx.update(
        {
            "TITLE": f"개인정보처리방침 — {cfg['site_name']}",
            "DESCRIPTION": "요긴데이의 개인정보처리방침입니다. 수집 정보, 쿠키와 Google AdSense·애널리틱스, 맞춤형 광고 거부 방법, 보유 기간, 이용자의 권리를 안내합니다.",
            "CANONICAL": base + "/privacy.html",
            "OG_TYPE": "website",
            "UPDATED": "2027-01-02",
            "CONTACT_EMAIL": cfg["contact_email"],
            "JSONLD": jsonld_script(
                {
                    "@context": "https://schema.org",
                    "@graph": [
                        {"@type": "WebPage", "name": "개인정보처리방침", "url": base + "/privacy.html", "inLanguage": "ko", "isPartOf": site_node(cfg)},
                        breadcrumb_jsonld(base, [("홈", "/"), ("개인정보처리방침", "/privacy.html")]),
                    ],
                }
            ),
        }
    )
    page_ctx["CONTENT"] = render("privacy.html", page_ctx)
    write_page(dist, "privacy.html", render("base.html", page_ctx))

    # contact
    page_ctx = dict(ctx)
    page_ctx.update(
        {
            "TITLE": f"문의·정보 수정 요청 — {cfg['site_name']}",
            "DESCRIPTION": "게임 기간, 경품 마감, 지원금 조건, 계산기 결과의 오류를 알려 주세요. 이메일 문의·정보 수정 요청과 처리 절차를 안내합니다.",
            "CANONICAL": base + "/contact.html",
            "OG_TYPE": "website",
            "UPDATED": "2027-01-02",
            "CONTACT_EMAIL": cfg["contact_email"],
            "JSONLD": jsonld_script(
                {
                    "@context": "https://schema.org",
                    "@graph": [
                        {
                            "@type": "ContactPage",
                            "name": "문의·정보 수정 요청",
                            "url": base + "/contact.html",
                            "inLanguage": "ko",
                            "isPartOf": site_node(cfg),
                        },
                        breadcrumb_jsonld(base, [("홈", "/"), ("문의", "/contact.html")]),
                    ],
                }
            ),
        }
    )
    page_ctx["CONTENT"] = render("contact.html", page_ctx)
    write_page(dist, "contact.html", render("base.html", page_ctx))

    # archive
    if history:
        rows = "\n".join(
            "        <tr>"
            f'<td><a href="/games/{esc(d.get("slug", ""))}.html">{esc(d.get("title", ""))}</a></td>'
            f"<td>{esc(d.get('store_name', ''))}</td>"
            f'<td class="num">{esc(fmt_dt(d.get("end_kst"), year=True))}</td>'
            f'<td class="num">{esc(won(d.get("price_krw")) or "—")}</td>'
            "</tr>"
            for d in history
        )
        archive_games = (
            '<table class="archive-table"><thead><tr><th>게임</th><th>스토어</th><th>종료 시각 (KST)</th><th>당시 정가</th></tr></thead><tbody>'
            + rows
            + "</tbody></table>"
        )
    else:
        archive_games = (
            '<div class="empty-state"><strong>아직 종료된 무료 배포 기록이 없습니다.</strong>'
            "2026년 12월 7일부터 수집을 시작했습니다. 진행 중인 배포가 끝나면 자동으로 이 페이지에 기록됩니다.</div>"
        )

    ended = [b for b in benefits if b.get("status") == "ended"]
    if ended:
        rows = "\n".join(
            "        <tr>"
            f'<td><a href="/benefits/{esc(b["slug"])}.html">{esc(b["title"])}</a></td>'
            f"<td>{esc(b.get('organizer', ''))}</td>"
            f'<td class="num">{esc(fmt_date(b.get("deadline"), year=True))}</td>'
            f"<td>{esc(b.get('prize_summary', ''))}</td>"
            "</tr>"
            for b in ended
        )
        archive_benefits = (
            '<table class="archive-table"><thead><tr><th>이벤트</th><th>주최</th><th>마감</th><th>경품</th></tr></thead><tbody>'
            + rows
            + "</tbody></table>"
        )
    else:
        archive_benefits = (
            '<div class="empty-state"><strong>아직 종료된 경품 이벤트가 없습니다.</strong>'
            "기간이 끝난 이벤트는 자동으로 이 목록으로 이동합니다.</div>"
        )

    page_ctx = dict(ctx)
    page_ctx.update(
        {
            "TITLE": f"지난 기록 — 종료된 무료 게임·경품 이벤트 | {cfg['site_name']}",
            "DESCRIPTION": "기간이 끝난 무료 게임 배포와 경품 이벤트를 모아 둡니다. 당시 정가와 종료 시각, 다시 무료로 풀릴 때 확인하는 방법을 안내합니다.",
            "CANONICAL": base + "/archive.html",
            "OG_TYPE": "website",
            "UPDATED": fmt_full(ctx.get("GENERATED_AT_ISO")),
            "GAME_COUNT": len(history),
            "BENEFIT_COUNT": len(ended),
            "ARCHIVE_GAMES": archive_games,
            "ARCHIVE_BENEFITS": archive_benefits,
            "JSONLD": jsonld_script(
                {
                    "@context": "https://schema.org",
                    "@graph": [
                        {"@type": "CollectionPage", "name": "지난 기록", "url": base + "/archive.html", "inLanguage": "ko", "isPartOf": site_node(cfg)},
                        breadcrumb_jsonld(base, [("홈", "/"), ("지난 기록", "/archive.html")]),
                    ],
                }
            ),
        }
    )
    page_ctx["CONTENT"] = render("archive.html", page_ctx)
    write_page(dist, "archive.html", render("base.html", page_ctx))


# --------------------------------------------------------------------------- #
# main build
# --------------------------------------------------------------------------- #
def build(dist: Path) -> None:
    cfg = load_json(BASE / "site.config.json", {})
    deals_doc = load_json(DATA / "deals.json", {"deals": [], "sources": [], "generated_at": None})
    history = load_json(DATA / "history.json", [])
    benefits_doc = load_json(DATA / "benefits.json", {"items": [], "generated_at": None})
    deals = deals_doc.get("deals", [])
    benefits = benefits_doc.get("items", [])
    generated_at = deals_doc.get("generated_at") or benefits_doc.get("generated_at")
    base_url = cfg["base_url"].rstrip("/")

    # 슬러그 중복 방지와 안전한 파일명
    seen: set[str] = set()
    for deal in deals:
        slug = deal.get("slug") or f"{deal.get('source', 'game')}-{deal.get('key', '')}"
        slug = re.sub(r"[^a-z0-9\-]+", "-", slug.lower()).strip("-") or "game"
        original = slug
        index = 2
        while slug in seen:
            slug = f"{original}-{index}"
            index += 1
        deal["slug"] = slug
        seen.add(slug)

    for item in benefits:
        item.setdefault("status", "always" if item.get("type") == "service" else "active")

    lastmod = (parse_dt(generated_at) or datetime.now(KST)).date().isoformat()
    year = (parse_dt(generated_at) or datetime.now(KST)).year

    ctx = {
        "SITE_NAME": cfg["site_name"],
        "SITE_NAME_EN": cfg["site_name_en"],
        "LOCALE": cfg.get("locale", "ko_KR"),
        "CONTACT_EMAIL": cfg["contact_email"],
        "GITHUB_REPO": cfg["github_repo"],
        "YEAR": year,
        "GENERATED_AT": fmt_full(generated_at),
        "GENERATED_AT_ISO": generated_at,
        "SCHEDULE": " · ".join(cfg.get("update_schedule_kst", [])),
        "ROBOTS": "index,follow,max-image-preview:large",
        "OG_IMAGE": base_url + "/assets/og.png",
        "HEAD_EXTRA": "",
        "ADSENSE": adsense_script(cfg),
        "BODY_CLASS": "",
        "ASSET_VERSION": datetime.now(KST).strftime("%Y%m%d%H%M%S"),
        "NAV_HOME": "",
        "NAV_CALC": "",
        "NAV_TOOLS": "",
        "NAV_GAMES": "",
        "NAV_BENEFITS": "",
        "NAV_SUPPORT": "",
        "JSONLD": "",
    }

    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir(parents=True)

    build_home(dist, cfg, ctx, deals, benefits, generated_at)
    build_categories(dist, cfg, ctx, deals, benefits)
    build_tools(dist, cfg, ctx)
    build_games(dist, cfg, ctx, deals)
    build_ended_games(dist, cfg, ctx, history)
    build_benefits(dist, cfg, ctx, benefits)
    build_support(dist, cfg, ctx)
    build_static(dist, cfg, ctx, deals, history, benefits)

    # 404
    page_ctx = dict(ctx)
    page_ctx.update(
        {
            "TITLE": f"페이지를 찾을 수 없습니다 — {cfg['site_name']}",
            "DESCRIPTION": "요청한 페이지를 찾을 수 없습니다.",
            "CANONICAL": base_url + "/404.html",
            "OG_TYPE": "website",
            "ROBOTS": "noindex,follow",
            "JSONLD": "",
        }
    )
    page_ctx["CONTENT"] = render("404.html", page_ctx)
    write_page(dist, "404.html", render("base.html", page_ctx))

    # assets
    assets = dist / "assets"
    assets.mkdir()
    for item in STATIC.iterdir():
        if item.is_file():
            shutil.copy2(item, assets / item.name)
        elif item.is_dir():
            shutil.copytree(item, assets / item.name, dirs_exist_ok=True)
    (dist / ".nojekyll").write_text("", encoding="utf-8")

    # sitemap
    urls: list[tuple[str, str, str]] = [(base_url + "/", "1.0", "daily")]
    for key, info in CATEGORY_INFO.items():
        urls.append((base_url + info["url"], "0.9", "daily" if key in ("games", "benefits") else "weekly"))
    for tool in content_tools.TOOLS:
        urls.append(
            (
                f"{base_url}/{'calculators' if tool['category'] == 'calculator' else 'tools'}/{tool['slug']}.html",
                "0.9",
                "monthly",
            )
        )
    for deal in [d for d in deals if d.get("status") in ("active", "upcoming")]:
        urls.append((f"{base_url}/games/{deal['slug']}.html", "0.8", "daily"))
    for item in benefits:
        if item.get("type") == "event" and item.get("status") == "ended":
            continue  # 종료된 이벤트는 noindex 기록 페이지로 두고 사이트맵에서 제외한다
        urls.append((f"{base_url}/benefits/{item['slug']}.html", "0.7", "daily" if item.get("type") == "event" else "monthly"))
    for guide in content_support.SUPPORT:
        urls.append((f"{base_url}/support/{guide['slug']}.html", "0.8", "monthly"))
    urls += [
        (base_url + "/guide.html", "0.6", "monthly"),
        (base_url + "/archive.html", "0.5", "daily"),
        (base_url + "/about.html", "0.4", "yearly"),
        (base_url + "/privacy.html", "0.3", "yearly"),
        (base_url + "/contact.html", "0.3", "yearly"),
    ]
    sitemap = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, priority, changefreq in urls:
        sitemap.append(
            f"  <url>\n    <loc>{html.escape(loc)}</loc>\n    <lastmod>{lastmod}</lastmod>\n"
            f"    <changefreq>{changefreq}</changefreq>\n    <priority>{priority}</priority>\n  </url>"
        )
    sitemap.append("</urlset>\n")
    (dist / "sitemap.xml").write_text("\n".join(sitemap), encoding="utf-8")

    robots = "User-agent: *\nAllow: /\n\nSitemap: " + base_url + "/sitemap.xml\n"
    (dist / "robots.txt").write_text(robots, encoding="utf-8")

    ads_txt_body = ads_txt(cfg)
    if ads_txt_body:
        (dist / "ads.txt").write_text(ads_txt_body, encoding="utf-8")

    pages = len(urls)
    print(
        f"[build] pages {pages} | games {len([d for d in deals if d.get('status') in ('active', 'upcoming')])} "
        f"| benefits {len(benefits)} | history {len(history)} | dist -> {dist}"
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist", default=str(BASE / "dist"))
    parser.add_argument(
        "--deploy-root",
        action="store_true",
        help="빌드 결과를 저장소 루트(GitHub Pages main /)로도 복사합니다.",
    )
    args = parser.parse_args()
    dist = Path(args.dist)
    build(dist)
    if args.deploy_root:
        for item in dist.iterdir():
            target = BASE / item.name
            if item.is_dir():
                shutil.copytree(item, target, dirs_exist_ok=True)
            else:
                shutil.copy2(item, target)
        print(f"[deploy] 빌드 결과를 저장소 루트로 복사했습니다: {BASE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
