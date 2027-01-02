#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""요긴데이 - 빌드 결과 자동 검증.

검사 항목:
- 모든 페이지의 title/description/canonical/OG 태그 존재와 고유성
- JSON-LD 파싱과 @context/@graph 구조
- 내부 링크(루트 기준)와 정적 자산 경로 존재
- 본문 텍스트 길이(얇은 페이지 방지)
- H1 개수, FAQPage 구조화 데이터
- sitemap.xml과 robots.txt의 페이지 누락·불일치

사용법:
    python3 scripts/check_site.py [--dist dist]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

BASE = Path(__file__).resolve().parent.parent


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.in_script = False
        self.in_style = False
        self.title = ""
        self.metas: dict[str, str] = {}
        self.links: list[str] = []
        self.images: list[str] = []
        self.headings: list[tuple[str, str]] = []
        self._heading_tag = ""
        self._heading_text = ""
        self.text_parts: list[str] = []
        self.jsonld: list[str] = []
        self._script_type = ""
        self._script_buffer: list[str] = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self.in_title = True
        elif tag == "meta":
            name = attrs.get("name") or attrs.get("property")
            if name:
                self.metas[name] = attrs.get("content", "")
        elif tag == "link":
            href = attrs.get("href")
            rel = attrs.get("rel", "")
            if href and "stylesheet" in rel:
                self.links.append(href)
        elif tag in ("h1", "h2", "h3"):
            self._heading_tag = tag
            self._heading_text = ""
        elif tag == "script":
            self.in_script = True
            self._script_type = attrs.get("type", "")
            self._script_buffer = []
        elif tag == "style":
            self.in_style = True
        elif tag == "a":
            href = attrs.get("href")
            if href:
                self.links.append(href)
        elif tag == "img":
            src = attrs.get("src")
            if src:
                self.images.append(src)

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag in ("h1", "h2", "h3") and self._heading_tag == tag:
            self.headings.append((tag, self._heading_text.strip()))
            self._heading_tag = ""
        elif tag == "script":
            if self._script_type == "application/ld+json":
                self.jsonld.append("".join(self._script_buffer))
            self.in_script = False
        elif tag == "style":
            self.in_style = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        elif self.in_script:
            if self._script_type == "application/ld+json":
                self._script_buffer.append(data)
        elif self.in_style:
            return
        else:
            self.text_parts.append(data)
            if self._heading_tag:
                self._heading_text += data


def canonical_for(base_url: str, rel_path: str) -> str:
    rel = rel_path.replace("\\", "/")
    if rel == "index.html":
        return base_url + "/"
    if rel.endswith("/index.html"):
        return base_url + "/" + rel[: -len("index.html")]
    return base_url + "/" + rel


