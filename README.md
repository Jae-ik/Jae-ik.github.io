# 요긴데이 (YoginDay)

매일 쓰는 생활 계산기·실용 툴, 무료 게임, 공공 경품·생활 혜택, 청년 지원금 가이드를 한 사이트에 모은 정적 사이트입니다. 빌드 결과는 `https://jae-ik.github.io/` 루트에 배포됩니다.

## 구성

- `data/deals.json` — 에픽게임즈·스팀 무료 배포(자동 수집)
- `data/history.json` — 종료된 무료 배포 기록
- `data/benefits.json` — 검증된 경품 이벤트와 상시 생활 혜택(사람이 확인 후 추가)
- `scripts/fetch_deals.py` — 공식 스토어 데이터 수집
- `scripts/fetch_benefits.py` — 혜택 마감 상태·공식 링크 점검
- `scripts/build.py` — `dist/` 정적 사이트 생성 (`--deploy-root`면 저장소 루트로도 복사)
- `scripts/check_site.py` — 링크·메타태그·JSON-LD·본문 길이 검증
- `scripts/fetch_all.py` — 수집 → 빌드 → 검증 순서 실행
- `.github/workflows/update.yml` — 매일 09·15·21시(KST) 자동 갱신 (워크플로우 권한 때문에 저장소에는 아직 추가되지 않음)

## 로컬 실행

```bash
cd hubsite
python3 scripts/fetch_all.py
python3 -m http.server 8765 --directory dist
```

브라우저에서 `http://localhost:8765/`를 엽니다. 저장소 루트 배포본까지 갱신하려면 `python3 scripts/fetch_all.py --deploy-root`를 사용합니다.

## GitHub Pages 배포

1. `Jae-ik/Jae-ik.github.io` 저장소의 기본 브랜치에 이 폴더의 내용을 올립니다.
2. 저장소 **Settings → Pages → Build and deployment**에서 Source를 **Deploy from a branch**, Branch를 `main`, 폴더를 `/(root)`로 지정합니다.
3. `https://jae-ik.github.io/`가 열리면 Search Console·네이버 서치어드바이저에 사이트와 `sitemap.xml`을 제출합니다.

`.nojekyll`이 저장소 루트에 있어 Jekyll 처리를 건너뜁니다. GitHub Actions는 `data/`와 사이트 파일만 커밋합니다.

현재 GitHub 앱 연결에는 `workflows` 권한이 없어 `.github/workflows/update.yml`을 앱으로 푸시할 수 없습니다. 저장소 화면에서 직접 추가하거나, GitHub 앱 설치에 Actions/Workflows 권한을 추가한 뒤 다시 푸시하세요.

## 혜택 이벤트 추가

`data/benefits.json`의 `items`에 다음 필드를 채워 넣습니다.

- `id`, `slug`, `type`(`event` 또는 `service`), `title`, `organizer`
- `prize_summary`, `prizes`(선택), `deadline`(이벤트 필수, KST ISO), `announce`
- `url`, `official_label`, `summary`, `intro`, `how`, `cautions`, `tags`
- `verified_at`, `source_name`

추가 전 주최 기관의 공식 공고에서 기간·자격·경품을 직접 확인하고, 확인 시점을 `verified_at`에 남깁니다. 마감이 지나면 `fetch_benefits.py`가 자동으로 `ended`로 바꿉니다.

## 광고(AdSense)

`site.config.json`의 `ads.enabled`가 `true`이고 `ads.adsense_client`가 `ca-pub-…` 형식이면 `scripts/build.py`가 모든 페이지의 `<head>`(`templates/base.html`의 `{{ADSENSE}}` 자리)에 AdSense 확인 스크립트를 넣고, 배포 루트에 `ads.txt`를 함께 생성합니다(`dist/ads.txt`, `--deploy-root` 시 저장소 루트). 광고를 넣어도 계산 결과·정보의 내용과 순위는 바뀌지 않습니다.
