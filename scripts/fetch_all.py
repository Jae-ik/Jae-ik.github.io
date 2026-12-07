#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""데일리 레이더 - 일일 자동 갱신 순서.

1) 무료 게임 공식 데이터 수집 (fetch_deals.py)
2) 혜택 데이터 점검 (fetch_benefits.py)
3) 정적 사이트 빌드 (build.py)
4) 결과 검증 (check_site.py)

사용법:
    python3 scripts/fetch_all.py [--skip-check]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SCRIPTS = BASE / "scripts"


def run(name: str, args: list[str]) -> None:
    print(f"\n=== {name} ===")
    started = time.time()
    result = subprocess.run([sys.executable, str(SCRIPTS / name)] + args, cwd=BASE)
    elapsed = time.time() - started
    if result.returncode != 0:
        raise SystemExit(f"[error] {name} 실패 (exit {result.returncode}, {elapsed:.1f}s)")
    print(f"--- {name} 완료 ({elapsed:.1f}s)")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-check", action="store_true")
    parser.add_argument("--skip-build", action="store_true")
    parser.add_argument("--deploy-root", action="store_true")
    args = parser.parse_args()

    run("fetch_deals.py", [])
    run("fetch_benefits.py", [])
    if not args.skip_build:
        run("build.py", ["--deploy-root"] if args.deploy_root else [])
    if not args.skip_check:
        run("check_site.py", [])
    print("\n[done] 데이터 수집·빌드·검증이 끝났습니다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