def resolve_internal(dist: Path, href: str) -> Path | None:
    parsed = urlparse(href)
    if parsed.scheme or parsed.netloc:
        return None
    path = parsed.path
    if not path.startswith("/"):
        return None
    path = path.split("#")[0].split("?")[0]
    if path == "":
        path = "/"
    target = dist / path.lstrip("/")
    if path.endswith("/") or target.is_dir():
        target = target / "index.html"
    return target


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dist", default=str(BASE / "dist"))
    args = parser.parse_args()
    dist = Path(args.dist)
    cfg_path = BASE / "site.config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    base_url = cfg["base_url"].rstrip("/")

    if not dist.exists():
        print(f"[error] dist가 없습니다: {dist}", file=sys.stderr)
        return 1

    html_files = sorted(p for p in dist.rglob("*.html"))
    errors: list[str] = []
    warnings: list[str] = []
    titles: dict[str, str] = {}
    descriptions: dict[str, str] = {}
    canonicals: dict[str, str] = {}
    sitemap_pages: set[str] = set()
    noindex_pages: set[str] = set()

    for page in html_files:
        rel = page.relative_to(dist).as_posix()
        raw = page.read_text(encoding="utf-8")
        parsed = PageParser()
        parsed.feed(raw)
        title = re.sub(r"\s+", " ", parsed.title).strip()
        desc = parsed.metas.get("description", "").strip()
        canonical = parsed.metas.get("og:url", "").strip()
        robots = parsed.metas.get("robots", "")
        h1s = [text for tag, text in parsed.headings if tag == "h1"]
        body_text = re.sub(r"\s+", " ", "".join(parsed.text_parts)).strip()
        link_canonical = ""
        m = re.search(r'<link rel="canonical" href="([^"]+)"', raw)
        if m:
            link_canonical = m.group(1)

        if not title:
            errors.append(f"{rel}: <title> 누락")
        elif len(title) > 80:
            warnings.append(f"{rel}: title {len(title)}자 (80자 초과)")
        if title in titles:
            errors.append(f"{rel}: title 중복 — {titles[title]}")
        else:
            titles[title] = rel

        if not desc:
            errors.append(f"{rel}: meta description 누락")
        elif len(desc) < 50:
            warnings.append(f"{rel}: description {len(desc)}자 (50자 미만)")
        elif len(desc) > 170:
            warnings.append(f"{rel}: description {len(desc)}자 (170자 초과)")
        if desc in descriptions:
            errors.append(f"{rel}: description 중복 — {descriptions[desc]}")
        else:
            descriptions[desc] = rel

        expected = canonical_for(base_url, rel)
        if not link_canonical:
            errors.append(f"{rel}: canonical 누락")
        elif link_canonical != expected:
            errors.append(f"{rel}: canonical 불일치 ({link_canonical} != {expected})")
        if link_canonical in canonicals:
            errors.append(f"{rel}: canonical 중복 — {canonicals[link_canonical]}")
        else:
            canonicals[link_canonical] = rel
        if canonical and canonical != link_canonical:
            errors.append(f"{rel}: og:url과 canonical 불일치")

        for key in ("og:type", "og:title", "og:description", "og:url", "og:site_name", "og:image"):
            if not parsed.metas.get(key):
                errors.append(f"{rel}: {key} 누락")
        og_image = parsed.metas.get("og:image", "")
        if og_image.startswith(base_url + "/"):
            image_path = dist / og_image[len(base_url) + 1 :]
            if not image_path.exists():
                errors.append(f"{rel}: og:image 파일 없음 {og_image}")

        if rel != "404.html":
            if len(h1s) != 1:
                errors.append(f"{rel}: H1 {len(h1s)}개 (1개여야 함)")
            if len(body_text) < 600:
                errors.append(f"{rel}: 본문 {len(body_text)}자 (600자 미만)")

        if rel != "404.html":
            if not parsed.jsonld:
                errors.append(f"{rel}: JSON-LD 누락")
            for i, block in enumerate(parsed.jsonld):
                try:
                    data = json.loads(block)
                except json.JSONDecodeError as exc:
                    errors.append(f"{rel}: JSON-LD[{i}] 파싱 실패 — {exc}")
                    continue
                if data.get("@context") != "https://schema.org":
                    errors.append(f"{rel}: JSON-LD[{i}] @context 불일치")
                graph = data.get("@graph")
                if not isinstance(graph, list) or not graph:
                    errors.append(f"{rel}: JSON-LD[{i}] @graph 누락")

        # 내부 링크와 자산
        for href in parsed.links:
            if href.startswith(("mailto:", "tel:", "javascript:", "#")):
                continue
            if href.startswith("//"):
                continue
            target = resolve_internal(dist, href)
            if target is None:
                continue
            if not target.exists():
                errors.append(f"{rel}: 깨진 내부 링크 {href}")

        # 로컬 이미지(커버 사본 등)가 실제로 있는지
        for src in parsed.images:
            if src.startswith(("//", "data:")):
                continue
            target = resolve_internal(dist, src)
            if target is not None and not target.exists():
                errors.append(f"{rel}: 이미지 파일 없음 {src}")

        # sitemap 포함 여부 (noindex 페이지는 사이트맵에서 제외한다)
        is_noindex = "noindex" in robots.lower()
        if is_noindex:
            noindex_pages.add(
                base_url + "/" + rel
                if rel != "index.html" and not rel.endswith("/index.html")
                else (base_url + "/" if rel == "index.html" else base_url + "/" + rel[: -len("index.html")])
            )
        elif rel != "404.html" and rel != "index.html" and not rel.endswith("/index.html"):
            sitemap_pages.add(base_url + "/" + rel)
        elif rel == "index.html":
            sitemap_pages.add(base_url + "/")
        elif rel.endswith("/index.html"):
            sitemap_pages.add(base_url + "/" + rel[: -len("index.html")])

    # sitemap 검사
    sitemap_path = dist / "sitemap.xml"
    if not sitemap_path.exists():
        errors.append("sitemap.xml 누락")
    else:
        sitemap_text = sitemap_path.read_text(encoding="utf-8")
        sitemap_locs = set(re.findall(r"<loc>(.*?)</loc>", sitemap_text))
        missing = sitemap_pages - sitemap_locs
        extra = sitemap_locs - sitemap_pages
        for loc in sorted(missing):
            errors.append(f"sitemap: 페이지 누락 {loc}")
        for loc in sorted(extra):
            warnings.append(f"sitemap: 존재하지 않는 URL {loc}")
        for loc in sorted(sitemap_locs & noindex_pages):
            errors.append(f"sitemap: noindex 페이지가 포함됨 {loc}")

    robots_path = dist / "robots.txt"
    if not robots_path.exists():
        errors.append("robots.txt 누락")
    else:
        robots = robots_path.read_text(encoding="utf-8")
        if "Sitemap:" not in robots:
            errors.append("robots.txt: Sitemap 라인 누락")
        if base_url + "/sitemap.xml" not in robots:
            errors.append("robots.txt: sitemap 주소 불일치")

    # 필수 페이지 존재
    required = [
        "index.html",
        "calculators/index.html",
        "tools/index.html",
        "games/index.html",
        "benefits/index.html",
        "support/index.html",
        "calculators/salary.html",
        "tools/char-count.html",
        "support/youth-finance.html",
        "privacy.html",
        "contact.html",
        "404.html",
    ]
    for rel in required:
        if not (dist / rel).exists():
            errors.append(f"필수 페이지 누락: {rel}")

    print(f"[check] pages {len(html_files)} | sitemap {len(sitemap_pages)} | errors {len(errors)} | warnings {len(warnings)}")
    for warning in warnings[:30]:
        print(f"  [warn] {warning}")
    if len(warnings) > 30:
        print(f"  [warn] ... 외 {len(warnings) - 30}건")
    for error in errors[:60]:
        print(f"  [error] {error}")
    if len(errors) > 60:
        print(f"  [error] ... 외 {len(errors) - 60}건")
    if errors:
        return 1
    print("[check] 모든 검사를 통과했습니다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
