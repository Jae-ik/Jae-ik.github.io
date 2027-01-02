# -*- coding: utf-8 -*-
"""계산기·실용 툴 15종의 본문과 입력 UI 정의.

각 항목은 build.py가 그대로 페이지에 렌더링한다. UI 문자열은 우리가 작성한
신뢰할 수 있는 마크업이며, 사용자 입력은 tools.js에서 숫자로만 처리한다.
"""

# ---------------------------------------------------------------- 공휴일 데이터
# 2026년: 관공서의 공휴일에 관한 규정(대통령령 제36290호, 2026.4.30. 개정)과
# 2026년 월력요항. 2026년부터 노동절(5월 1일)과 제헌절(7월 17일)이 공휴일이 되었다.
HOLIDAYS_2026 = [
    ("01-01", "목", "신정", ""),
    ("02-16", "월", "설날 연휴", "설날 전날"),
    ("02-17", "화", "설날", "음력 1월 1일"),
    ("02-18", "수", "설날 연휴", "설날 다음 날"),
    ("03-01", "일", "삼일절", "일요일과 겹침"),
    ("03-02", "월", "대체공휴일", "삼일절 대체"),
    ("05-01", "금", "노동절", "2026년부터 공휴일"),
    ("05-05", "화", "어린이날", ""),
    ("05-24", "일", "부처님오신날", "일요일과 겹침"),
    ("05-25", "월", "대체공휴일", "부처님오신날 대체"),
    ("06-03", "수", "지방선거일", "제9회 전국동시지방선거"),
    ("06-06", "토", "현충일", "대체공휴일 없음"),
    ("07-17", "금", "제헌절", "2026년부터 다시 공휴일"),
    ("08-15", "토", "광복절", "토요일과 겹침"),
    ("08-17", "월", "대체공휴일", "광복절 대체"),
    ("09-24", "목", "추석 연휴", "추석 전날"),
    ("09-25", "금", "추석", "음력 8월 15일"),
    ("09-26", "토", "추석 연휴", "추석 다음 날 · 대체 없음"),
    ("10-03", "토", "개천절", "토요일과 겹침"),
    ("10-05", "월", "대체공휴일", "개천절 대체"),
    ("10-09", "금", "한글날", ""),
    ("12-25", "금", "성탄절", "기독탄신일"),
]

HOLIDAYS_2027 = [
    ("01-01", "금", "신정", ""),
    ("02-06", "토", "설날 연휴", "설날 전날"),
    ("02-07", "일", "설날", "음력 1월 1일 · 일요일과 겹침"),
    ("02-08", "월", "설날 연휴", "설날 다음 날"),
    ("02-09", "화", "대체공휴일", "설날 대체"),
    ("03-01", "월", "삼일절", ""),
    ("05-01", "토", "노동절", "토요일과 겹침"),
    ("05-03", "월", "대체공휴일", "노동절 대체"),
    ("05-05", "수", "어린이날", ""),
    ("05-13", "목", "부처님오신날", "음력 4월 8일"),
    ("06-06", "일", "현충일", "대체공휴일 없음"),
    ("07-17", "토", "제헌절", "토요일과 겹침"),
    ("07-19", "월", "대체공휴일", "제헌절 대체"),
    ("08-15", "일", "광복절", "일요일과 겹침"),
    ("08-16", "월", "대체공휴일", "광복절 대체"),
    ("09-14", "화", "추석 연휴", "추석 전날"),
    ("09-15", "수", "추석", "음력 8월 15일"),
    ("09-16", "목", "추석 연휴", "추석 다음 날"),
    ("10-03", "일", "개천절", "일요일과 겹침"),
    ("10-04", "월", "대체공휴일", "개천절 대체"),
    ("10-09", "토", "한글날", "토요일과 겹침"),
    ("10-11", "월", "대체공휴일", "한글날 대체"),
    ("12-25", "토", "성탄절", "토요일과 겹침"),
    ("12-27", "월", "대체공휴일", "성탄절 대체"),
]

# 연차를 붙여 길게 쉬기 좋은 구간 (주 5일 근무·토·일 휴무 기준)
GOLDEN_2026 = [
    ("2월 설날", "2월 14일(토) ~ 2월 18일(수)", "5일", "연차 0일"),
    ("2월 설날 연장", "2월 14일(토) ~ 2월 22일(일)", "9일", "연차 2일 (2/19·2/20)"),
    ("3월 삼일절", "2월 28일(토) ~ 3월 2일(월)", "3일", "연차 0일"),
    ("5월 노동절·어린이날", "5월 1일(금) ~ 5월 5일(화)", "5일", "연차 1일 (5/4)"),
    ("5월 부처님오신날", "5월 23일(토) ~ 5월 25일(월)", "3일", "연차 0일"),
    ("6월 지방선거일", "6월 3일(수) ~ 6월 7일(일)", "5일", "연차 2일 (6/4·6/5)"),
    ("8월 광복절", "8월 15일(토) ~ 8월 17일(월)", "3일", "연차 0일"),
    ("9월 추석", "9월 24일(목) ~ 9월 27일(일)", "4일", "연차 0일"),
    ("10월 개천절·한글날", "10월 3일(토) ~ 10월 11일(일)", "9일", "연차 3일 (10/6~10/8)"),
    ("12월 성탄절", "12월 25일(금) ~ 12월 27일(일)", "3일", "연차 0일"),
]

GOLDEN_2027 = [
    ("1월 신정", "1월 1일(금) ~ 1월 3일(일)", "3일", "연차 0일"),
    ("2월 설날", "2월 6일(토) ~ 2월 9일(화)", "4일", "연차 0일"),
    ("2월 설날 연장", "2월 6일(토) ~ 2월 14일(일)", "9일", "연차 3일 (2/10~2/12)"),
    ("3월 삼일절", "2월 27일(토) ~ 3월 1일(월)", "3일", "연차 0일"),
    ("5월 노동절·어린이날", "5월 1일(토) ~ 5월 5일(수)", "5일", "연차 1일 (5/4)"),
    ("7월 제헌절", "7월 17일(토) ~ 7월 19일(월)", "3일", "연차 0일"),
    ("8월 광복절", "8월 14일(토) ~ 8월 16일(월)", "3일", "연차 0일"),
    ("9월 추석", "9월 11일(토) ~ 9월 19일(일)", "9일", "연차 2일 (9/13·9/17)"),
    ("10월 개천절", "10월 2일(토) ~ 10월 4일(월)", "3일", "연차 0일"),
    ("10월 한글날", "10월 9일(토) ~ 10월 11일(월)", "3일", "연차 0일"),
    ("12월 성탄절", "12월 25일(토) ~ 12월 27일(월)", "3일", "연차 0일"),
]


def _holiday_table(year: str, rows: list[tuple[str, str, str, str]]) -> str:
    body = "\n".join(
        f'            <tr><td>{year}-{date}</td><td>({weekday})</td><td>{name}</td><td>{note or "-"}</td></tr>'
        for date, weekday, name, note in rows
    )
    return (
        '<div class="table-scroll"><table class="data-table">\n'
        "          <thead><tr><th scope=\"col\">날짜</th><th scope=\"col\">요일</th>"
        "<th scope=\"col\">공휴일</th><th scope=\"col\">비고</th></tr></thead>\n"
        f"          <tbody>\n{body}\n          </tbody>\n        </table></div>"
    )


def _golden_table(rows: list[tuple[str, str, str, str]]) -> str:
    body = "\n".join(
        f"            <tr><td>{name}</td><td>{period}</td><td>{days}</td><td>{leave}</td></tr>"
        for name, period, days, leave in rows
    )
    return (
        '<div class="table-scroll"><table class="data-table">\n'
        "          <thead><tr><th scope=\"col\">연휴</th><th scope=\"col\">기간</th>"
        "<th scope=\"col\">쉬는 날</th><th scope=\"col\">필요한 연차</th></tr></thead>\n"
        f"          <tbody>\n{body}\n          </tbody>\n        </table></div>"
    )


def holiday_section() -> str:
    return f"""<section class="panel" id="calendar">
        <h2>2026년·2027년 공휴일 달력</h2>
        <p>「관공서의 공휴일에 관한 규정」과 우주항공청 월력요항을 기준으로 정리했습니다. 2026년부터는 노동절(5월 1일)과 제헌절(7월 17일)이 공휴일로 새로 포함되었고, 2026년 6월 3일에는 제9회 전국동시지방선거일이 있습니다. 선거일과 임시공휴일은 정부가 따로 정하므로 일정이 임박하면 원문을 함께 확인하세요.</p>
        <h3>2026년 공휴일·대체공휴일</h3>
        {_holiday_table("2026", HOLIDAYS_2026)}
        <h3>2027년 공휴일·대체공휴일</h3>
        {_holiday_table("2027", HOLIDAYS_2027)}
        <h3>연차를 붙이면 길어지는 황금연휴 (2026년)</h3>
        <p>주 5일 근무로 토·일요일에 쉰다고 가정한 구간입니다. 회사가 회계연도 기준으로 연차를 관리하면 사용 가능한 날짜가 달라질 수 있습니다.</p>
        {_golden_table(GOLDEN_2026)}
        <h3>연차를 붙이면 길어지는 황금연휴 (2027년)</h3>
        {_golden_table(GOLDEN_2027)}
        <p class="result-note-line">설날·추석 연휴는 일요일과 겹칠 때만 대체공휴일이 생기고, 토요일과 겹치는 것은 대체 대상이 아닙니다. 국경일·노동절·어린이날·부처님오신날·성탄절은 토요일이나 일요일과 겹치면 다음 첫 평일이 대체공휴일이 됩니다. 신정과 현충일은 대체공휴일이 없습니다.</p>
      </section>"""


TOOLS = [
    # ------------------------------------------------------------------ 1. 연봉
    {
        "slug": "salary",
        "category": "calculator",
        "emoji": "💸",
        "title": "연봉 실수령액 계산기",
        "nav": "연봉 실수령액",
        "summary": "2026년 4대보험 요율과 근로소득세를 반영해 월 실수령액을 계산합니다.",
        "meta_title": "연봉 실수령액 계산기 2026 — 4대보험·소득세 반영 월급 계산",
        "meta_description": "2026년 4대보험 요율(국민연금 9.5%, 건강보험 7.19%, 고용보험 1.8%)과 근로소득세를 반영해 연봉별 월 실수령액을 계산합니다. 부양가족과 비과세액도 입력할 수 있습니다.",
        "lead": "연봉을 입력하면 2026년 기준 4대보험과 근로소득세를 빼고 매달 통장에 들어오는 금액을 계산합니다.",
        "keywords": ["연봉 실수령액", "실수령액 계산기", "2026 4대보험", "월급 계산", "세후 월급"],
        "app_category": "FinanceApplication",
        "updated": "2026-12-07",
        "intro": [
            "연봉 계약서에 적힌 금액과 실제로 통장에 들어오는 금액은 다릅니다. 근로소득세와 지방소득세, 국민연금·건강보험·장기요양·고용보험료가 매달 빠지기 때문입니다. 이 계산기는 연봉과 부양가족 수, 비과세액을 입력하면 2026년 요율 기준으로 월 예상 실수령액을 보여줍니다.",
            "2026년 직장가입자 본인 부담률은 국민연금 4.75%, 건강보험 3.595%, 장기요양보험은 건강보험료의 13.14%(보수 대비 0.9448%), 고용보험 0.9%입니다. 국민연금은 기준소득월액 상한(2026년 7월~2027년 6월 659만 원)이 적용됩니다.",
            "소득세는 근로소득공제, 기본공제, 연금보험료 공제, 특별소득공제, 근로소득세액공제를 단순화한 간이 방식으로 계산합니다. 회사의 급여 규정, 상여금, 각종 수당, 연말정산 결과에 따라 실제 금액과 차이가 날 수 있으니 참고용으로 활용하세요."
        ],
        "how": [
            ("연봉 입력", "세전 연봉을 만원 단위로 입력합니다. 계약 연봉에 상여금이 포함되어 있다면 포함한 총액을 넣으세요."),
            ("부양가족 수 선택", "본인을 포함한 부양가족 수를 고릅니다. 배우자·자녀 등 기본공제 대상이 늘어나면 소득세가 줄어듭니다."),
            ("비과세액 입력", "식대처럼 매달 비과세로 지급되는 금액을 만원 단위로 넣습니다. 2026년 식대 비과세 한도는 월 20만 원입니다."),
            ("계산 결과 확인", "월 실수령액과 함께 4대보험·소득세 내역, 연간 합계를 표로 보여줍니다.")
        ],
        "formula_intro": "계산은 다음 순서로 진행됩니다. 실제 급여명세서와 항목 이름은 회사마다 조금씩 다를 수 있습니다.",
        "formula": [
            "① 월 급여 = 연봉 ÷ 12. 여기서 매달 비과세액을 뺀 금액이 과세 대상 급여가 됩니다.",
            "② 국민연금 = min(월 급여, 659만 원) × 4.75%. 건강보험 = 월 급여 × 3.595%. 장기요양 = 건강보험료 × 13.14%. 고용보험 = 월 급여 × 0.9%.",
            "③ 연간 과세 급여에서 근로소득공제를 뺀 뒤, 기본공제(1인당 150만 원)와 국민연금·건강보험·고용보험 납부액을 소득공제로 반영합니다.",
            "④ 과세표준에 6~45%의 기본세율을 적용해 산출세액을 구하고, 근로소득세액공제와 표준세액공제 7만 원을 뺍니다.",
            "⑤ 결정세액에 지방소득세 10%를 더해 12로 나누면 월 소득세가 됩니다."
        ],
        "cautions": [
            "이 계산기는 2026년 4대보험 요율과 단순화한 소득세 공식을 사용한 참고용 도구입니다. 실제 원천징수액과 다를 수 있습니다.",
            "상여금·성과급·야근수당·차량수당 등 과세 항목이 많으면 실제 세금이 계산 결과보다 높아질 수 있습니다.",
            "부양가족 공제는 소득·나이 요건을 충족해야 합니다. 부모님을 부양가족으로 올리려면 소득 요건을 확인하세요.",
            "연말정산에서 의료비·교육비·월세·기부금 공제를 받으면 최종 세금은 줄어듭니다. 이 계산기에는 반영되어 있지 않습니다.",
            "회사가 식대를 비과세로 처리하지 않으면 비과세액을 0으로 두고 계산하세요."
        ],
        "faq": [
            ("2026년 4대보험 요율은 얼마인가요?", "직장가입자 본인 부담 기준으로 국민연금 4.75%, 건강보험 3.595%, 장기요양보험은 건강보험료의 13.14%, 고용보험 0.9%입니다. 국민연금은 2026년부터 총 9.5%로 인상되어 근로자와 사업주가 절반씩 부담합니다."),
            ("연봉 4,000만 원이면 월 실수령액은 얼마 정도인가요?", "부양가족 1명(본인), 월 비과세 20만 원을 가정하면 월 실수령액은 약 290만 원 안팎으로 계산됩니다. 실제 금액은 상여금 구성과 공제 항목에 따라 달라집니다."),
            ("식대 비과세 20만 원은 어떻게 반영하나요?", "비과세액 입력란에 20을 넣으면 됩니다. 비과세액은 과세 대상 급여에서 빠져 소득세와 4대보험료 산정 기준을 낮춥니다. 다만 회사가 실제로 비과세 처리를 해야 적용됩니다."),
            ("부양가족이 늘면 실수령액이 얼마나 늘어나나요?", "기본공제 1인당 150만 원이 과세표준에서 빠지므로, 소득 구간에 따라 연간 10만~50만 원 정도 세금이 줄어듭니다. 소득이 높을수록 절감 효과가 커집니다."),
            ("계산 결과와 급여명세서가 다른 이유는 무엇인가요?", "상여금 지급 시점, 각종 수당의 과세 여부, 회사별 4대보험 신고 기준, 연말정산 중간 정산, 지방소득세 처리 방식이 다르기 때문입니다. 급여명세서의 과세 대상 급여를 기준으로 다시 계산해 보세요.")
        ],
        "related": ["savings", "loan", "hourly-pay"],
        "guide": "youth-finance",
        "ui": """
<div class="tool-box" data-tool="salary">
  <div class="preset-bar" role="group" aria-label="연봉 빠른 입력">
    <span class="preset-label">빠른 입력</span>
    <button type="button" class="preset" data-target="salary-annual" data-value="3000">3,000만</button>
    <button type="button" class="preset" data-target="salary-annual" data-value="4000">4,000만</button>
    <button type="button" class="preset" data-target="salary-annual" data-value="5000">5,000만</button>
    <button type="button" class="preset" data-target="salary-annual" data-value="6000">6,000만</button>
    <button type="button" class="preset" data-target="salary-annual" data-value="8000">8,000만</button>
  </div>
  <div class="tool-fields">
    <label class="field"><span>연봉 (만원)</span><input id="salary-annual" type="number" inputmode="numeric" min="0" step="100" value="4000"><small>세전 연봉, 상여 포함 총액</small></label>
    <label class="field"><span>부양가족 수 (본인 포함)</span>
      <select id="salary-dependents">
        <option value="1" selected>1명 (본인만)</option>
        <option value="2">2명</option>
        <option value="3">3명</option>
        <option value="4">4명</option>
        <option value="5">5명</option>
        <option value="6">6명 이상</option>
      </select>
      <small>기본공제 1인당 연 150만 원</small>
    </label>
    <label class="field"><span>월 비과세액 (만원)</span><input id="salary-nontax" type="number" inputmode="numeric" min="0" step="1" value="20"><small>식대 등 비과세 수당</small></label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="salary">실수령액 계산하기</button>
    <button type="button" class="btn btn-ghost" data-reset="salary">초기화</button>
  </div>
  <div class="tool-result" id="salary-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="salary-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="salary" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">2026년 4대보험 요율 기준 · 간이 세액 계산 · 참고용</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 2. 예금·적금
    {
        "slug": "savings",
        "category": "calculator",
        "emoji": "🏦",
        "title": "예금·적금 이자 계산기",
        "nav": "예금·적금 이자",
        "summary": "단리·복리와 일반과세 15.4%·비과세를 비교해 만기 수령액을 계산합니다.",
        "meta_title": "예금·적금 이자 계산기 — 단리·복리, 세후 만기 수령액 비교",
        "meta_description": "예금과 적금의 단리·복리 이자를 계산하고 일반과세 15.4%와 비과세의 차이를 비교합니다. 월 납입액과 기간을 넣으면 세후 만기 수령액을 바로 확인할 수 있습니다.",
        "lead": "예금인지 적금인지, 단리인지 복리인지에 따라 이자가 달라집니다. 세후 만기 수령액을 계산해 보세요.",
        "keywords": ["예금 이자 계산기", "적금 이자 계산기", "단리 복리", "이자소득세 15.4%", "비과세 적금"],
        "app_category": "FinanceApplication",
        "updated": "2026-12-07",
        "intro": [
            "같은 금리라도 예금과 적금, 단리와 복리는 결과가 크게 다릅니다. 예금은 목돈을 한 번에 맡기고, 적금은 매달 나눠 넣기 때문에 실제로 이자가 붙는 기간이 다릅니다. 이 계산기는 두 상품을 한 화면에서 비교할 수 있게 만들었습니다.",
            "이자소득에는 일반적으로 15.4%(소득세 14% + 지방소득세 1.4%)가 붙습니다. 비과세 상품이나 세금우대 상품은 세금이 0원 또는 9.5%로 줄어들어 세후 수령액이 달라집니다.",
            "금융기관의 실제 상품은 우대금리 조건, 중도해지 금리, 월 납입일 등에 따라 계산 결과와 차이가 날 수 있습니다. 가입 전 상품설명서의 이자 계산 예시와 함께 확인하세요."
        ],
        "how": [
            ("상품 유형 선택", "목돈을 한 번에 넣는 예금인지, 매달 넣는 적금인지 고릅니다."),
            ("원금 또는 월 납입액 입력", "예금은 맡길 원금을, 적금은 매달 넣을 금액을 입력합니다."),
            ("금리와 기간 입력", "연 이자율(%)과 가입 기간(개월)을 넣습니다. 우대금리가 있으면 포함한 최종 금리를 넣으세요."),
            ("단리·복리와 과세 방식 선택", "이자에 다시 이자가 붙는 복리인지, 일반과세인지 비과세인지 고릅니다."),
            ("세후 수령액 확인", "세전 이자, 세금, 세후 이자, 만기 수령액과 일반과세·비과세 비교표를 확인합니다.")
        ],
        "formula_intro": "계산에 사용하는 공식은 다음과 같습니다. 월 단위 복리는 매달 이자를 원금에 더하는 방식으로 계산합니다.",
        "formula": [
            "예금 단리: 이자 = 원금 × 연이율 × (개월 수 ÷ 12).",
            "예금 복리: 원리금 = 원금 × (1 + 연이율 ÷ 12)^(개월 수). 이자 = 원리금 - 원금.",
            "적금 단리: 이자 = 월 납입액 × 연이율 ÷ 12 × n(n+1)÷2 (n은 납입 개월 수). 첫 달 납입금이 가장 오래 이자를 받습니다.",
            "적금 복리: 매달 납입한 금액을 각각 남은 개월 수만큼 월 복리로 키운 뒤 모두 더합니다.",
            "세후 이자 = 세전 이자 × (1 - 세율). 일반과세 15.4%, 비과세 0%를 적용합니다."
        ],
        "cautions": [
            "예금자보호 한도는 2025년 9월 1일부터 금융기관별 1인당 1억 원입니다. 한 곳에 큰 금액을 맡긴다면 보호 한도를 확인하세요.",
            "우대금리는 급여 이체, 카드 사용, 자동이체 등 조건을 충족해야 적용되는 경우가 많습니다. 조건을 못 채우면 기본금리만 받습니다.",
            "중도해지하면 약정금리보다 낮은 중도해지금리가 적용될 수 있습니다.",
            "비과세 상품은 가입 자격과 납입 한도가 정해져 있습니다. 조세특례가 종료된 상품도 있으니 가입 전 확인하세요.",
            "이 계산기는 세금을 단순 적용하며, 금융소득종합과세 대상자는 실제 세부담이 달라질 수 있습니다."
        ],
        "faq": [
            ("예금과 적금은 이자 계산이 어떻게 다른가요?", "예금은 맡긴 원금 전체가 가입 기간 내내 이자를 받습니다. 적금은 매달 넣은 돈마다 이자가 붙는 기간이 달라서, 같은 금리·기간이면 예금이 유리합니다. 대신 적금은 매달 돈을 모으는 데 적합합니다."),
            ("단리와 복리 차이는 얼마나 되나요?", "기간이 짧으면 차이가 작지만, 3년 이상 장기로 갈수록 복리 효과가 커집니다. 월 복리 기준으로 연 4%·3년이면 단리보다 이자가 몇만 원 더 붙는 수준입니다."),
            ("이자소득세 15.4%는 어떻게 계산되나요?", "이자소득에 소득세 14%와 지방소득세 1.4%를 합한 15.4%를 적용합니다. 세전 이자가 100만 원이면 세금 15만 4,000원을 빼고 84만 6,000원을 받습니다."),
            ("비과세 적금은 아무나 가입할 수 있나요?", "아닙니다. 청년·장병·농어민 등 대상별 요건과 납입 한도가 있습니다. 2026년 기준 청년도약계좌는 신규 가입이 종료되었으므로, 현재 가입 가능한 상품은 은행과 정부 공고에서 확인해야 합니다."),
            ("만기 전에 해지하면 이자는 어떻게 되나요?", "가입한 지 얼마 되지 않아 해지하면 중도해지금리가 적용되어 약정 이자의 일부만 받거나 거의 받지 못할 수 있습니다. 상품별 중도해지 조건을 확인하세요.")
        ],
        "related": ["salary", "loan", "rent-conversion"],
        "guide": "youth-finance",
        "ui": """
<div class="tool-box" data-tool="savings">
  <div class="preset-bar" role="group" aria-label="납입액 빠른 입력">
    <span class="preset-label">납입액</span>
    <button type="button" class="preset" data-target="savings-amount" data-value="30">30만</button>
    <button type="button" class="preset" data-target="savings-amount" data-value="50">50만</button>
    <button type="button" class="preset" data-target="savings-amount" data-value="100">100만</button>
  </div>
  <div class="preset-bar" role="group" aria-label="기간 빠른 입력">
    <span class="preset-label">기간</span>
    <button type="button" class="preset" data-target="savings-months" data-value="12">12개월</button>
    <button type="button" class="preset" data-target="savings-months" data-value="24">24개월</button>
    <button type="button" class="preset" data-target="savings-months" data-value="36">36개월</button>
  </div>
  <div class="tool-fields">
    <label class="field"><span>상품 유형</span>
      <select id="savings-mode"><option value="deposit" selected>예금 (목돈 예치)</option><option value="installment">적금 (매달 납입)</option></select>
    </label>
    <label class="field"><span id="savings-amount-label">원금 (만원)</span><input id="savings-amount" type="number" inputmode="numeric" min="0" step="10" value="1000"></label>
    <label class="field"><span>연 이자율 (%)</span><input id="savings-rate" type="number" inputmode="decimal" min="0" step="0.01" value="3.5"></label>
    <label class="field"><span>기간 (개월)</span><input id="savings-months" type="number" inputmode="numeric" min="1" step="1" value="12"></label>
    <label class="field"><span>이자 방식</span>
      <select id="savings-interest"><option value="simple" selected>단리</option><option value="compound">복리 (월 복리)</option></select>
    </label>
    <label class="field"><span>과세 방식</span>
      <select id="savings-tax"><option value="15.4" selected>일반과세 15.4%</option><option value="9.5">세금우대 9.5%</option><option value="0">비과세 0%</option></select>
    </label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="savings">이자 계산하기</button>
    <button type="button" class="btn btn-ghost" data-reset="savings">초기화</button>
  </div>
  <div class="tool-result" id="savings-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="savings-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="savings" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">예금자보호 한도 1억 원(2025.9.1~) · 실제 상품은 우대금리 조건에 따라 달라집니다.</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 3. 대출
    {
        "slug": "loan",
        "category": "calculator",
        "emoji": "📉",
        "title": "대출 이자 상환 계산기",
        "nav": "대출 상환",
        "summary": "원리금균등·원금균등·만기일시 상환의 월 납입액과 총 이자를 비교합니다.",
        "meta_title": "대출 이자 상환 계산기 — 원리금균등·원금균등·만기일시 비교",
        "meta_description": "대출금액과 금리, 기간을 입력해 원리금균등·원금균등·만기일시 상환 방식의 월 납입액과 총 이자를 비교합니다. 상환 방식별 차이를 표로 확인하세요.",
        "lead": "같은 대출이라도 상환 방식에 따라 매달 나가는 돈과 총 이자가 달라집니다. 세 가지 방식을 비교해 보세요.",
        "keywords": ["대출 이자 계산기", "원리금균등", "원금균등", "만기일시", "대출 상환 계산"],
        "app_category": "FinanceApplication",
        "updated": "2026-12-07",
        "intro": [
            "대출 상환 방식은 크게 원리금균등, 원금균등, 만기일시로 나뉩니다. 원리금균등은 매달 같은 금액을 내고, 원금균등은 원금을 똑같이 나눠 내면서 이자가 줄어듭니다. 만기일시는 이자만 내다가 만기에 원금을 한꺼번에 갚습니다.",
            "총 이자는 원금균등이 가장 적고, 만기일시가 가장 많습니다. 대신 원금균등은 초반 납입 부담이 크고, 만기일시는 매달 부담이 작습니다. 소득 흐름과 자금 계획에 맞는 방식을 고르는 것이 중요합니다.",
            "이 계산기는 원 단위 반올림과 단순 균등분할을 사용합니다. 실제 금융기관은 일 단위 이자, 중도상환수수료, 인지세, 근저당 설정 비용 등이 붙어 결과가 조금 달라질 수 있습니다."
        ],
        "how": [
            ("대출금액 입력", "실제로 받은 또는 받을 대출 원금을 만원 단위로 입력합니다."),
            ("연 이자율 입력", "약정 금리를 입력합니다. 변동금리라면 현재 적용 금리 또는 예상 금리를 넣으세요."),
            ("기간 입력", "상환 기간을 년 단위로 입력합니다. 30년이면 30을 넣습니다."),
            ("상환 방식 선택", "원리금균등, 원금균등, 만기일시 중 하나를 고릅니다."),
            ("결과 비교", "월 납입액, 총 이자, 총 상환액과 연도별 요약을 확인합니다.")
        ],
        "formula_intro": "각 상환 방식의 계산 공식은 다음과 같습니다. r은 월 이자율(연이율÷12), n은 총 상환 개월 수입니다.",
        "formula": [
            "원리금균등: 월 납입액 = P × r ÷ (1 - (1+r)^(-n)). 매달 납입액은 같지만, 초반에는 이자 비중이 크고 후반에는 원금 비중이 커집니다.",
            "원금균등: 매달 원금 = P ÷ n. 이자 = 남은 원금 × r. 월 납입액은 매달 조금씩 줄어듭니다.",
            "만기일시: 매달 이자 = P × r. 만기에 원금 P를 한꺼번에 갚습니다.",
            "총 이자 = 모든 회차 이자의 합계. 총 상환액 = 원금 + 총 이자."
        ],
        "cautions": [
            "변동금리 대출은 기준금리가 오르면 월 납입액과 총 이자가 늘어납니다. 스트레스 금리 시나리오도 함께 확인하세요.",
            "중도상환수수료가 있으면 예상보다 일찍 갚아도 비용이 발생할 수 있습니다.",
            "주택담보대출은 LTV·DTI·DSR 규제에 따라 한도가 달라집니다. 계산 결과는 한도와 무관합니다.",
            "신용대출은 실제 적용 금리가 신용도에 따라 크게 달라질 수 있습니다.",
            "이 계산기는 참고용이며, 금융기관의 상환계획표와 차이가 있을 수 있습니다."
        ],
        "faq": [
            ("원리금균등과 원금균등 중 무엇이 유리한가요?", "총 이자는 원금균등이 적습니다. 하지만 초반 월 납입액이 커서 현금 흐름이 빠듯하면 원리금균등이 무리 없습니다. 여유 자금이 있고 이자를 줄이고 싶다면 원금균등을 고려하세요."),
            ("만기일시 상환은 어떤 경우에 쓰나요?", "매달 이자 부담을 낮추고 만기에 원금을 갚을 계획이 있을 때 사용합니다. 만기에 원금을 마련하지 못하면 재대출이나 연장이 필요하고, 총 이자는 가장 많습니다."),
            ("금리가 1%p 오르면 월 납입액은 얼마나 늘어나나요?", "대출금액과 기간에 따라 다르지만, 3억 원·30년 원리금균등 기준으로 연 4%에서 5%로 오르면 월 납입액이 약 17만 원 늘어납니다. 계산기에 금리를 바꿔 넣어 직접 비교해 보세요."),
            ("중도상환수수료는 어떻게 계산되나요?", "보통 상환금액 × 수수료율 × (남은 기간 ÷ 대출 기간)으로 계산합니다. 은행별로 0.7~1.4% 수준이며 3년 이상 지나면 면제되는 경우가 많습니다. 정확한 금액은 대출 약정서를 확인하세요."),
            ("전세자금대출도 이 계산기로 계산할 수 있나요?", "네. 원금과 금리, 기간을 넣으면 됩니다. 다만 전세자금대출은 보증료와 보증기관 심사가 별도로 붙으므로 월 납입액은 참고용으로만 보세요.")
        ],
        "related": ["savings", "rent-conversion", "salary"],
        "guide": "youth-housing",
        "ui": """
<div class="tool-box" data-tool="loan">
  <div class="preset-bar" role="group" aria-label="대출금액 빠른 입력">
    <span class="preset-label">대출금액</span>
    <button type="button" class="preset" data-target="loan-amount" data-value="10000">1억</button>
    <button type="button" class="preset" data-target="loan-amount" data-value="30000">3억</button>
    <button type="button" class="preset" data-target="loan-amount" data-value="50000">5억</button>
  </div>
  <div class="preset-bar" role="group" aria-label="기간 빠른 입력">
    <span class="preset-label">기간</span>
    <button type="button" class="preset" data-target="loan-years" data-value="10">10년</button>
    <button type="button" class="preset" data-target="loan-years" data-value="20">20년</button>
    <button type="button" class="preset" data-target="loan-years" data-value="30">30년</button>
  </div>
  <div class="tool-fields">
    <label class="field"><span>대출금액 (만원)</span><input id="loan-amount" type="number" inputmode="numeric" min="0" step="100" value="30000"></label>
    <label class="field"><span>연 이자율 (%)</span><input id="loan-rate" type="number" inputmode="decimal" min="0" step="0.01" value="4.5"></label>
    <label class="field"><span>기간 (년)</span><input id="loan-years" type="number" inputmode="numeric" min="1" max="50" step="1" value="30"></label>
    <label class="field"><span>상환 방식</span>
      <select id="loan-method">
        <option value="equal-payment" selected>원리금균등</option>
        <option value="equal-principal">원금균등</option>
        <option value="bullet">만기일시</option>
      </select>
    </label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="loan">상환액 계산하기</button>
    <button type="button" class="btn btn-ghost" data-reset="loan">초기화</button>
  </div>
  <div class="tool-result" id="loan-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="loan-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="loan" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">단순 계산 · 중도상환수수료·보증료·인지세 제외</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 4. 전월세
    {
        "slug": "rent-conversion",
        "category": "calculator",
        "emoji": "🏠",
        "title": "전월세 전환율·월세 환산 계산기",
        "nav": "전월세 전환",
        "summary": "보증금을 월세로, 월세를 보증금으로 바꿀 때 법정 전환율로 환산합니다.",
        "meta_title": "전월세 전환율 계산기 — 보증금↔월세 환산, 법정 상한 5.25%",
        "meta_description": "보증금을 월세로 또는 월세를 보증금으로 환산합니다. 2026년 12월 기준 법정 전환율 상한(기준금리 3.25%+2%p=5.25%)으로 계산하고 환산보증금도 확인하세요.",
        "lead": "보증금 일부를 월세로 바꾸거나 그 반대로 바꿀 때, 법정 전환율로 월세와 보증금을 환산합니다.",
        "keywords": ["전월세 전환율", "월세 환산", "보증금 월세", "법정 전환율", "환산보증금"],
        "app_category": "FinanceApplication",
        "updated": "2026-12-07",
        "intro": [
            "전월세 전환율은 보증금과 월세를 서로 바꿀 때 적용하는 비율입니다. 주택임대차보호법은 보증금을 월세로 전환할 때 기준금리에 대통령령으로 정한 이율을 더한 비율의 상한을 두고 있습니다.",
            "2026년 12월 7일 기준 한국은행 기준금리는 연 3.25%이고, 주택임대차보호법 시행령이 정한 이율은 연 2%입니다. 따라서 법정 전환율 상한은 연 5.25%입니다. 기준금리가 바뀌면 상한도 함께 바뀝니다.",
            "예를 들어 보증금 1억 원을 연 5.25%로 월세로 전환하면 월 43만 7,500원이 됩니다. 실제 계약에서는 보증금 일부만 전환하거나, 임대인과 다른 비율로 합의할 수 있지만 법정 상한을 넘을 수는 없습니다.",
            "임대료 증액 청구는 별도로 5% 상한이 적용됩니다. 전환율과 증액률은 다른 제도이므로 혼동하지 않도록 주의하세요."
        ],
        "how": [
            ("전환 방향 선택", "보증금을 월세로 바꾸는지, 월세를 보증금으로 바꾸는지 고릅니다."),
            ("보증금·월세 입력", "현재 계약의 보증금과 월세를 만원 단위로 입력합니다."),
            ("전환율 확인", "기본값은 2026년 12월 기준 법정 상한 5.25%입니다. 실제 합의한 비율이 있으면 수정하세요."),
            ("환산 결과 확인", "환산 월세 또는 환산 보증금, 환산보증금, 법정 상한 여부를 확인합니다.")
        ],
        "formula_intro": "전월세 전환의 기본 공식은 다음과 같습니다. 금액은 원 단위로 반올림합니다.",
        "formula": [
            "보증금 → 월세: 월세 = 보증금 × 전환율 ÷ 12.",
            "월세 → 보증금: 보증금 = 월세 × 12 ÷ 전환율.",
            "환산보증금 = 보증금 + (월세 × 12 ÷ 전환율). 임대료 증액 청구나 우선변제 판단에 쓰입니다.",
            "법정 전환율 상한 = 한국은행 기준금리 + 2%p. 2026년 12월 7일 기준 3.25% + 2%p = 5.25%입니다."
        ],
        "cautions": [
            "법정 상한은 보증금을 월세로 전환할 때 적용됩니다. 이미 정한 월세를 올리는 임대료 증액은 별도로 5% 상한이 적용됩니다.",
            "보증금 일부만 전환하는 경우 전환하는 금액에만 전환율을 적용합니다.",
            "관리비·수도세 등 월세 외 비용은 전환 대상이 아닙니다.",
            "상가·오피스텔 등 주택이 아닌 임대차에는 다른 법령이 적용될 수 있습니다.",
            "기준금리는 한국은행 금융통화위원회 결정에 따라 수시로 바뀝니다. 계약 전 최신 기준금리를 확인하세요."
        ],
        "faq": [
            ("법정 전환율 상한은 얼마인가요?", "2026년 12월 7일 기준 연 5.25%입니다. 한국은행 기준금리 3.25%에 주택임대차보호법 시행령이 정한 연 2%를 더한 값입니다. 기준금리가 오르면 상한도 올라갑니다."),
            ("보증금 1억 원을 월세로 바꾸면 월세는 얼마인가요?", "법정 상한 5.25%를 적용하면 월 43만 7,500원입니다. 보증금 1억 원 × 5.25% ÷ 12로 계산합니다. 실제 계약에서는 이보다 낮은 비율로 합의할 수 있습니다."),
            ("월세 50만 원을 보증금으로 바꾸면 얼마인가요?", "연 5.25% 기준으로 약 1억 1,429만 원입니다. 월세 50만 원 × 12 ÷ 0.0525로 계산합니다."),
            ("전환율을 초과하면 어떻게 하나요?", "초과 지급한 차임은 임차인이 반환을 청구할 수 있습니다. 계약서와 입금 내역을 보관하고, 분쟁이 있으면 주택임대차분쟁조정위원회에 조정을 신청할 수 있습니다."),
            ("환산보증금은 어디에 쓰나요?", "임대료 증액 청구의 기준이 되는 금액으로, 보증금에 월세를 전환율로 환산한 금액을 더해 구합니다. 지역별 우선변제 기준을 판단할 때도 활용됩니다.")
        ],
        "related": ["loan", "salary", "savings"],
        "guide": "youth-housing",
        "ui": """
<div class="tool-box" data-tool="rent">
  <div class="preset-bar" role="group" aria-label="보증금 빠른 입력">
    <span class="preset-label">보증금</span>
    <button type="button" class="preset" data-target="rent-deposit" data-value="10000">1억</button>
    <button type="button" class="preset" data-target="rent-deposit" data-value="20000">2억</button>
    <button type="button" class="preset" data-target="rent-deposit" data-value="30000">3억</button>
    <button type="button" class="preset" data-target="rent-deposit" data-value="50000">5억</button>
  </div>
  <div class="tool-fields">
    <label class="field"><span>전환 방향</span>
      <select id="rent-direction"><option value="deposit-to-rent" selected>보증금 → 월세</option><option value="rent-to-deposit">월세 → 보증금</option></select>
    </label>
    <label class="field"><span>보증금 (만원)</span><input id="rent-deposit" type="number" inputmode="numeric" min="0" step="100" value="30000"></label>
    <label class="field"><span>월세 (만원)</span><input id="rent-monthly" type="number" inputmode="numeric" min="0" step="1" value="50"></label>
    <label class="field"><span>적용 전환율 (%)</span><input id="rent-rate" type="number" inputmode="decimal" min="0" step="0.01" value="5.25"><small>법정 상한 = 기준금리 + 2%p</small></label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="rent">환산하기</button>
    <button type="button" class="btn btn-ghost" data-reset="rent">초기화</button>
  </div>
  <div class="tool-result" id="rent-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="rent-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="rent" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">2026-12-07 기준금리 3.25% · 법정 상한 5.25% · 주택 기준</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 5. 시급·주휴
    {
        "slug": "hourly-pay",
        "category": "calculator",
        "emoji": "⏱️",
        "title": "시급·주휴수당 계산기",
        "nav": "시급·주휴수당",
        "summary": "2026년 최저임금 10,320원 기준으로 주급·월급과 주휴수당을 계산합니다.",
        "meta_title": "시급·주휴수당 계산기 2026 — 최저임금 10,320원 월급 계산",
        "meta_description": "2026년 최저임금 시급 10,320원을 기준으로 주휴수당과 주급·월급을 계산합니다. 주 근로시간과 근무일을 입력해 아르바이트 급여를 확인하세요.",
        "lead": "시급과 주 근로시간을 입력하면 주휴수당을 포함한 주급·월급·연봉을 계산합니다.",
        "keywords": ["주휴수당 계산기", "시급 계산기", "2026 최저임금", "알바 월급", "주휴수당 조건"],
        "app_category": "FinanceApplication",
        "updated": "2026-12-07",
        "intro": [
            "2026년 적용 최저임금은 시간급 10,320원입니다. 월 209시간(주 40시간, 유급주휴 8시간 포함) 기준 월 환산액은 2,156,880원입니다. 최저임금은 업종 구분 없이 모든 사업장에 적용됩니다.",
            "주휴수당은 주 15시간 이상 근무하고 소정근로일을 개근한 근로자에게 지급되는 유급휴일 수당입니다. 주 40시간 근무자는 8시간분, 그보다 적게 일하면 주 근로시간에 비례한 시간분을 받습니다.",
            "이 계산기는 주휴수당을 포함한 주급과 월평균 급여를 보여줍니다. 실제 급여는 근무일 수, 연장·야간·휴일 근로 가산수당, 식대·교통비 등에 따라 달라질 수 있습니다."
        ],
        "how": [
            ("시급 입력", "계약한 시급을 입력합니다. 2026년 최저임금은 10,320원입니다."),
            ("주 근로시간 입력", "한 주에 실제로 일하는 시간을 넣습니다. 주 15시간 미만이면 주휴수당이 발생하지 않습니다."),
            ("주휴수당 포함 여부 선택", "주휴수당을 받는 조건이면 체크합니다."),
            ("결과 확인", "주급, 월평균 급여, 연봉 환산액과 주휴수당 금액을 확인합니다.")
        ],
        "formula_intro": "주휴수당과 월급 환산은 다음 공식을 사용합니다. 월평균 주 수는 4.345주(365÷7÷12)로 계산합니다.",
        "formula": [
            "주휴시간 = 주 소정근로시간 ÷ 5. 주 40시간이면 8시간, 주 20시간이면 4시간입니다.",
            "주휴수당 = 주휴시간 × 시급. 주 15시간 미만이거나 개근하지 못하면 지급되지 않을 수 있습니다.",
            "주급 = (시급 × 주 근로시간) + 주휴수당.",
            "월평균 급여 = 주급 × 4.345. 연봉 = 월평균 급여 × 12."
        ],
        "cautions": [
            "주휴수당은 근로기준법상 5인 이상 사업장에 적용됩니다. 5인 미만 사업장은 별도 규정을 확인하세요.",
            "주 15시간 미만 근로자는 주휴수당 대상이 아닙니다.",
            "결근·지각·조퇴로 소정근로일을 채우지 못하면 주휴수당이 줄거나 지급되지 않을 수 있습니다.",
            "최저임금 위반 여부는 주휴수당을 포함한 실질 시급으로 판단할 수 있습니다. 급여명세서를 확인하세요.",
            "연장·야간·휴일 근로에는 가산수당이 붙습니다. 이 계산기에는 반영되어 있지 않습니다."
        ],
        "faq": [
            ("2026년 최저임금은 얼마인가요?", "2026년 1월 1일부터 12월 31일까지 적용되는 최저임금은 시간급 10,320원입니다. 월 209시간 기준 2,156,880원이며, 업종 구분 없이 모든 사업장에 적용됩니다."),
            ("주휴수당은 누가 받을 수 있나요?", "주 15시간 이상 근무하고, 근로계약서에 정한 소정근로일을 개근한 근로자입니다. 5인 이상 사업장에 적용되며, 주 15시간 미만이면 대상이 아닙니다."),
            ("주 20시간 일하면 주휴수당은 얼마인가요?", "주휴시간이 20÷5=4시간이므로 시급 10,320원 기준 주휴수당은 41,280원입니다. 주급은 (10,320×20)+41,280=247,680원이 됩니다."),
            ("월급은 어떻게 계산하나요?", "주급에 4.345를 곱해 월평균을 구합니다. 주 40시간·시급 10,320원이면 기본급 412,800원에 주휴수당 82,560원을 더해 주급 495,360원입니다. 여기에 4.345를 곱하면 약 2,152,339원으로, 월 209시간 기준 2,156,880원과 거의 같습니다."),
            ("5인 미만 사업장도 주휴수당을 줘야 하나요?", "근로기준법상 주휴수당은 5인 이상 사업장에 적용됩니다. 다만 근로계약서나 취업규칙에 주휴수당을 지급하기로 했다면 약속에 따라 지급해야 합니다.")
        ],
        "related": ["salary", "dday", "char-count"],
        "guide": "job-support",
        "ui": """
<div class="tool-box" data-tool="hourly">
  <div class="preset-bar" role="group" aria-label="시급 빠른 입력">
    <span class="preset-label">시급</span>
    <button type="button" class="preset" data-target="hourly-wage" data-value="10320">10,320원 (최저)</button>
    <button type="button" class="preset" data-target="hourly-wage" data-value="11000">11,000원</button>
    <button type="button" class="preset" data-target="hourly-wage" data-value="12000">12,000원</button>
    <button type="button" class="preset" data-target="hourly-wage" data-value="15000">15,000원</button>
  </div>
  <div class="tool-fields">
    <label class="field"><span>시급 (원)</span><input id="hourly-wage" type="number" inputmode="numeric" min="0" step="10" value="10320"><small>2026년 최저임금 10,320원</small></label>
    <label class="field"><span>주 근로시간</span><input id="hourly-hours" type="number" inputmode="decimal" min="0" max="80" step="0.5" value="40"></label>
    <label class="field field-check"><input id="hourly-holiday" type="checkbox" checked><span>주휴수당 포함</span></label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="hourly">급여 계산하기</button>
    <button type="button" class="btn btn-ghost" data-reset="hourly">초기화</button>
  </div>
  <div class="tool-result" id="hourly-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="hourly-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="hourly" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">주 15시간 이상·개근 시 주휴수당 발생 · 5인 이상 사업장 기준</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 6. 글자수
    {
        "slug": "char-count",
        "category": "tool",
        "emoji": "✍️",
        "title": "글자수 세기 — 자소서·블로그 글자수·바이트",
        "nav": "글자수 세기",
        "summary": "공백 포함·제외 글자수, UTF-8 바이트, 단어 수와 예상 읽기 시간을 실시간으로 셉니다.",
        "meta_title": "글자수 세기 — 공백 포함·제외, 바이트, 자소서 글자수 계산",
        "meta_description": "자소서·블로그 글의 공백 포함·제외 글자수와 UTF-8 바이트, 단어 수, 예상 읽기 시간을 실시간으로 계산합니다. 1,000자 기준 진행률도 확인하세요.",
        "lead": "글을 붙여넣으면 공백 포함·제외 글자수와 바이트, 읽기 시간을 바로 보여줍니다.",
        "keywords": ["글자수 세기", "자소서 글자수", "공백 제외 글자수", "바이트 계산", "블로그 글자수"],
        "app_category": "UtilitiesApplication",
        "updated": "2026-12-07",
        "intro": [
            "자기소개서, 블로그, 과제, 입사 지원서는 글자수 제한이 있는 경우가 많습니다. 기관마다 공백을 포함하는지, 바이트(byte)로 세는지 기준이 달라서 같은 글도 숫자가 다르게 나옵니다.",
            "이 도구는 입력한 글을 기준으로 공백 포함 글자수, 공백 제외 글자수, UTF-8 바이트, 단어 수, 줄 수, 예상 읽기 시간을 동시에 계산합니다. 한글은 UTF-8에서 글자당 3바이트, 영문·숫자는 1바이트, 줄바꿈은 1바이트로 계산합니다.",
            "예상 읽기 시간은 한국어 성인 기준 분당 500자로 계산한 참고값입니다. 발표 원고나 영상 스크립트라면 실제 말하는 속도에 맞춰 조정하세요."
        ],
        "how": [
            ("글 입력 또는 붙여넣기", "입력창에 글을 직접 쓰거나 기존 문서에서 복사해 붙여넣습니다."),
            ("기준 확인", "공백 포함·제외와 바이트 수치를 함께 봅니다. 지원 기관의 기준과 비교하세요."),
            ("1,000자 진행률 확인", "자소서 1,000자 기준으로 얼마나 채웠는지 막대와 남은 글자수로 보여줍니다."),
            ("필요하면 복사", "글은 서버로 전송되지 않고 브라우저 안에서만 계산됩니다.")
        ],
        "formula_intro": "글자수 계산 기준은 다음과 같습니다. 기관의 공식 기준과 다를 수 있으니 최종 제출 전에 지원 사이트의 카운터로 한 번 더 확인하세요.",
        "formula": [
            "공백 포함 글자수 = 줄바꿈을 포함한 전체 문자 수.",
            "공백 제외 글자수 = 공백, 탭, 줄바꿈을 제외한 문자 수.",
            "UTF-8 바이트 = 한글·한자 3바이트, 영문·숫자·공백 1바이트, 줄바꿈 1바이트의 합.",
            "단어 수 = 공백으로 구분한 어절 수. 줄 수 = 줄바꿈으로 나눈 줄 수.",
            "예상 읽기 시간 = 공백 제외 글자수 ÷ 500자(분)."
        ],
        "cautions": [
            "글자수 기준은 지원 기관·플랫폼마다 다릅니다. 공백 포함인지, 바이트 기준인지 공고를 확인하세요.",
            "MS워드·한글 프로그램의 글자수 카운터와 이 도구의 숫자가 다를 수 있습니다. 특수문자·줄바꿈 처리 방식이 다르기 때문입니다.",
            "이모지와 특수문자는 UTF-8에서 4바이트 이상 차지할 수 있습니다.",
            "입력한 글은 서버로 전송되지 않고 이 브라우저에만 저장됩니다. 공용 기기에서는 입력 지우기 버튼으로 삭제하세요.",
            "읽기 시간은 참고값이며, 발표·낭독 속도에 따라 달라집니다."
        ],
        "faq": [
            ("공백 포함과 공백 제외 중 어떤 기준을 봐야 하나요?", "지원 공고에 적힌 기준을 따라야 합니다. 대부분 자소서는 공백 포함 글자수를 기준으로 하고, 일부 시스템은 공백 제외 또는 바이트를 사용합니다. 둘 다 확인해 두면 안전합니다."),
            ("한글 1,000자는 몇 바이트인가요?", "한글만 있으면 글자당 3바이트라 약 3,000바이트입니다. 영문과 숫자가 섞이면 줄어들고, 공백과 줄바꿈도 1바이트씩 더해집니다."),
            ("MS워드 글자수와 왜 다른가요?", "워드는 줄바꿈, 특수문자, 각주 등을 세는 방식이 다릅니다. 제출 사이트의 카운터가 최종 기준이므로 마지막에 그곳에서 확인하세요."),
            ("예상 읽기 시간은 어떻게 계산하나요?", "한국어 성인 기준 분당 500자로 나눈 값입니다. 1,000자면 약 2분, 2,000자면 약 4분으로 표시됩니다."),
            ("입력한 내용이 저장되나요?", "이 도구는 브라우저에서만 동작하며 입력한 글을 서버로 보내지 않습니다. 다시 방문했을 때 이어서 쓸 수 있도록 최근 글만 이 브라우저에 저장되고, 입력 지우기 버튼으로 지울 수 있습니다.")
        ],
        "related": ["gpa", "english-score", "dday"],
        "guide": "job-support",
        "ui": """
<div class="tool-box" data-tool="charcount">
  <label class="field field-wide"><span>글 입력</span><textarea id="char-text" rows="10" placeholder="자기소개서, 블로그 글, 과제 등을 붙여넣으세요."></textarea></label>
  <div class="char-stats" id="char-stats" aria-live="polite"></div>
  <div class="progress-wrap">
    <div class="progress-head"><span>자소서 1,000자 기준</span><span id="char-progress-label">0 / 1,000자</span></div>
    <div class="progress"><span id="char-progress-bar" style="width:0%"></span></div>
  </div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="char-stats">글자수 통계 복사</button>
    <button type="button" class="btn btn-ghost btn-sm" data-reset="charcount">입력 지우기</button>
    <span class="tool-hint" data-hint="charcount" hidden>지난번 글을 불러왔습니다</span>
  </div>
  <p class="tool-note">입력한 글은 서버로 전송되지 않습니다. UTF-8 기준 바이트입니다.</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 7. 학점
    {
        "slug": "gpa",
        "category": "tool",
        "emoji": "🎓",
        "title": "대학교 학점 변환기 — 4.5·4.3·4.0·백분위",
        "nav": "학점 변환",
        "summary": "4.5·4.3·4.0 만점 학점을 서로 바꾸고 백분위 점수로 환산합니다.",
        "meta_title": "학점 변환기 — 4.5·4.3·4.0 만점·백분위 환산",
        "meta_description": "4.5, 4.3, 4.0 만점 학점을 서로 변환하고 100점 만점 백분위로 환산합니다. 대학·기업별 환산 기준이 달라 참고용으로 활용하세요.",
        "lead": "우리 학교는 4.5 만점인데 지원 회사는 4.0 만점을 요구할 때, 학점을 빠르게 환산해 보세요.",
        "keywords": ["학점 변환", "4.5 4.3 4.0", "학점 백분위", "GPA 계산", "학점 환산기"],
        "app_category": "UtilitiesApplication",
        "updated": "2026-12-07",
        "intro": [
            "대학마다 학점 만점 기준이 4.5, 4.3, 4.0으로 다르고, 기업·대학원은 지원서에 특정 기준의 학점을 요구하기도 합니다. 이 도구는 입력한 학점을 백분위로 바꾼 뒤 다른 만점 기준으로 환산합니다.",
            "예를 들어 4.5 만점에 4.0이면 백분위 약 88.9점이고, 이를 4.3 만점으로 바꾸면 약 3.82, 4.0 만점으로 바꾸면 약 3.56이 됩니다. 계산은 비례식으로 단순 환산한 값입니다.",
            "학교·기업마다 자체 환산표를 쓰는 경우가 많아 공식 환산과 차이가 날 수 있습니다. 지원서에는 지원 기관이 안내한 환산 기준이 있으면 그 기준을 우선하세요."
        ],
        "how": [
            ("학점 입력", "본인의 평점을 입력합니다. 4.5 만점에 4.12처럼 소수점 둘째 자리까지 넣으세요."),
            ("만점 기준 선택", "4.5, 4.3, 4.0, 100점 만점 중 입력한 기준을 고릅니다."),
            ("변환 결과 확인", "나머지 만점 기준과 백분위 점수가 함께 표시됩니다."),
            ("지원 기준과 비교", "지원 기관의 커트라인과 비교하되, 공식 환산표가 있으면 그 기준을 따릅니다.")
        ],
        "formula_intro": "이 도구는 학점을 백분위로 정규화한 뒤 다시 각 만점 기준으로 곱하는 방식입니다. 학교별 환산표와는 다를 수 있습니다.",
        "formula": [
            "백분위 = 입력 학점 ÷ 입력 만점 × 100.",
            "4.5 환산 = 백분위 ÷ 100 × 4.5.",
            "4.3 환산 = 백분위 ÷ 100 × 4.3.",
            "4.0 환산 = 백분위 ÷ 100 × 4.0."
        ],
        "cautions": [
            "대학마다 학점 환산표가 달라 같은 성적도 기관에 따라 다르게 표시될 수 있습니다.",
            "기업 채용 사이트는 자체 환산 기준을 적용하는 경우가 많습니다. 지원서 작성 전 공고를 확인하세요.",
            "P/F 과목, 재수강 과목, 편입 전 학점의 반영 방식은 학교마다 다릅니다.",
            "백분위는 졸업 성적증명서의 백분위와 다를 수 있습니다. 성적증명서 발급 서비스도 함께 확인하세요.",
            "대학원 지원은 전공 학점이나 마지막 학기 성적을 별도로 보는 경우가 있습니다."
        ],
        "faq": [
            ("4.5 만점 4.0은 4.3 만점으로 몇 점인가요?", "비례 환산으로 약 3.82점입니다. 4.0÷4.5×4.3으로 계산합니다. 학교별 환산표에 따라 3.8~3.9 사이로 표시될 수 있습니다."),
            ("학점 백분위는 어떻게 계산하나요?", "입력 학점을 만점으로 나눠 100을 곱합니다. 4.5 만점 4.05라면 4.05÷4.5×100=90.0점입니다."),
            ("우리 학교 환산표와 숫자가 다른데 괜찮나요?", "이 도구는 단순 비례 환산이라 학교별 환산표와 차이가 날 수 있습니다. 지원서에는 학교 성적증명서의 환산 기준이나 지원 기관의 기준을 우선하세요."),
            ("4.0 만점 3.5는 4.5 만점으로 몇 점인가요?", "3.5÷4.0×4.5=3.94점입니다. 백분위로는 87.5점입니다."),
            ("석사·박사 지원에도 쓸 수 있나요?", "네, 참고용으로 사용할 수 있습니다. 다만 대학원은 전공 학점, 연구 실적, 마지막 학기 성적을 별도로 보는 경우가 많으니 입학처 안내를 확인하세요.")
        ],
        "related": ["english-score", "char-count", "dday"],
        "guide": "student-scholarship",
        "ui": """
<div class="tool-box" data-tool="gpa">
  <div class="tool-fields">
    <label class="field"><span>학점</span><input id="gpa-score" type="number" inputmode="decimal" min="0" step="0.01" value="4.0"></label>
    <label class="field"><span>만점 기준</span>
      <select id="gpa-scale"><option value="4.5" selected>4.5 만점</option><option value="4.3">4.3 만점</option><option value="4.0">4.0 만점</option><option value="100">100점 만점</option></select>
    </label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="gpa">학점 변환하기</button>
    <button type="button" class="btn btn-ghost" data-reset="gpa">초기화</button>
  </div>
  <div class="tool-result" id="gpa-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="gpa-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="gpa" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">단순 비례 환산 · 대학·기업별 공식 환산표와 다를 수 있습니다.</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 8. 어학
    {
        "slug": "english-score",
        "category": "tool",
        "emoji": "🗣️",
        "title": "어학 점수 환산기 — 토익·오픽·토익스피킹",
        "nav": "어학 점수 환산",
        "summary": "토익·오픽·토익스피킹 점수를 서로 비교할 수 있는 참고 범위로 환산합니다.",
        "meta_title": "어학 점수 환산기 — 토익·오픽·토익스피킹 비교",
        "meta_description": "토익, 오픽, 토익스피킹 점수를 서로 비교할 수 있는 참고 범위로 환산합니다. 공식 환산표가 아니므로 채용 공고의 기준을 함께 확인하세요.",
        "lead": "토익 850점은 오픽으로 어느 정도일까요? 세 시험 점수를 참고 범위로 비교해 보세요.",
        "keywords": ["토익 오픽 환산", "토익스피킹 환산", "어학 점수 비교", "오픽 등급", "토익 850 오픽"],
        "app_category": "UtilitiesApplication",
        "updated": "2026-12-07",
        "intro": [
            "토익(TOEIC), 오픽(OPIc), 토익스피킹(TOEIC Speaking)은 측정 방식이 달라 공식적인 점수 환산표가 없습니다. 기업과 기관은 채용 공고에서 각 시험의 최소 기준을 따로 제시하는 경우가 대부분입니다.",
            "이 도구는 널리 쓰이는 참고 범위를 바탕으로 한 시험의 점수를 다른 시험의 예상 구간으로 보여줍니다. 예를 들어 토익 850점은 오픽 IH, 토익스피킹 170~180점 구간으로 안내합니다.",
            "환산 결과는 공식 효력이 없습니다. 지원하려는 기관이 특정 시험만 인정하거나 자체 기준을 두는 경우가 있으므로, 반드시 채용 공고와 기관 안내를 확인하세요."
        ],
        "how": [
            ("시험 선택", "가진 점수가 토익, 오픽, 토익스피킹 중 무엇인지 고릅니다."),
            ("점수 입력", "토익은 0~990점, 토익스피킹은 0~200점을 입력하고, 오픽은 등급을 선택합니다."),
            ("비교 결과 확인", "나머지 두 시험의 예상 구간과 참고 설명을 확인합니다."),
            ("공고 기준과 대조", "지원 기관이 요구하는 시험과 최소 점수를 직접 확인합니다.")
        ],
        "formula_intro": "환산은 시험별 점수 구간을 참고표에 대응시키는 방식입니다. 공식 점수 변환이 아니라 채용 시장에서 통용되는 대략적인 비교입니다.",
        "formula": [
            "토익 900점 이상은 오픽 AL, 토익스피킹 180점 이상 구간으로 안내합니다.",
            "토익 800~899점은 오픽 IH, 토익스피킹 160~180점 구간입니다.",
            "토익 700~799점은 오픽 IM2~IM3, 토익스피킹 140~160점 구간입니다.",
            "오픽 AL은 토익 900점 이상, IH는 800점대, IM3는 750점대, IM2는 700점대로 비교합니다.",
            "토익스피킹 160점 이상은 오픽 IH 이상, 130~150점은 IM2~IM3 구간으로 봅니다."
        ],
        "cautions": [
            "공식 환산표가 아닙니다. 시험별 평가 요소와 난이도가 달라 점수를 1:1로 바꿀 수 없습니다.",
            "기업·대학원·공공기관마다 인정하는 시험과 기준이 다릅니다.",
            "오픽은 등급, 토익스피킹은 점수, 토익은 점수로 표시되어 직접 비교가 어렵습니다.",
            "시험 유효기간(보통 2년)이 지난 점수는 인정되지 않을 수 있습니다.",
            "채용 공고에 ‘토익 800점 이상’처럼 특정 시험만 명시되어 있으면 다른 시험 점수로 대체되지 않을 수 있습니다."
        ],
        "faq": [
            ("토익 850점은 오픽 몇 등급인가요?", "참고로 오픽 IH, 토익스피킹 170~180점 구간으로 안내합니다. 다만 공식 환산이 아니며, 오픽은 말하기 시험이라 토익 점수와 정확히 대응하지 않습니다."),
            ("오픽 IM2는 토익 몇 점 정도인가요?", "참고로 토익 700~749점 구간으로 봅니다. 기업에 따라 IM2를 토익 700점대와 동일하게 보거나, 별도 기준을 적용하기도 합니다."),
            ("토익스피킹 150점은 어느 정도인가요?", "참고로 오픽 IM3, 토익 700~749점 구간입니다. 토익스피킹 150점은 비교적 유창하게 의사소통할 수 있는 수준으로 평가됩니다."),
            ("공식 환산표가 있나요?", "세 시험을 운영하는 기관이 공식적인 상호 환산표를 제공하지는 않습니다. 이 도구의 결과는 채용 시장에서 통용되는 참고 범위입니다."),
            ("어학 성적 유효기간은 얼마인가요?", "토익·토익스피킹·오픽 모두 응시일로부터 2년입니다. 기관에 따라 유효기간을 따로 정할 수 있으니 지원 전에 확인하세요.")
        ],
        "related": ["gpa", "char-count", "dday"],
        "guide": "job-support",
        "ui": """
<div class="tool-box" data-tool="english">
  <div class="tool-fields">
    <label class="field"><span>시험 종류</span>
      <select id="eng-test"><option value="toeic" selected>토익 (TOEIC)</option><option value="opic">오픽 (OPIc)</option><option value="ts">토익스피킹</option></select>
    </label>
    <label class="field" id="eng-score-field"><span>점수</span><input id="eng-score" type="number" inputmode="numeric" min="0" max="990" step="5" value="850"></label>
    <label class="field" id="eng-level-field" hidden><span>오픽 등급</span>
      <select id="eng-level"><option value="AL">AL</option><option value="IH" selected>IH</option><option value="IM3">IM3</option><option value="IM2">IM2</option><option value="IM1">IM1</option><option value="IL">IL</option><option value="NH">NH</option><option value="NM">NM</option><option value="NL">NL</option></select>
    </label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="english">점수 비교하기</button>
    <button type="button" class="btn btn-ghost" data-reset="english">초기화</button>
  </div>
  <div class="tool-result" id="eng-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="eng-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="english" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">공식 환산표 아님 · 채용 공고의 시험별 기준을 우선하세요.</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 9. D-day
    {
        "slug": "dday",
        "category": "tool",
        "emoji": "📅",
        "title": "D-day·기념일·날짜 계산기",
        "nav": "D-day 계산",
        "summary": "목표일까지 남은 날짜와 100일·1주년·기념일 날짜를 한 번에 계산합니다.",
        "meta_title": "D-day 계산기 — 기념일·전역일·졸업일 날짜 계산",
        "meta_description": "목표일까지 남은 일수와 D-day, 100일·200일·1주년 날짜를 계산합니다. 전역일·졸업일·시험일·기념일을 한 번에 정리하세요.",
        "lead": "목표일을 넣으면 D-day와 100일, 1주년, 요일까지 한 번에 계산합니다.",
        "keywords": ["D-day 계산기", "디데이", "100일 계산", "기념일 계산", "전역일 계산"],
        "app_category": "UtilitiesApplication",
        "updated": "2026-12-07",
        "intro": [
            "시험일, 전역일, 졸업일, 여행 출발일, 결혼기념일처럼 특정 날짜까지 남은 기간을 세는 일은 자주 있습니다. 이 도구는 오늘을 기준으로 목표일까지의 D-day와 요일, 100일·200일·1주년 날짜를 계산합니다.",
            "D-day는 목표일이 오늘보다 뒤면 D-숫자, 오늘이면 D-day, 지났으면 D+숫자로 표시합니다. 날짜 계산은 한국 시간 자정을 기준으로 합니다.",
            "100일·200일·1주년은 목표일로부터 계산합니다. 예를 들어 전역일이 목표일이면 전역 후 100일째 되는 날을, 기념일이 목표일이면 1주년 날짜를 보여줍니다."
        ],
        "how": [
            ("목표일 입력", "달력에서 기준이 되는 날짜를 고릅니다."),
            ("이름 입력", "‘전역일’, ‘수능’, ‘결혼기념일’처럼 알아보기 쉬운 이름을 적습니다."),
            ("D-day 확인", "남은 일수와 요일, D-day 표시를 확인합니다."),
            ("기념일 날짜 확인", "100일, 200일, 1주년, 1,000일 날짜를 확인해 달력에 저장합니다.")
        ],
        "formula_intro": "날짜 계산은 시간대 영향을 받지 않도록 연·월·일만 비교합니다.",
        "formula": [
            "D-day = 목표일 - 오늘. 결과가 양수면 D-남은 일수, 0이면 D-day, 음수면 D+지난 일수입니다.",
            "100일째 = 목표일 + 99일. 첫날을 1일로 세는 방식입니다.",
            "1주년 = 목표일의 다음 해 같은 월·일. 윤년 2월 29일은 3월 1일로 계산합니다.",
            "요일은 목표일의 요일을 그대로 표시합니다."
        ],
        "cautions": [
            "D-day 계산 기준일은 한국 시간 자정입니다. 해외에 있으면 기기 시간대에 따라 하루 차이가 날 수 있습니다.",
            "100일 계산은 첫날을 1일로 세는 방식입니다. 업체·문화권에 따라 하루 차이가 날 수 있습니다.",
            "음력 기념일은 이 도구에서 지원하지 않습니다. 음력 생일·제사는 음력 달력을 따로 확인하세요.",
            "윤년 2월 29일이 목표일이면 다음 해 기념일은 3월 1일로 계산됩니다.",
            "법정 기한(세금 신고, 계약 만료)은 공휴일·영업일 기준이 다를 수 있으므로 공식 안내를 확인하세요."
        ],
        "faq": [
            ("D-day는 어떻게 세나요?", "오늘을 기준으로 목표일까지 남은 날짜를 셉니다. 내일이 목표일이면 D-1, 오늘이 목표일이면 D-day, 어제가 목표일이면 D+1로 표시합니다."),
            ("100일째는 언제인가요?", "목표일을 1일로 보고 99일을 더한 날입니다. 예를 들어 1월 1일이 시작일이면 100일째는 4월 10일입니다."),
            ("전역일 계산에도 쓸 수 있나요?", "네. 전역일을 목표일로 넣으면 남은 날짜와 전역 후 100일, 1주년 날짜를 확인할 수 있습니다. 실제 전역일은 부대·병무청 안내가 우선입니다."),
            ("음력 기념일도 계산되나요?", "아니요. 이 도구는 양력만 지원합니다. 음력 생일·제사는 음력 달력이나 기념일 앱을 함께 사용하세요."),
            ("해외에서 계산하면 하루 차이가 나나요?", "기기 시간대에 따라 오늘 날짜가 달라질 수 있습니다. 한국 시간 기준으로 계산하려면 기기 시간대를 Asia/Seoul로 맞추세요.")
        ],
        "related": ["hourly-pay", "char-count", "gpa"],
        "ui": """
<div class="tool-box" data-tool="dday">
  <div class="tool-fields">
    <label class="field"><span>목표일</span><input id="dday-date" type="date" value="2026-12-25"></label>
    <label class="field"><span>이름 (선택)</span><input id="dday-name" type="text" maxlength="30" placeholder="예: 전역일, 수능, 기념일"></label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="dday">D-day 계산하기</button>
    <button type="button" class="btn btn-ghost" data-reset="dday">초기화</button>
  </div>
  <div class="tool-result" id="dday-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="dday-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="dday" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">한국 시간 자정 기준 · 양력만 지원</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 10. 중개보수
    {
        "slug": "brokerage-fee",
        "category": "calculator",
        "emoji": "🏠",
        "title": "부동산 중개보수(복비) 계산기",
        "nav": "중개보수(복비)",
        "summary": "매매·전세·월세 상한요율과 한도액, 월세 환산보증금 특례, 부가세까지 한 번에 계산합니다.",
        "meta_title": "부동산 중개보수(복비) 계산기 2026 — 매매·전세·월세 상한요율",
        "meta_description": "2026년 공인중개사법 상한요율로 매매·전세·월세 중개보수를 계산합니다. 월세 환산보증금(×100, 5천만 원 미만 ×70), 구간별 한도액, 부가세 10%까지 확인하세요.",
        "lead": "거래 금액을 넣으면 2026년 법정 상한요율과 한도액으로 중개보수 상한을 계산합니다. 월세는 환산보증금 특례까지 반영합니다.",
        "keywords": ["중개보수 계산기", "복비 계산", "부동산 중개수수료", "월세 환산보증금", "중개수수료 요율 2026"],
        "app_category": "FinanceApplication",
        "updated": "2026-12-07",
        "intro": [
            "집을 사고팔거나 전세·월세 계약을 맺을 때 공인중개사에게 내는 중개보수(복비)는 협의로 정하지만, 법이 정한 상한을 넘을 수 없습니다. 상한은 「공인중개사법 시행규칙」 별표 1의 거래금액 구간별 상한요율과 한도액으로 정해지고, 시·도 조례도 같은 범위 안에서 요율을 정합니다. 2021년 10월 개정된 이 표가 2026년 현재까지 그대로 적용되고 있습니다.",
            "매매는 거래금액 전체에 해당 구간의 요율 하나를 곱합니다. 5억 원 매매라면 구간을 나눠 누진으로 더하는 것이 아니라 5억 원 전체에 0.4%를 적용해 200만 원이 상한입니다. 다만 5천만 원 미만과 5천만 원 이상 2억 원 미만 구간에는 한도액이 따로 있어, 요율을 곱한 금액이 한도액보다 크면 한도액까지만 받을 수 있습니다.",
            "월세는 보증금에 월세의 100배를 더한 환산보증금으로 거래금액을 정합니다. 이 합이 5천만 원 미만이면 월세의 70배로 다시 계산하는 특례가 적용되어 상한이 낮아집니다. 중개보수에 대한 부가가치세(10%)는 별도로 청구되는 경우가 많으므로, 실제 지출은 계산된 상한에 부가세를 더해 가늠해야 합니다."
        ],
        "how": [
            ("거래 유형 선택", "매매·교환, 전세, 월세 중 하나를 고릅니다. 전세는 보증금이 곧 거래금액이 됩니다."),
            ("거래금액 입력", "매매가나 전세보증금을 만원 단위로 넣습니다. 월세는 보증금과 월세를 나누어 입력합니다."),
            ("환산 거래금액 확인", "월세라면 보증금 + (월세×100), 5천만 원 미만이면 보증금 + (월세×70)으로 다시 계산된 금액을 확인합니다."),
            ("상한과 부가세 확인", "적용 요율과 한도액, 부가세 10%를 더한 금액을 함께 보여줍니다. 이 금액이 중개사와 협의할 수 있는 최대치입니다.")
        ],
        "formula_intro": "상한요율은 거래금액 구간에 따라 달라집니다. 아래는 주택(부속토지·분양권 포함) 기준이며, 실제 요율은 시·도 조례와 중개사무소가 게시한 요율표를 확인하세요.",
        "formula": [
            "① 거래금액: 매매는 매매가, 전세는 전세금, 월세는 보증금 + (월세 × 100). 이 합이 5천만 원 미만이면 보증금 + (월세 × 70)으로 다시 계산합니다.",
            "② 매매·교환 상한요율: 5천만 원 미만 0.6%(한도 25만 원), 5천만~2억 원 0.5%(한도 80만 원), 2억~9억 원 0.4%, 9억~12억 원 0.5%, 12억~15억 원 0.6%, 15억 원 이상 0.7%.",
            "③ 임대차 상한요율: 5천만 원 미만 0.5%(한도 20만 원), 5천만~1억 원 0.4%(한도 30만 원), 1억~6억 원 0.3%, 6억~12억 원 0.4%, 12억~15억 원 0.5%, 15억 원 이상 0.6%.",
            "④ 중개보수 상한 = 거래금액 × 상한요율. 한도액이 있는 구간은 이 값과 한도액 중 작은 금액이 상한입니다.",
            "⑤ 부가세 별도 = 상한 × 10%. 매도인·매수인(임대인·임차인)이 각각 이 범위 안에서 부담합니다."
        ],
        "cautions": [
            "상한요율은 최대치입니다. 실제 중개보수는 이 범위 안에서 협의해 정하고, 서면으로 합의한 금액이 우선합니다.",
            "5천만 원 미만과 2억 원 미만 구간은 한도액이 먼저 적용될 수 있습니다. 요율을 곱한 값과 한도액 중 작은 금액이 상한입니다.",
            "주거용 오피스텔(전용 85㎡ 이하, 전용 부엌·수세식 화장실·목욕시설 구비)은 매매 0.5%·임대차 0.4%로 요율이 다르고, 상가·토지는 0.9% 이내에서 협의합니다. 이 계산기는 주택 전용입니다.",
            "부가세는 중개사가 일반과세자인지 간이과세자인지에 따라 청구 방식이 다릅니다. 세금계산서 발행 여부를 계약 전에 확인하세요.",
            "지방자치단체 조례가 개정되면 요율이 달라질 수 있습니다. 계약 전 중개사무소에 게시된 요율표를 확인하는 것이 가장 정확합니다."
        ],
        "faq": [
            ("5억 원 아파트를 매매하면 복비 상한은 얼마인가요?", "2억 원 이상 9억 원 미만 구간의 상한요율 0.4%가 적용되어 200만 원입니다. 여기에 부가세 10%를 더하면 220만 원이 되며, 매도인과 매수인이 각각 이 금액까지 부담할 수 있습니다."),
            ("보증금 1,000만 원, 월세 50만 원이면 중개보수는 얼마인가요?", "보증금 + (월세 × 100) = 6,000만 원으로 5천만 원 이상입니다. 5천만~1억 원 구간 0.4%를 적용하면 24만 원이고, 한도액 30만 원보다 작아 24만 원이 상한입니다."),
            ("환산보증금 5천만 원 미만 특례는 어떻게 계산하나요?", "보증금 + (월세 × 100)이 5천만 원 미만이면 보증금 + (월세 × 70)으로 다시 계산합니다. 예를 들어 보증금 500만 원, 월세 30만 원이면 1차 계산은 3,500만 원으로 5천만 원 미만이라, 500만 원 + 2,100만 원 = 2,600만 원에 0.5%를 적용해 13만 원이 상한입니다."),
            ("부가세는 꼭 내야 하나요?", "개인 공인중개사가 일반과세자라면 중개보수에 부가세 10%를 별도로 청구할 수 있습니다. 면세 사업자이거나 보수에 부가세를 포함해 합의했다면 따로 내지 않습니다. 영수증과 세금계산서로 확인하세요."),
            ("전세 계약도 복비 상한이 정해져 있나요?", "있습니다. 임대차 요율표를 적용합니다. 전세 3억 원이면 1억~6억 원 구간 0.3%로 90만 원이 상한이고, 여기에 부가세 10%가 붙을 수 있습니다.")
        ],
        "related": ["rent-conversion", "acquisition-tax", "loan"],
        "ui": """
<div class="tool-box" data-tool="brokerage-fee">
  <div class="preset-bar" role="group" aria-label="거래금액 빠른 입력">
    <span class="preset-label">빠른 입력</span>
    <button type="button" class="preset" data-target="broker-price" data-value="30000" data-set-type-id="broker-type" data-set-type="sale">매매 3억</button>
    <button type="button" class="preset" data-target="broker-price" data-value="50000" data-set-type-id="broker-type" data-set-type="sale">매매 5억</button>
    <button type="button" class="preset" data-target="broker-price" data-value="80000" data-set-type-id="broker-type" data-set-type="sale">매매 8억</button>
    <button type="button" class="preset" data-target="broker-price" data-value="30000" data-set-type-id="broker-type" data-set-type="jeonse">전세 3억</button>
    <button type="button" class="preset" data-target="broker-price" data-value="60000" data-set-type-id="broker-type" data-set-type="jeonse">전세 6억</button>
  </div>
  <div class="tool-fields">
    <label class="field"><span>거래 유형</span>
      <select id="broker-type">
        <option value="sale" selected>매매·교환</option>
        <option value="jeonse">전세</option>
        <option value="monthly">월세·반전세</option>
      </select>
      <small>주택 기준 상한요율</small>
    </label>
    <label class="field" id="broker-price-field"><span>거래금액 (만원)</span><input id="broker-price" type="number" inputmode="numeric" min="0" step="100" value="50000"><small>매매가 또는 전세보증금</small></label>
    <label class="field" id="broker-deposit-field" hidden><span>보증금 (만원)</span><input id="broker-deposit" type="number" inputmode="numeric" min="0" step="100" value="1000"><small>월세 계약의 보증금</small></label>
    <label class="field" id="broker-monthly-field" hidden><span>월세 (만원)</span><input id="broker-monthly" type="number" inputmode="numeric" min="0" step="5" value="50"><small>월 차임</small></label>
    <label class="field"><span>부가세 10%</span>
      <select id="broker-vat">
        <option value="1" selected>별도로 더한다</option>
        <option value="0">더하지 않는다</option>
      </select>
      <small>일반과세 중개사 기준</small>
    </label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="brokerage-fee">중개보수 계산하기</button>
    <button type="button" class="btn btn-ghost" data-reset="brokerage-fee">초기화</button>
  </div>
  <div class="tool-result" id="brokerage-fee-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="brokerage-fee-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="brokerage-fee" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">공인중개사법 시행규칙 별표 1 · 2026년 기준 · 상한 금액</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 11. 취득세
    {
        "slug": "acquisition-tax",
        "category": "calculator",
        "emoji": "🏠",
        "title": "부동산 취득세 계산기",
        "nav": "취득세",
        "summary": "1주택·다주택 세율, 생애최초 감면, 지방교육세·농어촌특별세까지 합산해 계산합니다.",
        "meta_title": "부동산 취득세 계산기 2026 — 1주택·다주택 세율과 생애최초 감면",
        "meta_description": "2026년 지방세법 기준으로 주택 취득세를 계산합니다. 6억 이하 1%, 6~9억 누진, 9억 초과 3%, 다주택 중과, 생애최초 200만 원 감면과 지방교육세·농특세를 함께 보여줍니다.",
        "lead": "취득가액과 주택 수, 조정대상지역 여부를 넣으면 취득세와 지방교육세·농어촌특별세, 생애최초 감면까지 합산해 보여줍니다.",
        "keywords": ["취득세 계산기", "주택 취득세", "생애최초 취득세 감면", "다주택 취득세", "지방교육세 농어촌특별세"],
        "app_category": "FinanceApplication",
        "updated": "2026-12-07",
        "intro": [
            "집을 살 때 내는 취득세는 취득가액, 세대가 가진 주택 수, 조정대상지역 여부, 전용면적 네 가지에 따라 달라집니다. 1주택자는 6억 원 이하 1%, 6억 원 초과 9억 원 이하 구간은 가격에 따라 1%에서 3%로 올라가는 누진 세율, 9억 원 초과는 3%가 적용됩니다.",
            "다주택자는 조정대상지역 2주택 8%, 조정대상지역 3주택 이상과 비조정지역 4주택 이상 12%, 비조정지역 3주택 8%의 중과세율이 적용될 수 있습니다. 2025년 10월 대책과 2026년 7월 추가 지정으로 서울 25개 구와 경기 일부 지역이 다시 조정대상지역이 되었으므로, 계약 전에 국토교통부 고시로 확인해야 합니다.",
            "취득세에는 지방교육세가 함께 붙고, 전용면적 85㎡를 넘는 주택에는 농어촌특별세도 부과됩니다. 생애최초로 집을 사는 경우에는 2028년 12월 31일까지 취득세 200만 원(소형·인구감소지역은 300만 원) 한도로 감면을 받을 수 있습니다."
        ],
        "how": [
            ("취득가액 입력", "매매 계약서에 적힌 실제 취득가액을 만원 단위로 넣습니다. 공시가격이 아니라 계약 금액 기준입니다."),
            ("주택 수와 지역 선택", "이번에 사는 집을 포함한 세대 주택 수와 조정대상지역 여부를 고릅니다. 2주택 이상일 때 세율이 크게 달라집니다."),
            ("면적·생애최초 선택", "전용면적 85㎡ 초과 여부와 생애최초 감면 대상 여부를 고릅니다. 생애최초는 본인과 배우자가 주택을 소유한 적이 없어야 합니다."),
            ("총 납부액 확인", "취득세, 지방교육세, 농어촌특별세와 감면액을 더하고 뺀 최종 금액을 확인합니다.")
        ],
        "formula_intro": "주택 유상취득의 세율과 부가 세목은 다음과 같습니다. 감면은 취득세 본세에만 적용되고, 지방교육세와 농어촌특별세는 별도로 계산합니다.",
        "formula": [
            "① 1주택 세율: 6억 원 이하 1%, 6억 원 초과 9억 원 이하 (취득가액 × 2 ÷ 3억 원 − 3) × 1/100, 9억 원 초과 3%.",
            "② 다주택 세율: 조정대상지역 2주택 8%·3주택 이상 12%, 비조정지역 3주택 8%·4주택 이상 12%. 일시적 2주택 등 예외는 적용하지 않습니다.",
            "③ 지방교육세: 1~3% 세율 구간은 취득세의 10%, 8%·12% 중과 구간은 취득가액의 0.4%.",
            "④ 농어촌특별세: 전용면적 85㎡ 초과 주택에 0.2%, 8% 중과 0.6%, 12% 중과 1.0%. 생애최초 감면을 받으면 감면액의 20%를 농특세로 냅니다.",
            "⑤ 생애최초 감면: 취득가액 12억 원 이하 1주택이면 산출 취득세에서 200만 원을 공제(산출세액이 200만 원 이하면 전액 면제). 소형 비아파트·인구감소지역은 300만 원 한도."
        ],
        "cautions": [
            "이 계산기는 개인의 유상취득(매매)만 다룹니다. 상속·증여, 법인 취득, 오피스텔·토지, 분양권은 세율이 다릅니다.",
            "생애최초 감면은 본인과 배우자가 주택을 소유한 적이 없고, 본인이 거주할 목적으로 12억 원 이하 주택을 취득해야 합니다. 취득일부터 3년 안에 팔거나 증여하면 감면액을 추징합니다.",
            "조정대상지역 지정은 수시로 바뀝니다. 계약금을 낸 날이 지정 고시일 전이면 지정 전 취득으로 보는 등 예외가 있으므로 국토교통부 고시와 지자체 안내를 확인하세요.",
            "지방교육세와 농어촌특별세는 감면·추징·신고 방식에 따라 실제 고지액과 차이가 날 수 있습니다. 정확한 금액은 위택스(WETAX) 모의계산이나 관할 시·군·구에 확인하세요.",
            "취득세는 취득일부터 60일 안에 신고·납부해야 합니다. 기한을 넘기면 무신고 가산세가 붙습니다."
        ],
        "faq": [
            ("7억 원 아파트를 처음 사면 취득세는 얼마인가요?", "1주택 6~9억 구간 세율은 (7억 × 2 ÷ 3억 − 3) = 1.6667%입니다. 취득세는 약 1,167만 원, 지방교육세 117만 원이 붙어 85㎡ 이하라면 합계 약 1,283만 원입니다. 85㎡를 넘으면 농특세 140만 원이 더해집니다."),
            ("생애최초 감면은 얼마까지 받을 수 있나요?", "일반 주택은 취득세 200만 원 한도로 감면합니다. 전용 60㎡ 이하이면서 3억 원(수도권 6억 원) 이하인 연립·다세대·도시형 생활주택과 인구감소지역 주택은 300만 원까지 가능합니다. 2028년 12월 31일 취득분까지 적용됩니다."),
            ("2주택이면 무조건 8%인가요?", "아닙니다. 조정대상지역에 있는 2주택을 살 때 8%가 적용되고, 비조정지역 2주택은 1주택과 같은 1~3%입니다. 이사 때문에 일시적으로 2주택이 되는 경우 3년 안에 종전 집을 팔면 1주택으로 봅니다."),
            ("농어촌특별세는 언제 붙나요?", "전용면적 85㎡를 넘는 주택을 취득할 때 붙습니다. 기본 0.2%, 8% 중과는 0.6%, 12% 중과는 1.0%입니다. 85㎡ 이하 국민주택 규모는 비과세입니다."),
            ("지방교육세는 어떻게 계산하나요?", "1~3% 세율 구간에서는 취득세의 10%입니다. 8%·12% 중과 구간에서는 취득가액의 0.4%로 고정됩니다. 취득세와 함께 신고·납부합니다.")
        ],
        "related": ["brokerage-fee", "housing-score", "loan"],
        "ui": """
<div class="tool-box" data-tool="acquisition-tax">
  <div class="preset-bar" role="group" aria-label="취득가액 빠른 입력">
    <span class="preset-label">빠른 입력</span>
    <button type="button" class="preset" data-target="acquire-price" data-value="30000">3억</button>
    <button type="button" class="preset" data-target="acquire-price" data-value="50000">5억</button>
    <button type="button" class="preset" data-target="acquire-price" data-value="60000">6억</button>
    <button type="button" class="preset" data-target="acquire-price" data-value="70000">7억</button>
    <button type="button" class="preset" data-target="acquire-price" data-value="90000">9억</button>
    <button type="button" class="preset" data-target="acquire-price" data-value="120000">12억</button>
  </div>
  <div class="tool-fields">
    <label class="field"><span>취득가액 (만원)</span><input id="acquire-price" type="number" inputmode="numeric" min="0" step="100" value="70000"><small>매매 계약 금액</small></label>
    <label class="field"><span>취득 후 세대 주택 수</span>
      <select id="acquire-count">
        <option value="1" selected>1주택</option>
        <option value="2">2주택</option>
        <option value="3">3주택</option>
        <option value="4">4주택 이상</option>
      </select>
      <small>이번에 사는 집 포함</small>
    </label>
    <label class="field"><span>조정대상지역</span>
      <select id="acquire-regulated">
        <option value="0" selected>아니요 (그 밖의 지역)</option>
        <option value="1">예</option>
      </select>
      <small>서울 25개 구·경기 일부</small>
    </label>
    <label class="field"><span>전용면적 85㎡ 초과</span>
      <select id="acquire-area">
        <option value="0" selected>아니요 (85㎡ 이하)</option>
        <option value="1">예 (85㎡ 초과)</option>
      </select>
      <small>농어촌특별세 기준</small>
    </label>
    <label class="field"><span>생애최초 감면</span>
      <select id="acquire-first">
        <option value="0" selected>해당 없음</option>
        <option value="1">해당 (본인·배우자 무주택)</option>
      </select>
      <small>12억 원 이하 1주택</small>
    </label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="acquisition-tax">취득세 계산하기</button>
    <button type="button" class="btn btn-ghost" data-reset="acquisition-tax">초기화</button>
  </div>
  <div class="tool-result" id="acquisition-tax-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="acquisition-tax-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="acquisition-tax" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">지방세법·농어촌특별세법 기준(2026년) · 개인 유상취득 · 참고용</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 12. 청약가점
    {
        "slug": "housing-score",
        "category": "calculator",
        "emoji": "🏠",
        "title": "주택 청약가점 계산기 (84점)",
        "nav": "청약가점",
        "summary": "무주택기간·부양가족·청약통장 가입기간을 더해 84점 만점 가점을 계산하고 항목별 점수를 막대로 보여줍니다.",
        "meta_title": "주택 청약가점 계산기 — 무주택·부양가족·통장 84점 계산",
        "meta_description": "무주택기간(최대 32점), 부양가족 수(35점), 청약통장 가입기간(17점)을 합산해 민영주택 일반공급 가점 84점 만점을 계산합니다. 배우자 통장 가산점도 반영합니다.",
        "lead": "세 항목을 고르면 84점 만점 청약가점과 항목별 점수 막대를 바로 보여줍니다. 배우자 통장 가입기간 가산도 반영합니다.",
        "keywords": ["청약가점 계산기", "청약 가점 84점", "무주택기간 점수", "부양가족 점수", "청약통장 가입기간"],
        "app_category": "FinanceApplication",
        "updated": "2026-12-07",
        "intro": [
            "민영주택 일반공급에서 경쟁이 생기면 무주택기간·부양가족 수·청약통장 가입기간을 더한 가점 84점 만점으로 당첨자를 가립니다. 점수표는 「주택공급에 관한 규칙」 별표 1에 정해져 있고, 기준일은 청약하는 날이 아니라 입주자모집공고일입니다.",
            "무주택기간은 신청자가 만 30세가 되는 날부터 세는 것이 원칙입니다. 만 30세 전에 혼인했다면 혼인신고일부터 계산하고, 본인이나 배우자가 집을 가졌다가 팔았다면 그 처분일과 30세 중 늦은 날부터 다시 셉니다. 30세 미만 미혼이거나 유주택이면 이 항목은 0점입니다.",
            "부양가족은 본인을 뺀 배우자, 직계존속, 미혼자녀 가운데 같은 주민등록등본에 올라 함께 사는 사람입니다. 2026년 11월 개정으로 '같이 거주' 요건이 명시되었고, 부모님은 같은 등본에 3년 이상 계속 등재되어야 인정됩니다. 청약통장 가입기간은 최초 가입일부터 세며, 배우자 통장은 가입기간의 50%를 최대 3점까지 더할 수 있습니다."
        ],
        "how": [
            ("무주택기간 선택", "만 30세(또는 혼인신고일)부터의 무주택기간을 고릅니다. 유주택이거나 30세 미만 미혼이면 0점입니다."),
            ("부양가족 수 선택", "본인을 제외한 배우자·직계존속·미혼자녀 중 등본에 함께 있는 인원을 고릅니다."),
            ("통장 가입기간 선택", "청약통장 최초 가입일부터의 기간을 고릅니다. 배우자 가입기간 가산점(최대 3점)도 선택할 수 있습니다."),
            ("점수 확인", "세 항목 합계와 항목별 점수 막대를 확인합니다. 통장 항목은 본인과 배우자를 합쳐 17점을 넘지 않습니다.")
        ],
        "formula_intro": "가점은 세 항목의 점수를 단순히 더합니다. 아래 점수표는 민영주택 일반공급 기준입니다.",
        "formula": [
            "① 무주택기간(최대 32점): 1년 미만 2점, 1년마다 2점씩 올라 15년 이상 32점. 유주택·30세 미만 미혼은 0점.",
            "② 부양가족 수(최대 35점): 0명 5점, 1명마다 5점씩 올라 6명 이상 35점. 본인은 제외.",
            "③ 청약통장 가입기간(최대 17점): 6개월 미만 1점, 6개월~1년 2점, 이후 1년마다 1점씩 올라 15년 이상 17점.",
            "④ 배우자 가산: 배우자 가입기간의 50%를 점수표로 환산해 최대 3점까지 더하며, ③과 합쳐 17점을 넘을 수 없습니다.",
            "⑤ 총점 = ① + ② + min(17, ③ + ④)."
        ],
        "cautions": [
            "이 계산기는 민영주택 일반공급 가점입니다. 신혼부부·다자녀·신생아 특별공급과 공공임대는 다른 배점표를 씁니다.",
            "부양가족 인정 여부는 등본 등재 기간과 실제 거주 여부를 함께 봅니다. 등본만 옮겨 두고 따로 사는 가족은 인정되지 않을 수 있습니다.",
            "미성년자로 가입한 청약통장 기간은 5년까지만 인정됩니다(2024년 7월 1일부터).",
            "점수가 같으면 통장 가입기간이 긴 사람이 우선하고, 그래도 같으면 추첨합니다.",
            "입력한 점수의 책임은 신청자에게 있습니다. 청약 전 청약홈에서 자격과 점수를 다시 확인하세요."
        ],
        "faq": [
            ("청약가점 84점은 어떻게 구성되나요?", "무주택기간 32점, 부양가족 수 35점, 청약통장 가입기간 17점을 더한 점수입니다. 세 항목 모두 입주자모집공고일 현재를 기준으로 계산합니다."),
            ("30세 미만이면 무주택기간 점수는 0점인가요?", "미혼이라면 0점입니다. 다만 30세가 되기 전에 혼인했다면 혼인신고일부터 무주택기간을 세므로 점수를 받을 수 있습니다."),
            ("부모님을 부양가족으로 넣을 수 있나요?", "본인이 세대주이고, 부모님이 같은 주민등록등본에 공고일 기준 최근 3년 이상 계속 등재되어 함께 거주해야 인정됩니다. 주택을 소유한 부모님은 인정되지 않습니다."),
            ("배우자 청약통장 점수는 어떻게 더하나요?", "배우자 가입기간의 50%를 점수표에 넣어 나온 점수를 최대 3점까지 더합니다. 본인과 배우자 점수를 합쳐 17점을 넘을 수 없습니다."),
            ("가점이 낮으면 청약이 불가능한가요?", "가점제 물량에서 떨어져도 같은 단지의 추첨 물량에 자동으로 포함되는 경우가 많습니다. 다만 단지별 공고문의 가점제·추첨제 비율을 확인하세요.")
        ],
        "related": ["acquisition-tax", "brokerage-fee", "hourly-pay"],
        "ui": """
<div class="tool-box" data-tool="housing-score">
  <div class="tool-fields">
    <label class="field"><span>무주택기간</span>
      <select id="score-noown">
        <option value="0.5" selected>1년 미만 (2점)</option>
        <option value="1">1년 이상 ~ 2년 미만 (4점)</option>
        <option value="2">2년 이상 ~ 3년 미만 (6점)</option>
        <option value="3">3년 이상 ~ 4년 미만 (8점)</option>
        <option value="4">4년 이상 ~ 5년 미만 (10점)</option>
        <option value="5">5년 이상 ~ 6년 미만 (12점)</option>
        <option value="6">6년 이상 ~ 7년 미만 (14점)</option>
        <option value="7">7년 이상 ~ 8년 미만 (16점)</option>
        <option value="8">8년 이상 ~ 9년 미만 (18점)</option>
        <option value="9">9년 이상 ~ 10년 미만 (20점)</option>
        <option value="10">10년 이상 ~ 11년 미만 (22점)</option>
        <option value="11">11년 이상 ~ 12년 미만 (24점)</option>
        <option value="12">12년 이상 ~ 13년 미만 (26점)</option>
        <option value="13">13년 이상 ~ 14년 미만 (28점)</option>
        <option value="14">14년 이상 ~ 15년 미만 (30점)</option>
        <option value="15">15년 이상 (32점)</option>
        <option value="-1">유주택 또는 30세 미만 미혼 (0점)</option>
      </select>
      <small>만 30세 또는 혼인신고일부터</small>
    </label>
    <label class="field"><span>부양가족 수 (본인 제외)</span>
      <select id="score-dependents">
        <option value="0" selected>0명 (5점)</option>
        <option value="1">1명 (10점)</option>
        <option value="2">2명 (15점)</option>
        <option value="3">3명 (20점)</option>
        <option value="4">4명 (25점)</option>
        <option value="5">5명 (30점)</option>
        <option value="6">6명 이상 (35점)</option>
      </select>
      <small>등본에 함께 거주하는 가족</small>
    </label>
    <label class="field"><span>청약통장 가입기간</span>
      <select id="score-account">
        <option value="0" selected>6개월 미만 (1점)</option>
        <option value="0.5">6개월 이상 ~ 1년 미만 (2점)</option>
        <option value="1">1년 이상 ~ 2년 미만 (3점)</option>
        <option value="2">2년 이상 ~ 3년 미만 (4점)</option>
        <option value="3">3년 이상 ~ 4년 미만 (5점)</option>
        <option value="4">4년 이상 ~ 5년 미만 (6점)</option>
        <option value="5">5년 이상 ~ 6년 미만 (7점)</option>
        <option value="6">6년 이상 ~ 7년 미만 (8점)</option>
        <option value="7">7년 이상 ~ 8년 미만 (9점)</option>
        <option value="8">8년 이상 ~ 9년 미만 (10점)</option>
        <option value="9">9년 이상 ~ 10년 미만 (11점)</option>
        <option value="10">10년 이상 ~ 11년 미만 (12점)</option>
        <option value="11">11년 이상 ~ 12년 미만 (13점)</option>
        <option value="12">12년 이상 ~ 13년 미만 (14점)</option>
        <option value="13">13년 이상 ~ 14년 미만 (15점)</option>
        <option value="14">14년 이상 ~ 15년 미만 (16점)</option>
        <option value="15">15년 이상 (17점)</option>
      </select>
      <small>최초 가입일부터</small>
    </label>
    <label class="field"><span>배우자 통장 가산</span>
      <select id="score-spouse">
        <option value="0" selected>없음 (0점)</option>
        <option value="1">1년 미만 (1점)</option>
        <option value="2">1년 이상 ~ 2년 미만 (2점)</option>
        <option value="3">2년 이상 (3점)</option>
      </select>
      <small>가입기간 50% · 최대 3점</small>
    </label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="housing-score">청약가점 계산하기</button>
    <button type="button" class="btn btn-ghost" data-reset="housing-score">초기화</button>
  </div>
  <div class="tool-result" id="housing-score-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="housing-score-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="housing-score" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">주택공급에 관한 규칙 별표 1 · 민영주택 일반공급 · 84점 만점</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 13. 공휴일·연차
    {
        "slug": "holiday-leave",
        "category": "tool",
        "emoji": "📅",
        "title": "공휴일·황금연휴 캘린더 & 연차 계산기",
        "nav": "공휴일·연차",
        "summary": "2026·2027년 공휴일과 대체공휴일, 연차 쓰기 좋은 황금연휴, 근로기준법 연차 발생 일수를 한 번에 확인합니다.",
        "meta_title": "2026·2027 공휴일 달력 & 연차 계산기 — 황금연휴·대체공휴일",
        "meta_description": "2026년·2027년 공휴일과 대체공휴일 목록, 연차를 붙이면 길어지는 황금연휴, 입사일 기준 근로기준법 연차 발생 일수를 계산합니다. 노동절·제헌절 신규 공휴일 반영.",
        "lead": "2026·2027년 공휴일을 달력으로 정리하고, 입사일을 넣으면 근로기준법 기준 연차 발생 일수와 남은 연차를 계산합니다.",
        "keywords": ["2026 공휴일", "2027 공휴일", "대체공휴일", "황금연휴", "연차 계산기", "연차 발생일수"],
        "app_category": "UtilitiesApplication",
        "updated": "2026-12-07",
        "intro": [
            "2026년 공휴일은 일요일을 제외하면 22일이고, 이 가운데 대체공휴일이 4일입니다. 2026년부터 노동절(5월 1일)과 제헌절(7월 17일)이 공휴일로 새로 지정되었고, 6월 3일에는 제9회 전국동시지방선거일이 있습니다. 2027년은 설날이 일요일과 겹쳐 2월 9일이 대체공휴일이 되는 등 대체공휴일이 7일 생깁니다.",
            "대체공휴일 규칙은 공휴일마다 다릅니다. 설날·추석 연휴는 일요일과 겹칠 때만 대체공휴일이 생기고 토요일과 겹치는 것은 해당하지 않습니다. 반면 국경일(삼일절·제헌절·광복절·개천절·한글날), 노동절, 어린이날, 부처님오신날, 성탄절은 토요일이나 일요일과 겹치면 다음 첫 평일이 대체공휴일이 됩니다. 신정과 현충일은 대체공휴일이 없습니다.",
            "아래 연차 계산기는 입사일을 기준으로 근로기준법 제60조의 발생 일수를 계산합니다. 1년 미만은 1개월 개근에 1일씩 최대 11일, 1년 이상은 15일에 2년마다 1일을 더해 최대 25일입니다. 회사가 회계연도(1월 1일) 기준으로 연차를 관리하면 실제 부여 일수는 달라질 수 있습니다."
        ],
        "how": [
            ("입사일 입력", "근로계약서의 입사일을 넣습니다. 연차는 입사일 기준으로 계산합니다."),
            ("기준일 확인", "오늘 날짜를 기본으로 하며, 다른 날짜의 연차를 미리 보고 싶으면 기준일을 바꿉니다."),
            ("사용 연차 입력", "올해 이미 쓴 연차 일수를 넣으면 남은 연차를 함께 보여줍니다."),
            ("공휴일 달력 확인", "아래 달력에서 2026·2027년 공휴일과 연차를 붙이면 길어지는 구간을 확인합니다.")
        ],
        "formula_intro": "연차 발생 일수는 근로기준법 제60조를 기준으로 계산합니다. 출근율 80% 이상과 개근을 가정한 값입니다.",
        "formula": [
            "① 1년 미만: 1개월 개근마다 1일, 최대 11일.",
            "② 1년 이상: 기본 15일. 최초 1년을 초과하는 근속 2년마다 1일을 더해 최대 25일.",
            "③ 예: 3년차 16일, 5년차 17일, 10년차 19일, 21년차 이상 25일.",
            "④ 남은 연차 = 발생 연차 − 사용 연차. 회계연도 기준으로 부여하면 비례 배분되어 다를 수 있습니다.",
            "⑤ 미사용 연차는 사용자의 사용촉진 절차가 없었다면 연차수당으로 청구할 수 있습니다."
        ],
        "cautions": [
            "회사가 회계연도 기준으로 연차를 부여하면 입사일 기준 계산과 차이가 납니다. 취업규칙과 근로계약을 확인하세요.",
            "1년 미만 연차는 1개월 개근이 조건입니다. 결근·무단결석이 있으면 해당 월 연차가 발생하지 않을 수 있습니다.",
            "임시공휴일과 선거일은 정부가 따로 지정합니다. 일정이 임박하면 인사혁신처·행정안전부 공고를 확인하세요.",
            "공휴일은 관공서 기준입니다. 민간기업의 휴무일은 취업규칙·단체협약에 따라 다를 수 있습니다.",
            "5인 미만 사업장은 근로기준법 제60조 연차 규정이 적용되지 않을 수 있습니다."
        ],
        "faq": [
            ("2026년 공휴일은 며칠인가요?", "일요일을 제외하면 22일이고, 이 중 대체공휴일이 4일(3/2, 5/25, 8/17, 10/5)입니다. 2026년부터 노동절(5/1)과 제헌절(7/17)이 공휴일로 추가되었습니다."),
            ("2027년 가장 긴 연휴는 언제인가요?", "설날 연휴(2/6~2/9)와 추석 연휴(9/14~9/16)가 각각 4일과 3일입니다. 9월 13일과 17일에 연차를 쓰면 9월 11일부터 19일까지 9일을 쉴 수 있습니다."),
            ("입사 1년 미만인데 연차는 며칠인가요?", "1개월 개근마다 1일씩 최대 11일이 발생합니다. 입사 6개월이 지났고 매달 개근했다면 6일입니다."),
            ("연차는 최대 며칠까지 발생하나요?", "1년 이상 근로자는 기본 15일에 근속 2년마다 1일이 더해져 최대 25일입니다. 21년 이상 근속이면 25일입니다."),
            ("공휴일이 토요일이면 대체공휴일이 생기나요?", "공휴일 종류에 따라 다릅니다. 국경일·노동절·어린이날·부처님오신날·성탄절은 토요일과 겹쳐도 대체공휴일이 생기지만, 설날·추석 연휴는 일요일과 겹칠 때만 생깁니다.")
        ],
        "related": ["military-discharge", "dday", "graduation-credit"],
        "extra_section": holiday_section(),
        "ui": """
<div class="tool-box" data-tool="holiday-leave">
  <div class="preset-bar" role="group" aria-label="입사일 빠른 입력">
    <span class="preset-label">빠른 입력</span>
    <button type="button" class="preset" data-target="leave-hire" data-value="2026-03-02">2026년 입사</button>
    <button type="button" class="preset" data-target="leave-hire" data-value="2024-01-02">2024년 입사</button>
    <button type="button" class="preset" data-target="leave-hire" data-value="2020-01-02">2020년 입사</button>
    <button type="button" class="preset" data-target="leave-hire" data-value="2015-01-02">2015년 입사</button>
  </div>
  <div class="tool-fields">
    <label class="field"><span>입사일</span><input id="leave-hire" type="date" value="2024-01-02"><small>근로계약서 기준</small></label>
    <label class="field"><span>기준일</span><input id="leave-base" type="date" value="2026-12-07"><small>연차를 계산할 날짜</small></label>
    <label class="field"><span>사용한 연차 (일)</span><input id="leave-used" type="number" inputmode="numeric" min="0" step="0.5" value="0"><small>올해 사용분</small></label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="holiday-leave">연차 계산하기</button>
    <button type="button" class="btn btn-ghost" data-reset="holiday-leave">초기화</button>
  </div>
  <div class="tool-result" id="holiday-leave-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="holiday-leave-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="holiday-leave" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">관공서의 공휴일에 관한 규정 · 근로기준법 제60조 · 개근 가정</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 14. 전역일
    {
        "slug": "military-discharge",
        "category": "tool",
        "emoji": "🎖️",
        "title": "전역일·복무율 계산기",
        "nav": "전역일·복무율",
        "summary": "군별 복무기간으로 전역일과 D-day, 복무 진행률, 계급별 진급 예정일을 계산합니다.",
        "meta_title": "전역일 계산기 — 육군·해군·공군·해병·사회복무요원 복무율",
        "meta_description": "입대일을 넣으면 육군·해병대 18개월, 해군 20개월, 공군 21개월, 사회복무요원 21개월 기준으로 전역일·D-day·복무 진행률과 이병·일병·상병·병장 진급 예정일을 계산합니다.",
        "lead": "입대일과 군별 복무기간을 넣으면 전역일, 남은 날짜, 복무 진행률과 계급별 진급 예정일을 보여줍니다.",
        "keywords": ["전역일 계산기", "복무율", "군대 전역일", "육군 18개월", "진급 예정일", "사회복무요원 소집해제"],
        "app_category": "UtilitiesApplication",
        "updated": "2026-12-07",
        "intro": [
            "현역병 복무기간은 육군·해병대 18개월, 해군 20개월, 공군 21개월이고, 사회복무요원은 21개월입니다. 복무는 입영한 날부터 시작하며 기초군사훈련과 특기교육 기간도 복무기간에 포함됩니다. 입영 지원 후 기다린 기간은 복무기간에 들어가지 않습니다.",
            "전역일은 입영일에서 복무기간이 지난 같은 날의 전날입니다. 입영일이 복무 1일째라서 마지막 하루를 빼는 구조입니다. 예를 들어 2026년 12월 7일에 입대한 육군은 2028년 6월 6일이 전역일이고, 같은 날 입대한 공군은 2028년 9월 6일입니다.",
            "병 진급은 최저복무기간을 채우면 이뤄집니다. 육군·해병대는 이병 2개월, 일병 6개월, 상병 6개월을 채우고 남은 4개월이 병장이며, 해군은 병장 6개월, 공군은 병장 7개월입니다. 실제 진급일은 부대 인사명령과 조기진급 제도에 따라 달라질 수 있습니다."
        ],
        "how": [
            ("군별 선택", "육군·해병대, 해군, 공군, 사회복무요원 중 하나를 고릅니다."),
            ("입대일 입력", "입영통지서의 입영일을 넣습니다. 훈련소 입소일이 기준입니다."),
            ("전역일·D-day 확인", "전역일과 남은 날짜, 전체 복무기간 중 얼마나 지났는지 진행률로 보여줍니다."),
            ("진급 일정 확인", "이병·일병·상병·병장 진급 예정일을 확인합니다. 사회복무요원은 계급이 없어 소집해제일만 계산합니다.")
        ],
        "formula_intro": "전역일과 복무 진행률은 다음 방식으로 계산합니다. 실제 전역일은 소속 부대의 복무 기록이 우선입니다.",
        "formula": [
            "① 전역일 = 입영일 + 복무기간(개월) − 1일. 같은 날짜가 없는 달은 그 달 말일로 맞춥니다.",
            "② 복무 진행률 = (오늘 − 입영일) ÷ (전역일 − 입영일) × 100(%). 입대 전이면 0%, 전역 후면 100%입니다.",
            "③ 진급 예정일: 입영일 + 2개월(일병), + 8개월(상병), + 14개월(병장). 부대 인사명령에 따라 매월 1일자로 발령되는 경우가 많습니다.",
            "④ 군별 복무기간: 육군·해병대 18개월, 해군 20개월, 공군 21개월, 사회복무요원 21개월, 상근예비역 18개월.",
            "⑤ 남은 복무일 = 전역일 − 오늘. 전역일 당일은 D-Day로 0일입니다."
        ],
        "cautions": [
            "실제 전역일은 부대 복무기록과 인사명령에 따릅니다. 휴가·병가·징계로 복무기간이 늘거나 줄 수 있습니다.",
            "진급일은 최저복무기간을 채운 뒤 부대별 인사 일정에 따라 정해집니다. 특급전사 조기진급은 최대 2개월까지 앞당겨질 수 있습니다.",
            "사회복무요원은 병 계급이 없어 진급 일정을 계산하지 않습니다. 소집해제일과 복무 진행률만 확인하세요.",
            "입영일이 아닌 입대 지원일이나 훈련소 입소 전 대기 기간은 복무기간에 포함되지 않습니다.",
            "군별 복무기간은 병역법·병무청 안내에 따라 바뀔 수 있으므로 입영통지서의 기간을 기준으로 확인하세요."
        ],
        "faq": [
            ("2026년 12월 7일에 입대하면 전역일은 언제인가요?", "육군·해병대는 2028년 6월 6일, 해군은 2028년 8월 6일, 공군과 사회복무요원은 2028년 9월 6일입니다. 입영일이 복무 1일째라 마지막 날을 하루 빼고 계산합니다."),
            ("복무율은 어떻게 계산하나요?", "전체 복무기간 중 오늘까지 지난 날의 비율입니다. 입대일부터 전역일까지를 100%로 보고, (오늘 − 입대일) ÷ 전체 복무일 × 100으로 계산합니다."),
            ("진급은 언제 되나요?", "최저복무기간을 채운 뒤 부대 인사명령에 따라 이뤄집니다. 육군 기준 이병 2개월, 일병 6개월, 상병 6개월을 채우고, 통상 매월 1일자로 발령됩니다."),
            ("사회복무요원도 전역일이 있나요?", "소집해제일이 전역일에 해당합니다. 복무기간은 21개월이고, 계급 진급은 없습니다."),
            ("휴가를 다녀오면 전역일이 미뤄지나요?", "일반 휴가는 복무기간에 포함되어 전역일이 밀리지 않습니다. 다만 병가·청원휴가·징계로 복무하지 않은 기간은 복무기간에 산입되지 않을 수 있습니다.")
        ],
        "related": ["holiday-leave", "dday", "gpa"],
        "ui": """
<div class="tool-box" data-tool="military-discharge">
  <div class="preset-bar" role="group" aria-label="입대일 빠른 입력">
    <span class="preset-label">빠른 입력</span>
    <button type="button" class="preset" data-target="military-enlist" data-value="2026-12-07">2026-12-07</button>
    <button type="button" class="preset" data-target="military-enlist" data-value="2027-01-11">2027-01-11</button>
    <button type="button" class="preset" data-target="military-enlist" data-value="2027-03-08">2027-03-08</button>
    <button type="button" class="preset" data-target="military-enlist" data-value="2027-06-14">2027-06-14</button>
  </div>
  <div class="tool-fields">
    <label class="field"><span>군별</span>
      <select id="military-branch">
        <option value="army" selected>육군 (18개월)</option>
        <option value="marine">해병대 (18개월)</option>
        <option value="navy">해군 (20개월)</option>
        <option value="airforce">공군 (21개월)</option>
        <option value="social">사회복무요원 (21개월)</option>
      </select>
      <small>병무청 기준</small>
    </label>
    <label class="field"><span>입대일</span><input id="military-enlist" type="date" value="2026-12-07"><small>입영통지서 기준</small></label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="military-discharge">전역일 계산하기</button>
    <button type="button" class="btn btn-ghost" data-reset="military-discharge">초기화</button>
  </div>
  <div class="tool-result" id="military-discharge-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="military-discharge-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="military-discharge" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">병무청 복무기간 기준 · 부대 인사명령에 따라 달라질 수 있음</p>
</div>
""",
    },
    # ------------------------------------------------------------------ 15. 졸업학점
    {
        "slug": "graduation-credit",
        "category": "tool",
        "emoji": "🎓",
        "title": "졸업 필요학점·목표평점 계산기",
        "nav": "졸업학점·목표평점",
        "summary": "남은 학점과 목표 평점을 채우려면 앞으로 평균 몇 점을 받아야 하는지 계산합니다.",
        "meta_title": "졸업 필요학점·목표평점 계산기 — 남은 학점 필요 평균 학점",
        "meta_description": "졸업 기준 학점과 현재 이수 학점, 현재 평점과 목표 평점을 넣으면 남은 학점과 앞으로 받아야 할 필요 평균 평점을 4.5·4.3 만점 기준으로 계산합니다.",
        "lead": "졸업까지 남은 학점과, 목표 평점을 채우기 위해 앞으로 받아야 할 평균 평점을 계산합니다.",
        "keywords": ["졸업학점 계산기", "목표평점", "필요 학점", "대학 평점 계산", "학점 관리"],
        "app_category": "UtilitiesApplication",
        "updated": "2026-12-07",
        "intro": [
            "졸업을 앞두고 가장 자주 하는 계산이 '남은 학점을 몇 점으로 채워야 목표 평점에 닿는가'입니다. 평점은 이수한 과목의 학점과 성적을 곱해 더한 값을 총 이수학점으로 나눈 값이라, 이미 받은 성적은 바꿀 수 없고 앞으로 받을 성적만으로 전체 평균을 끌어올려야 합니다.",
            "이 계산기는 졸업 기준 학점, 현재 이수 학점, 현재 평점, 목표 평점을 입력하면 남은 학점과 필요 평균 평점을 보여줍니다. 예를 들어 130학점 중 96학점을 평점 3.8로 이수한 학생이 4.0을 목표로 하면, 남은 34학점에서 평균 4.56점을 받아야 합니다.",
            "필요 평점이 만점보다 높게 나오면 현재 목표는 달성할 수 없습니다. 재수강으로 기존 성적을 올리거나 목표를 조정해야 합니다. 계산기는 목표 평점별로 필요한 평균을 함께 보여주므로 현실적인 목표를 잡는 데 활용하세요."
        ],
        "how": [
            ("졸업 기준 학점 입력", "학교·전공별 졸업 요건 학점을 넣습니다. 교양·전공·일반선택을 합한 총학점입니다."),
            ("현재 이수 학점 입력", "지금까지 취득한 학점을 넣습니다. F 교과목은 이수 학점에 포함하지 않습니다."),
            ("평점 입력", "현재 평점과 만점 기준(4.5 또는 4.3)을 고르고, 목표 평점을 입력합니다."),
            ("필요 평점 확인", "남은 학점과 앞으로 받아야 할 평균 평점, 목표별 필요 평점 표를 확인합니다.")
        ],
        "formula_intro": "필요 평점은 가중평균의 역산으로 구합니다. 모든 과목의 학점 수가 같다고 가정한 단순 계산입니다.",
        "formula": [
            "① 남은 학점 = 졸업 기준 학점 − 현재 이수 학점.",
            "② 필요 평점 = (목표 평점 × 졸업 기준 학점 − 현재 평점 × 현재 이수 학점) ÷ 남은 학점.",
            "③ 결과가 만점을 넘으면 그 목표는 현재 남은 학점으로 달성할 수 없습니다.",
            "④ 결과가 0보다 작거나 같으면 이미 목표를 넘은 상태입니다.",
            "⑤ 학점 수가 다른 과목이 많으면 과목별 가중치를 반영해야 정확합니다."
        ],
        "cautions": [
            "모든 과목의 학점 수가 같다고 가정한 계산입니다. 3학점·2학점 과목이 섞여 있으면 실제 필요 평점과 차이가 날 수 있습니다.",
            "재수강으로 기존 성적을 대체하면 이미 이수한 학점의 평점이 바뀌므로 계산 결과가 달라집니다.",
            "P/NP 과목, 이수 학점에는 포함되지만 평점에는 들어가지 않는 과목은 별도로 빼고 계산하세요.",
            "학교마다 평점 만점과 반올림 기준이 다릅니다. 4.5 만점과 4.3 만점을 혼동하지 마세요.",
            "졸업 요건은 총학점 외에 전공·교양 최소 학점, 필수 과목이 따로 있습니다. 학사 안내를 함께 확인하세요."
        ],
        "faq": [
            ("평점 4.0을 목표로 하려면 남은 학점에서 몇 점을 받아야 하나요?", "현재 평점과 남은 학점에 따라 다릅니다. 130학점 중 96학점을 3.8로 이수했다면 남은 34학점에서 평균 4.56점이 필요해 4.5 만점으로는 달성이 어렵습니다."),
            ("4.3 만점과 4.5 만점은 어떻게 다른가요?", "학교별 환산 기준이 다릅니다. 이 계산기에서 만점 기준을 바꾸면 같은 성적도 필요 평점이 달라지므로, 소속 학교의 기준을 선택하세요."),
            ("재수강하면 계산이 어떻게 바뀌나요?", "재수강으로 기존 성적이 대체되면 현재 평점이 올라가 필요 평점이 낮아집니다. 다만 학교별로 재수강 횟수 제한과 성적 상한이 있습니다."),
            ("필요 평점이 만점보다 높게 나오면요?", "현재 남은 학점만으로는 목표를 달성할 수 없다는 뜻입니다. 재수강, 계절학기 추가 이수, 목표 조정 중에서 선택해야 합니다."),
            ("졸업 학점은 어디서 확인하나요?", "소속 학교 학사 안내의 졸업 요건과 학점이수 현황에서 확인할 수 있습니다. 전공·교양 필수 학점이 따로 있으니 함께 확인하세요.")
        ],
        "related": ["gpa", "english-score", "char-count"],
        "ui": """
<div class="tool-box" data-tool="graduation-credit">
  <div class="preset-bar" role="group" aria-label="목표 평점 빠른 입력">
    <span class="preset-label">목표 평점</span>
    <button type="button" class="preset" data-target="grad-target" data-value="3.5">3.5</button>
    <button type="button" class="preset" data-target="grad-target" data-value="4.0">4.0</button>
    <button type="button" class="preset" data-target="grad-target" data-value="4.3">4.3</button>
    <button type="button" class="preset" data-target="grad-target" data-value="4.5">4.5</button>
  </div>
  <div class="tool-fields">
    <label class="field"><span>졸업 기준 학점</span><input id="grad-need" type="number" inputmode="numeric" min="1" step="1" value="130"><small>총 이수 학점</small></label>
    <label class="field"><span>현재 이수 학점</span><input id="grad-earned" type="number" inputmode="numeric" min="0" step="1" value="96"><small>취득 학점</small></label>
    <label class="field"><span>현재 평점</span><input id="grad-current" type="number" inputmode="decimal" min="0" step="0.01" value="3.8"><small>예: 3.80</small></label>
    <label class="field"><span>평점 만점</span>
      <select id="grad-scale">
        <option value="4.5" selected>4.5 만점</option>
        <option value="4.3">4.3 만점</option>
      </select>
    </label>
    <label class="field"><span>목표 평점</span><input id="grad-target" type="number" inputmode="decimal" min="0" step="0.05" value="4.0"><small>졸업 시 목표</small></label>
  </div>
  <div class="tool-actions">
    <button type="button" class="btn btn-primary tool-run" data-run="graduation-credit">필요 평점 계산하기</button>
    <button type="button" class="btn btn-ghost" data-reset="graduation-credit">초기화</button>
  </div>
  <div class="tool-result" id="graduation-credit-result" aria-live="polite"></div>
  <div class="tool-result-actions">
    <button type="button" class="btn btn-ghost btn-sm" data-copy="graduation-credit-result" hidden>결과 복사</button>
    <span class="tool-hint" data-hint="graduation-credit" hidden>지난번 입력값을 불러왔습니다</span>
  </div>
  <p class="tool-note">학점 수가 같은 과목을 가정한 단순 계산 · 참고용</p>
</div>
""",
    },
]


def by_slug(slug: str) -> dict:
    for tool in TOOLS:
        if tool["slug"] == slug:
            return tool
    raise KeyError(slug)


def of_category(category: str) -> list[dict]:
    return [tool for tool in TOOLS if tool["category"] == category]


# --------------------------------------------------------------------------- #
# 2027-01-02 보강: 도구별 계산 예시·자주 틀리는 포인트·공식 자료
# --------------------------------------------------------------------------- #
TOOL_ENRICHMENT = {
    "salary": {
        "examples": [
            {
                "title": "예시 1 — 연봉 4,000만 원 · 부양가족 1명(본인) · 월 비과세 20만 원",
                "setup": "기본 입력값 그대로 계산한 예시입니다. 빠른 입력에서 ‘4,000만’을 누르면 같은 값이 나옵니다.",
                "steps": [
                    ("월 급여", "연봉 4,000만 원 ÷ 12 = 3,333,333원. 여기서 비과세 20만 원을 빼면 과세 대상 월 급여는 3,133,333원입니다."),
                    ("4대보험", "국민연금 148,833원(3,133,333원 × 4.75%), 건강보험 112,643원(× 3.595%), 장기요양 14,801원(건강보험료 × 13.14%), 고용보험 28,200원(× 0.9%)으로 합계 304,477원입니다."),
                    ("소득세", "근로소득공제·기본공제(1인 150만 원)·보험료 공제를 반영한 과세표준은 약 21,556,276원이고, 산출세액 1,973,441원에서 근로소득세액공제 660,000원과 표준세액공제 70,000원을 빼면 결정세액은 1,243,441원입니다."),
                    ("지방소득세 포함 월 세금", "결정세액에 지방소득세 10%를 더한 연 1,367,785원을 12로 나누면 월 소득세는 약 113,982원입니다."),
                ],
                "result": "월 예상 실수령액 2,914,874원(연 약 3,498만 원)입니다.",
            },
            {
                "title": "예시 2 — 연봉 6,000만 원 · 부양가족 2명 · 월 비과세 20만 원",
                "setup": "부양가족이 1명 늘면 기본공제가 150만 원 늘어 소득세가 줄어듭니다.",
                "steps": [
                    ("월 급여", "연봉 6,000만 원 ÷ 12 = 5,000,000원, 비과세 20만 원을 빼면 과세 대상 월 급여는 4,800,000원입니다."),
                    ("4대보험", "국민연금 228,000원, 건강보험 172,560원, 장기요양 22,674원, 고용보험 43,200원으로 합계 466,434원입니다."),
                    ("소득세", "과세표준 약 36,372,792원, 산출세액 4,195,919원에서 근로소득세액공제 660,000원과 표준세액공제 70,000원을 빼면 결정세액은 3,465,919원입니다. 지방소득세를 포함한 월 소득세는 약 317,709원입니다."),
                ],
                "result": "월 예상 실수령액 4,215,857원(연 약 5,059만 원)입니다.",
            },
        ],
        "pitfalls": [
            "연봉에 상여금·인센티브가 포함돼 있으면 계약 총액을 넣어야 합니다. 기본급만 넣으면 실제보다 실수령액이 높게 나옵니다.",
            "비과세액은 회사가 식대 등을 실제로 비과세 처리했을 때만 넣습니다. 비과세 한도를 넘는 금액은 과세 대상입니다.",
            "부양가족은 나이·소득 요건을 충족해야 기본공제 대상이 됩니다. 본인을 포함한 인원수를 고르세요.",
            "국민연금은 기준소득월액 상한(2026년 7월~2027년 6월 659만 원)이 적용되어, 월 급여가 이보다 높아도 연금 보험료가 더 늘지 않습니다.",
            "이 계산기는 의료비·교육비·월세·기부금 공제와 연말정산 결과를 반영하지 않습니다. 실제 원천징수액은 급여명세서로 확인하세요.",
        ],
        "sources": [
            ("4대사회보험 정보연계센터", "https://www.4insure.or.kr", "4대보험 요율과 기준소득월액 상한 확인"),
            ("보건복지부", "https://www.mohw.go.kr", "2026년 건강보험료율·장기요양보험료율 고시 확인"),
            ("국세청", "https://www.nts.go.kr", "근로소득 간이세액표·연말정산 공제 기준 확인"),
            ("고용노동부", "https://www.moel.go.kr", "2026년 최저임금 고시 확인"),
        ],
    },
    "savings": {
        "examples": [
            {
                "title": "예시 1 — 예금 1,000만 원 · 연 3.5% · 12개월 · 단리 · 일반과세",
                "setup": "목돈을 한 번에 맡기는 예금의 기본 계산입니다.",
                "steps": [
                    ("납입 원금", "10,000,000원입니다."),
                    ("세전 이자", "10,000,000원 × 3.5% × (12개월 ÷ 12) = 350,000원입니다."),
                    ("세금", "이자 350,000원 × 일반과세 15.4% = 53,900원, 세후 이자는 296,100원입니다."),
                ],
                "result": "만기 수령액 10,296,100원입니다. 같은 조건이 비과세라면 10,350,000원으로 53,900원 더 받습니다.",
            },
            {
                "title": "예시 2 — 적금 월 50만 원 · 연 3.5% · 12개월 · 단리 · 일반과세",
                "setup": "매달 50만 원씩 1년 동안 넣는 적금입니다.",
                "steps": [
                    ("납입 총액", "500,000원 × 12개월 = 6,000,000원입니다."),
                    ("세전 이자", "500,000원 × (3.5% ÷ 12) × 78 = 113,750원입니다. 첫 달 납입금이 12개월, 마지막 달이 1개월 이자를 받아 1+2+…+12=78개월분이 붙습니다."),
                    ("세금", "113,750원 × 15.4% ≈ 17,518원, 세후 이자는 96,233원입니다."),
                ],
                "result": "만기 수령액 6,096,232원입니다. 같은 금리라도 목돈 예금보다 이자가 적은 이유는 실제로 이자가 붙는 기간이 짧기 때문입니다.",
            },
            {
                "title": "예시 3 — 예금 1,000만 원 · 연 3.5% · 12개월 · 월 복리 · 일반과세",
                "setup": "매달 이자가 원금에 더해지는 복리 조건입니다.",
                "steps": [
                    ("세전 이자", "10,000,000원 × ((1 + 0.035 ÷ 12)^12 - 1) = 355,670원입니다."),
                    ("세금", "355,670원 × 15.4% ≈ 54,773원, 세후 이자는 300,896원입니다."),
                ],
                "result": "만기 수령액 10,300,896원으로, 단리(10,296,100원)보다 4,796원 더 많습니다. 1년 단기에는 차이가 작지만 기간이 길수록 커집니다.",
            },
        ],
        "pitfalls": [
            "예금과 적금을 바꿔 입력하면 결과가 크게 달라집니다. 목돈을 한 번에 맡기면 예금, 매달 나눠 넣으면 적금입니다.",
            "우대금리는 급여 이체·카드 사용 같은 조건을 모두 충족했을 때의 금리를 넣어야 합니다. 조건을 못 채우면 기본금리만 적용됩니다.",
            "일반과세는 이자에 15.4%(소득세 14% + 지방소득세 1.4%)가 붙습니다. 비과세·세금우대는 상품 요건이 따로 있습니다.",
            "중도해지하면 약정금리보다 낮은 중도해지금리가 적용될 수 있습니다.",
            "예금자보호 한도는 2025년 9월 1일부터 금융기관별 1인당 1억 원입니다.",
        ],
        "sources": [
            ("금융위원회", "https://www.fsc.go.kr", "예금자보호 한도 등 예금 관련 제도 확인"),
            ("예금보험공사", "https://www.kdic.or.kr", "예금자보호 대상 상품·한도 확인"),
            ("국세청", "https://www.nts.go.kr", "이자소득 원천징수(14%+지방소득세 1.4%) 안내"),
            ("한국은행", "https://www.bok.or.kr", "기준금리·시장금리 동향 확인"),
        ],
    },
    "loan": {
        "examples": [
            {
                "title": "예시 1 — 대출 3,000만 원 · 연 4.5% · 5년(60개월) · 원리금균등",
                "setup": "매달 원금과 이자를 합쳐 같은 금액을 내는 가장 흔한 상환 방식입니다.",
                "steps": [
                    ("월 납입액", "원금 3,000만 원, 월 이율 0.375%(4.5% ÷ 12)로 계산하면 매달 약 559,291원입니다."),
                    ("총 이자", "60개월 동안 내는 이자를 모두 더하면 약 3,557,435원입니다."),
                    ("총 상환액", "원금 3,000만 원 + 이자 3,557,435원 = 33,557,435원입니다."),
                ],
                "result": "월 559,291원씩 60개월 상환, 총 이자 3,557,435원입니다.",
            },
            {
                "title": "예시 2 — 같은 조건 · 원금균등",
                "setup": "매달 원금을 똑같이 나누고 남은 원금에 대한 이자를 내는 방식입니다.",
                "steps": [
                    ("첫 달 납입액", "원금 500,000원 + 첫 달 이자 112,500원 = 612,500원입니다. 이후 매달 조금씩 줄어듭니다."),
                    ("총 이자", "3,431,250원으로 원리금균등보다 126,185원 적습니다."),
                    ("총 상환액", "30,000,000 + 3,431,250 = 33,431,250원입니다."),
                ],
                "result": "첫 달 612,500원에서 시작해 매달 줄어들며, 총 이자는 3,431,250원입니다.",
            },
            {
                "title": "예시 3 — 같은 조건 · 만기일시",
                "setup": "매달 이자만 내다가 만기에 원금을 한꺼번에 갚는 방식입니다.",
                "steps": [
                    ("월 이자", "30,000,000원 × 4.5% ÷ 12 = 112,500원입니다."),
                    ("총 이자", "112,500원 × 60개월 = 6,750,000원입니다."),
                    ("총 상환액", "30,000,000 + 6,750,000 = 36,750,000원입니다."),
                ],
                "result": "매달 112,500원씩 이자만 내고, 만기에 원금 3,000만 원을 갚습니다. 총 이자는 6,750,000원으로 세 방식 중 가장 많습니다.",
            },
        ],
        "pitfalls": [
            "원리금균등·원금균등·만기일시는 월 납입액과 총 이자가 크게 다릅니다. 같은 금리라도 방식에 따라 비교해야 합니다.",
            "표시 금리가 연이율이므로 월 이율은 12로 나눠 계산합니다. 실제 상환일·이자 계산 방식에 따라 몇 원 차이가 날 수 있습니다.",
            "중도상환수수료, 보증료, 인지세, 근저당 설정비는 포함하지 않았습니다. 실제 금융비용은 대출 상품설명서를 확인하세요.",
            "변동금리 상품은 기준금리가 바뀌면 월 납입액도 달라집니다. 고정금리·변동금리 조건을 구분해 입력하세요.",
        ],
        "sources": [
            ("기금e든든 — 정책자금 대출", "https://enhuf.molit.go.kr", "전세자금·주택자금 대출 한도·금리 확인"),
            ("금융감독원 — 파인(FINE)", "https://fine.fss.or.kr", "대출 상품 금리·상환 방식 비교"),
            ("한국은행", "https://www.bok.or.kr", "기준금리 동향 확인"),
        ],
    },
    "rent-conversion": {
        "examples": [
            {
                "title": "예시 1 — 보증금 3억 원 · 기존 월세 50만 원 · 전환율 연 5.25% → 보증금을 월세로",
                "setup": "보증금 일부를 월세로 돌릴 때의 전환액을 계산합니다.",
                "steps": [
                    ("월 전환액", "300,000,000원 × 5.25% ÷ 12 = 1,312,500원입니다."),
                    ("기존 월세 포함 총 월세", "1,312,500원 + 기존 월세 500,000원 = 1,812,500원입니다."),
                    ("환산보증금", "300,000,000원 + (500,000원 × 12 ÷ 0.0525) = 414,285,714원입니다."),
                ],
                "result": "보증금 3억 원을 연 5.25%로 월세로 바꾸면 월 1,312,500원이 되고, 기존 월세 50만 원을 더하면 총 월세는 1,812,500원입니다.",
            },
            {
                "title": "예시 2 — 월세 50만 원 · 보증금 3억 원 · 전환율 연 5.25% → 월세를 보증금으로",
                "setup": "월세를 보증금으로 돌릴 때 필요한 보증금을 계산합니다.",
                "steps": [
                    ("보증금 전환액", "500,000원 × 12 ÷ 0.0525 = 114,285,714원입니다."),
                    ("기존 보증금 포함 총 보증금", "300,000,000원 + 114,285,714원 = 414,285,714원입니다."),
                ],
                "result": "월세 50만 원은 연 5.25% 기준으로 보증금 약 1억 1,429만 원에 해당합니다.",
            },
        ],
        "pitfalls": [
            "전환율이 법정 상한(기준금리 + 2%p)을 넘으면 주택임대차보호법 위반 소지가 있습니다. 2026-12-07 확인 기준 상한은 연 5.25%입니다.",
            "임대료 증액 청구의 5% 상한과 전월세 전환율 상한은 서로 다른 제도입니다.",
            "환산보증금은 보증금 + (월세 × 12 ÷ 전환율)로 계산합니다. 월세 일부를 보증금으로 돌리는 경우 실제 계약서 조건을 함께 보세요.",
            "기준금리가 바뀌면 전환율 법정 상한도 따라 바뀝니다. 계약 직전 한국은행 기준금리를 확인하세요.",
        ],
        "sources": [
            ("국가법령정보센터 — 주택임대차보호법", "https://www.law.go.kr", "전월세 전환율 상한 조항 확인"),
            ("한국은행", "https://www.bok.or.kr", "기준금리 발표 확인"),
            ("국토교통부", "https://www.molit.go.kr", "전월세 전환율 제도 안내 확인"),
        ],
    },
    "hourly-pay": {
        "examples": [
            {
                "title": "예시 1 — 시급 10,320원(2026년 최저임금) · 주 40시간 · 주휴수당 포함",
                "setup": "주 5일·하루 8시간 근무를 가정한 예시입니다.",
                "steps": [
                    ("주 기본급", "10,320원 × 40시간 = 412,800원입니다."),
                    ("주휴수당", "주휴시간 40 ÷ 5 = 8시간, 8시간 × 10,320원 = 82,560원입니다."),
                    ("주급", "412,800원 + 82,560원 = 495,360원입니다."),
                    ("월평균", "495,360원 × 4.345주 ≈ 2,152,339원, 연봉 환산은 약 2,582만 원입니다."),
                ],
                "result": "주급 495,360원, 월평균 약 2,152,339원입니다.",
            },
            {
                "title": "예시 2 — 시급 12,000원 · 주 20시간(주 5일·하루 4시간) · 주휴수당 포함",
                "setup": "단시간 근무지만 주 15시간 이상이라 주휴수당이 발생합니다.",
                "steps": [
                    ("주 기본급", "12,000원 × 20시간 = 240,000원입니다."),
                    ("주휴수당", "주휴시간 20 ÷ 5 = 4시간, 4시간 × 12,000원 = 48,000원입니다."),
                    ("주급", "240,000원 + 48,000원 = 288,000원입니다."),
                    ("월평균", "288,000원 × 4.345주 = 1,251,360원, 연봉 환산은 약 1,502만 원입니다."),
                ],
                "result": "주급 288,000원, 월평균 1,251,360원입니다.",
            },
            {
                "title": "예시 3 — 시급 12,000원 · 주 10시간 (주 15시간 미만)",
                "setup": "주 15시간 미만은 주휴수당이 발생하지 않습니다.",
                "steps": [
                    ("주 기본급", "12,000원 × 10시간 = 120,000원입니다."),
                    ("주휴수당", "주 15시간 미만이라 0원입니다."),
                    ("월평균", "120,000원 × 4.345주 = 521,400원입니다."),
                ],
                "result": "주급 120,000원, 월평균 약 521,400원입니다. 주휴수당은 0원입니다.",
            },
        ],
        "pitfalls": [
            "주휴수당은 1주 소정근로시간이 15시간 이상이어야 발생합니다. 15시간 미만은 주휴시간이 0으로 계산됩니다.",
            "주휴수당은 소정근로일을 개근했을 때 지급됩니다. 지각·조퇴·결근이 반복되면 지급되지 않을 수 있습니다.",
            "연장·야간·휴일 가산수당(각 50% 가산)은 이 계산에 포함되지 않습니다.",
            "주휴시간은 주 소정근로시간 ÷ 5로 계산합니다(예: 주 40시간 → 8시간).",
            "최저임금 10,320원(2026년)보다 낮은 시급을 입력하면 결과에 경고가 표시됩니다.",
        ],
        "sources": [
            ("고용노동부 — 최저임금", "https://www.moel.go.kr", "2026년 최저임금 시간당 10,320원 확인"),
            ("국가법령정보센터 — 근로기준법 제55조·시행령 제30조", "https://www.law.go.kr", "주휴일·주휴수당 지급 기준 확인"),
            ("최저임금위원회", "https://www.minimumwage.go.kr", "연도별 최저임금 확정 고시 확인"),
        ],
    },
    "char-count": {
        "examples": [
            {
                "title": "예시 1 — 한 문장의 글자 수·바이트 수 세기",
                "setup": "“연봉 4,000만 원의 월 실수령액은 약 291만 원입니다.”를 입력했다고 가정합니다.",
                "steps": [
                    ("공백 포함", "33자입니다. 문장부호와 숫자, 띄어쓰기를 모두 포함합니다."),
                    ("공백 제외", "26자입니다. 띄어쓰기 7개를 뺀 값입니다."),
                    ("UTF-8 바이트", "67바이트입니다. 한글은 한 글자당 3바이트, 영문·숫자·문장부호·공백은 1바이트로 계산됩니다."),
                    ("단어 수·줄 수", "단어 8개, 줄 1줄로 표시됩니다."),
                ],
                "result": "공백 포함 33자 · 공백 제외 26자 · 67바이트 · 단어 8개입니다.",
            },
            {
                "title": "예시 2 — 자기소개서 첫 문장 확인",
                "setup": "“안녕하세요. 요긴데이 글자수 세기 예시입니다.”를 입력했다고 가정합니다.",
                "steps": [
                    ("공백 포함", "25자입니다."),
                    ("공백 제외", "21자입니다."),
                    ("UTF-8 바이트", "63바이트입니다."),
                ],
                "result": "공백 포함 25자, 공백 제외 21자, 63바이트로, 1,000자 기준 진행률 2.5%가 표시됩니다.",
            },
        ],
        "pitfalls": [
            "공백 포함·공백 제외·바이트 수 중 어떤 기준을 보느냐에 따라 결과가 크게 달라집니다. 지원 기관의 기준을 먼저 확인하세요.",
            "한글은 UTF-8에서 한 글자당 3바이트, 영문·숫자·공백은 1바이트로 계산됩니다. 기관이 다른 인코딩(한글 2바이트) 기준을 쓰면 결과가 달라집니다.",
            "줄바꿈(엔터)과 띄어쓰기도 글자 수·바이트에 포함됩니다.",
            "단어 수는 공백으로 나눈 개수라 문장부호가 붙은 단어도 하나로 셉니다.",
            "입력한 글은 서버로 전송되지 않습니다. 공용 기기에서는 사용 후 입력 내용을 직접 지우는 편이 안전합니다.",
        ],
        "sources": [
            ("국립국어원 — 표준국어대사전", "https://stdict.korean.go.kr", "띄어쓰기·단어 기준 확인"),
            ("Unicode Consortium — UTF-8", "https://www.unicode.org", "UTF-8 바이트 인코딩 방식 확인"),
            ("국가법령정보센터 — 국어기본법", "https://www.law.go.kr", "공공 문서의 한글 사용 기준 확인"),
        ],
    },
    "gpa": {
        "examples": [
            {
                "title": "예시 1 — 4.5만점 4.00점을 다른 만점으로 환산",
                "setup": "4.5 만점에서 4.00점을 받은 경우입니다.",
                "steps": [
                    ("백분위 환산", "4.00 ÷ 4.5 × 100 = 88.89점입니다."),
                    ("4.3 만점", "88.89 × 4.3 ÷ 100 ≈ 3.82점입니다."),
                    ("4.0 만점", "88.89 × 4.0 ÷ 100 ≈ 3.56점입니다."),
                ],
                "result": "4.5만점 4.00점은 4.3만점 약 3.82점, 4.0만점 약 3.56점, 100점 만점 88.89점으로 환산됩니다.",
            },
            {
                "title": "예시 2 — 4.3만점 3.60점을 다른 만점으로 환산",
                "setup": "4.3 만점에서 3.60점을 받은 경우입니다.",
                "steps": [
                    ("백분위 환산", "3.60 ÷ 4.3 × 100 ≈ 83.72점입니다."),
                    ("4.5 만점", "83.72 × 4.5 ÷ 100 ≈ 3.77점입니다."),
                    ("4.0 만점", "83.72 × 4.0 ÷ 100 ≈ 3.35점입니다."),
                ],
                "result": "4.3만점 3.60점은 4.5만점 약 3.77점, 4.0만점 약 3.35점으로 환산됩니다.",
            },
        ],
        "pitfalls": [
            "이 도구는 단순 비례 환산입니다. 대학·기업이 공식 환산표를 쓰면 결과가 달라질 수 있습니다.",
            "4.3 만점과 4.5 만점은 환산 계수가 달라 같은 성적도 점수가 달라집니다.",
            "P/NP 과목, 재수강, 편입 전 학점은 환산에 포함하지 않았습니다.",
            "지원서에는 지원 기관이 요구하는 만점 기준으로 적어야 합니다.",
        ],
        "sources": [
            ("한국대학교육협의회", "https://www.kcue.or.kr", "대학 학사제도·성적 관련 자료 확인"),
            ("국가평생교육진흥원 — 학점은행제", "https://www.cb.or.kr", "학점 인정·환산 기준 확인"),
        ],
    },
    "english-score": {
        "examples": [
            {
                "title": "예시 1 — 토익 850점 비교",
                "setup": "토익 성적을 입력했다고 가정합니다.",
                "steps": [
                    ("오픽", "850점 구간은 OPIc IH에 해당합니다."),
                    ("토익스피킹", "170~180점 구간에 해당합니다."),
                ],
                "result": "토익 850점 → 오픽 IH, 토익스피킹 170~180 구간으로 표시됩니다.",
            },
            {
                "title": "예시 2 — 오픽 IM2 비교",
                "setup": "오픽 등급을 선택했다고 가정합니다.",
                "steps": [
                    ("토익", "IM2는 토익 700~749점 구간에 해당합니다."),
                    ("토익스피킹", "IM2는 토익스피킹 140~150점 구간에 해당합니다."),
                ],
                "result": "오픽 IM2 → 토익 700~749, 토익스피킹 140~150 구간으로 표시됩니다.",
            },
            {
                "title": "예시 3 — 토익스피킹 150점 비교",
                "setup": "토익스피킹 점수를 입력했다고 가정합니다.",
                "steps": [
                    ("오픽", "150점 구간은 OPIc IM3에 해당합니다."),
                    ("토익", "150점 구간은 토익 700~749점에 해당합니다."),
                ],
                "result": "토익스피킹 150점 → 오픽 IM3, 토익 700~749 구간으로 표시됩니다.",
            },
        ],
        "pitfalls": [
            "공식 환산표가 아니므로 점수를 1:1로 바꿀 수 없습니다. 채용 공고에 지정 시험이 있으면 그 기준을 우선하세요.",
            "오픽은 등급(AL~NL), 토익스피킹은 200점 만점, 토익은 990점 만점으로 평가 방식이 서로 다릅니다.",
            "같은 구간이라도 시험 버전과 응시 시기에 따라 기업의 인정 기준이 다를 수 있습니다.",
            "이 도구는 입력한 점수 이상의 첫 구간을 결과로 보여줍니다.",
        ],
        "sources": [
            ("ETS — TOEIC", "https://www.ets.org/toeic", "토익 점수 체계 확인"),
            ("오픽(OPIc) 홈페이지", "https://www.opic.or.kr", "오픽 등급 체계 확인"),
            ("ETS — TOEIC Speaking·Writing", "https://www.ets.org/toeic/speaking-writing", "토익스피킹 점수 체계 확인"),
        ],
    },
    "dday": {
        "examples": [
            {
                "title": "예시 1 — 목표일을 2027년 5월 15일로 잡은 경우",
                "setup": "D-day 숫자 자체는 오늘 날짜를 기준으로 계산되므로, 여기서는 날짜가 고정된 기념일을 예시로 듭니다.",
                "steps": [
                    ("100일째", "목표일을 1일로 세어 99일 뒤인 2027년 8월 22일(일)입니다."),
                    ("200일째", "목표일 + 199일인 2027년 11월 30일(화)입니다."),
                    ("1주년", "다음 해 같은 날짜인 2028년 5월 15일(월)입니다."),
                    ("1,000일째", "목표일 + 999일인 2030년 2월 7일(목)입니다."),
                ],
                "result": "2027년 5월 15일 기준 100일째는 2027년 8월 22일, 1주년은 2028년 5월 15일, 1,000일째는 2030년 2월 7일입니다.",
            },
            {
                "title": "예시 2 — 목표일을 2027년 2월 27일로 잡은 경우",
                "setup": "생일이나 시험일을 목표일로 넣는 상황입니다.",
                "steps": [
                    ("100일째", "목표일 + 99일인 2027년 6월 6일(일)입니다."),
                    ("1주년", "2028년 2월 27일(일)입니다."),
                    ("1,000일째", "목표일 + 999일인 2029년 11월 22일(목)입니다."),
                ],
                "result": "100일째 2027년 6월 6일, 1주년 2028년 2월 27일, 1,000일째 2029년 11월 22일로 계산됩니다.",
            },
        ],
        "pitfalls": [
            "100일째는 목표일을 1일로 세는 방식입니다(목표일 + 99일). 목표일을 0일로 세는 방식과는 하루 차이가 납니다.",
            "한국 시간 자정 기준 양력 계산입니다. 음력 기념일과 법정 기한은 별도로 확인하세요.",
            "윤년이 끼면 1주년·1,000일째 날짜가 달력상 달라질 수 있습니다. 계산기가 윤년을 반영합니다.",
            "법정 기한(예: 이의신청 기간)은 시작일 포함 여부에 따라 하루가 달라지므로 기관 안내를 따르세요.",
        ],
        "sources": [
            ("우주항공청 — 월력요항", "https://www.kasi.re.kr", "음력·양력 날짜 기준 확인"),
            ("국가법령정보센터 — 민법", "https://www.law.go.kr", "기간 계산 원칙 확인"),
        ],
    },
    "brokerage-fee": {
        "examples": [
            {
                "title": "예시 1 — 매매 6억 원 · 부가세 별도",
                "setup": "2021년 개정 상한요율이 적용되는 주택 매매입니다.",
                "steps": [
                    ("상한요율", "거래금액 6억 원은 2억~9억 원 구간이라 상한요율 0.4%가 적용됩니다."),
                    ("요율 적용액", "600,000,000원 × 0.4% = 2,400,000원입니다."),
                    ("한도액·부가세", "이 구간에는 한도액이 없습니다. 부가세 10%를 별도로 더하면 2,400,000원 + 240,000원 = 2,640,000원입니다."),
                ],
                "result": "중개보수 상한 2,400,000원, 부가세 포함 2,640,000원입니다.",
            },
            {
                "title": "예시 2 — 월세 보증금 1,000만 원 · 월세 50만 원",
                "setup": "월세는 환산보증금으로 거래금액을 구한 뒤 임대차 요율을 적용합니다.",
                "steps": [
                    ("환산 거래금액", "10,000,000원 + (500,000원 × 100) = 60,000,000원입니다. 환산액이 5천만 원 이상이므로 월세 × 100을 적용합니다."),
                    ("상한요율", "5천만~1억 원 구간이라 0.4%, 한도액은 300,000원입니다."),
                    ("요율 적용액", "60,000,000원 × 0.4% = 240,000원으로 한도 이내입니다."),
                ],
                "result": "중개보수 상한 240,000원(부가세 별도 시 264,000원)입니다.",
            },
            {
                "title": "예시 3 — 매매 4,500만 원 (한도액이 적용되는 경우)",
                "setup": "5천만 원 미만 구간은 요율보다 한도액이 먼저 걸립니다.",
                "steps": [
                    ("상한요율", "5천만 원 미만은 0.6%입니다."),
                    ("요율 적용액", "45,000,000원 × 0.6% = 270,000원입니다."),
                    ("한도액", "한도액 250,000원이 적용되어 중개보수 상한은 250,000원입니다."),
                ],
                "result": "중개보수 상한 250,000원입니다.",
            },
        ],
        "pitfalls": [
            "상한요율은 최대치이며 실제 중개보수는 이 범위 안에서 협의해 정합니다. 매도인·매수인(임대인·임차인)이 각각 부담합니다.",
            "월세는 보증금 + (월세 × 100)으로 환산하지만, 환산액이 5천만 원 미만이면 월세 × 70을 적용합니다.",
            "부가가치세 10%는 중개보수에 별도로 붙을 수 있으며, 계산기에서 ‘별도로 더한다’를 고르면 합계에 반영됩니다.",
            "지자체 조례로 상한요율을 조정할 수 있으니 계약 지역의 조례와 실제 요율표를 확인하세요.",
        ],
        "sources": [
            ("국가법령정보센터 — 공인중개사법 시행규칙 별표 1", "https://www.law.go.kr", "중개보수 상한요율·한도액 확인"),
            ("한국공인중개사협회", "https://www.kar.or.kr", "중개보수 요율 안내 확인"),
            ("국토교통부", "https://www.molit.go.kr", "부동산 중개보수 제도 개선 내용 확인"),
        ],
    },
    "acquisition-tax": {
        "examples": [
            {
                "title": "예시 1 — 1주택 · 6억 원 · 85㎡ 이하 · 생애최초 아님",
                "setup": "가장 기본적인 1주택 취득세 계산입니다.",
                "steps": [
                    ("취득세", "6억 원 이하 1% → 600,000,000원 × 1% = 6,000,000원입니다."),
                    ("지방교육세", "취득세의 10% → 600,000원입니다."),
                    ("농어촌특별세", "전용 85㎡ 이하라 비과세 0원입니다."),
                ],
                "result": "총 납부 예상액 6,600,000원입니다.",
            },
            {
                "title": "예시 2 — 1주택 · 5억 원 · 85㎡ 이하 · 생애최초 해당",
                "setup": "생애최초 주택 취득세 감면을 적용한 경우입니다.",
                "steps": [
                    ("취득세", "500,000,000원 × 1% = 5,000,000원입니다."),
                    ("생애최초 감면", "1주택·취득가액 12억 원 이하 요건을 충족해 한도 200만 원을 감면합니다. 5,000,000 - 2,000,000 = 3,000,000원입니다."),
                    ("지방교육세", "취득세의 10% → 500,000원입니다."),
                ],
                "result": "취득세 3,000,000원 + 지방교육세 500,000원 = 총 3,500,000원입니다.",
            },
            {
                "title": "예시 3 — 조정대상지역 2주택 · 10억 원 · 85㎡ 초과",
                "setup": "다주택 중과세율이 적용되는 경우입니다.",
                "steps": [
                    ("취득세", "조정대상지역 2주택 중과세율 8% → 1,000,000,000원 × 8% = 80,000,000원입니다."),
                    ("지방교육세", "중과세율일 때는 취득가액의 0.4% → 4,000,000원입니다."),
                    ("농어촌특별세", "전용 85㎡ 초과 → 취득가액의 0.6% = 6,000,000원입니다."),
                ],
                "result": "총 80,000,000 + 4,000,000 + 6,000,000 = 90,000,000원입니다.",
            },
            {
                "title": "예시 4 — 1주택 · 8억 원 (6억~9억 원 구간)",
                "setup": "6억 원 초과 9억 원 이하 구간은 거래가액에 따라 세율이 달라집니다.",
                "steps": [
                    ("세율", "(8억 원 × 2/3 ÷ 1억 원 - 3)% = 2.3333%입니다."),
                    ("취득세", "800,000,000원 × 2.3333% ≈ 18,666,400원입니다."),
                    ("지방교육세", "취득세의 10% → 1,866,640원, 농어촌특별세는 0원입니다."),
                ],
                "result": "총 납부 예상액 20,533,040원입니다.",
            },
        ],
        "pitfalls": [
            "취득세율은 주택 수와 조정대상지역 여부에 따라 크게 달라집니다. 계약 전 국토교통부 고시로 조정대상지역을 확인하세요.",
            "6억~9억 원 구간은 고정 세율이 아니라 (거래가액 × 2/3 ÷ 1억 - 3)% 산식으로 1~3% 사이에서 달라집니다.",
            "생애최초 감면은 1주택·취득가액 12억 원 이하 등 요건을 충족해야 하며, 85㎡ 초과 주택은 감면액의 20%가 농어촌특별세로 부과됩니다.",
            "지방교육세는 일반세율일 때 취득세의 10%, 중과세율(8~12%)일 때는 취득가액의 0.4%로 계산합니다.",
            "신고·납부 기한은 취득일부터 60일 이내입니다. 실제 고지액은 위택스 모의계산으로 확인하세요.",
        ],
        "sources": [
            ("국가법령정보센터 — 지방세법 제11조", "https://www.law.go.kr", "취득세 세율·중과 기준 확인"),
            ("국가법령정보센터 — 지방세특례제한법 제36조의3", "https://www.law.go.kr", "생애최초 주택 취득세 감면 확인"),
            ("위택스", "https://www.wetax.go.kr", "취득세 모의계산·지자체 고지 확인"),
            ("국토교통부", "https://www.molit.go.kr", "조정대상지역 지정 현황 확인"),
        ],
    },
    "housing-score": {
        "examples": [
            {
                "title": "예시 1 — 무주택 5년 · 부양가족 2명 · 청약통장 8년 · 배우자 가입 2년",
                "setup": "사회초년생이 청약통장을 꾸준히 모은 경우입니다.",
                "steps": [
                    ("무주택기간", "5년 이상~6년 미만 → 12점입니다."),
                    ("부양가족 수", "2명 → 15점입니다(0명 5점에서 1명마다 5점)."),
                    ("청약통장", "8년 이상~9년 미만 → 10점, 배우자 가입 2년 이상 → 2점을 더해 12점입니다(상한 17점)."),
                ],
                "result": "12 + 15 + 12 = 39점 / 84점입니다.",
            },
            {
                "title": "예시 2 — 무주택 15년 · 부양가족 4명 · 청약통장 15년 · 배우자 없음",
                "setup": "무주택기간과 통장 가입기간이 모두 만점인 경우입니다.",
                "steps": [
                    ("무주택기간", "15년 이상 → 32점(만점)입니다."),
                    ("부양가족 수", "4명 → 25점입니다."),
                    ("청약통장", "15년 이상 → 17점(만점)입니다."),
                ],
                "result": "32 + 25 + 17 = 74점 / 84점입니다.",
            },
            {
                "title": "예시 3 — 유주택 또는 30세 미만 미혼 · 부양가족 0명 · 통장 6개월 미만",
                "setup": "청약가점의 최소 구성 예시입니다.",
                "steps": [
                    ("무주택기간", "유주택 또는 30세 미만 미혼 → 0점입니다."),
                    ("부양가족 수", "0명 → 5점입니다."),
                    ("청약통장", "6개월 미만 → 1점입니다."),
                ],
                "result": "0 + 5 + 1 = 6점 / 84점입니다.",
            },
        ],
        "pitfalls": [
            "무주택기간은 만 30세(미혼) 또는 혼인신고일부터 계산합니다. 30세 미만 미혼이거나 유주택이면 0점입니다.",
            "부양가족은 본인을 제외하고 0명이면 5점, 1명마다 5점이 늘어 최대 35점(6명 이상)입니다.",
            "청약통장 가입기간 점수는 배우자 가입기간을 합산하되 17점이 상한입니다.",
            "점수는 입주자모집공고일 기준으로 산정되며, 부양가족 인정 여부는 등본 등재 기간과 실제 거주를 함께 봅니다.",
            "청약가점은 민영주택 일반공급 기준입니다. 특별공급·공공주택은 기준이 다릅니다.",
        ],
        "sources": [
            ("청약홈", "https://www.applyhome.co.kr", "청약가점 계산·산정 기준 확인"),
            ("국가법령정보센터 — 주택공급에 관한 규칙", "https://www.law.go.kr", "청약가점 항목·배점 확인"),
            ("국토교통부", "https://www.molit.go.kr", "주택청약 제도 안내 확인"),
        ],
    },
    "holiday-leave": {
        "examples": [
            {
                "title": "예시 1 — 입사 2024-01-02 · 기준일 2026-12-07 · 사용 0일",
                "setup": "도구의 기본 입력값 그대로 계산한 예시입니다.",
                "steps": [
                    ("근속기간", "2024-01-02부터 2026-12-07까지 35개월(2년 11개월)입니다."),
                    ("발생 연차", "1년 이상 근로자는 기본 15일입니다."),
                    ("남은 연차", "발생 15일 - 사용 0일 = 15일입니다."),
                    ("다음 공휴일", "기준일 다음 공휴일은 2026-12-25 성탄절(D-18)입니다."),
                ],
                "result": "발생 연차 15일, 남은 연차 15일입니다.",
            },
            {
                "title": "예시 2 — 입사 2019-03-01 · 기준일 2026-12-07 · 사용 5일",
                "setup": "근속이 길어 가산 연차가 붙는 경우입니다.",
                "steps": [
                    ("근속기간", "7년 9개월(7년차)입니다."),
                    ("발생 연차", "기본 15일 + 근속 2년마다 1일 → 7년차 18일입니다."),
                    ("남은 연차", "18일 - 사용 5일 = 13일입니다."),
                ],
                "result": "발생 연차 18일, 남은 연차 13일입니다.",
            },
            {
                "title": "예시 3 — 입사 2026-03-01 · 기준일 2026-12-07 · 사용 2일",
                "setup": "1년 미만 근로자의 연차 계산입니다.",
                "steps": [
                    ("근속기간", "9개월입니다."),
                    ("발생 연차", "1개월 개근 시 1일 → 9일입니다(최대 11일)."),
                    ("남은 연차", "9일 - 사용 2일 = 7일입니다."),
                ],
                "result": "발생 연차 9일, 남은 연차 7일입니다.",
            },
        ],
        "pitfalls": [
            "1년 미만 근로자는 1개월 개근 시 1일(최대 11일), 1년 이상은 기본 15일에 근속 2년마다 1일이 더해집니다(최대 25일).",
            "회사가 회계연도(1월 1일) 기준으로 연차를 관리하면 입사일 기준 계산과 일수가 달라집니다.",
            "5인 미만 사업장은 근로기준법 연차 규정 적용이 다를 수 있습니다.",
            "공휴일은 관공서의 공휴일 기준이며, 임시공휴일과 선거일은 정부가 따로 정합니다.",
            "개근과 출근율 80% 이상을 가정한 값입니다. 결근·휴직 기간은 반영되지 않습니다.",
        ],
        "sources": [
            ("국가법령정보센터 — 근로기준법 제60조", "https://www.law.go.kr", "연차 유급휴가 발생 기준 확인"),
            ("국가법령정보센터 — 관공서의 공휴일에 관한 규정", "https://www.law.go.kr", "공휴일·대체공휴일 기준 확인"),
            ("우주항공청 — 월력요항", "https://www.kasi.re.kr", "2026·2027년 공휴일·음력 확인"),
            ("고용노동부", "https://www.moel.go.kr", "연차유급휴가 제도 안내 확인"),
        ],
    },
    "military-discharge": {
        "examples": [
            {
                "title": "예시 1 — 육군(18개월) · 입대일 2026-12-07",
                "setup": "도구의 기본 입력값 그대로 계산한 예시입니다.",
                "steps": [
                    ("전역일", "입대일에서 18개월이 지난 같은 날(2028-06-07)의 전날인 2028-06-06입니다."),
                    ("전체 복무일", "548일입니다."),
                    ("진급 예정일", "일병 2027-02-07, 상병 2027-08-07, 병장 2028-02-07입니다."),
                    ("진행률", "2027-01-02 기준 복무 진행률 4.9%, 남은 날짜 521일(D-521)입니다."),
                ],
                "result": "전역일 2028년 6월 6일(화), 전체 복무일 548일입니다.",
            },
            {
                "title": "예시 2 — 해군(20개월) · 입대일 2026-03-02",
                "setup": "해군은 육군보다 2개월 긴 20개월을 복무합니다.",
                "steps": [
                    ("전역일", "2026-03-02에서 20개월 뒤 같은 날의 전날인 2027-11-01입니다."),
                    ("전체 복무일", "610일입니다."),
                    ("진행률", "2027-01-02 기준 복무 진행률 50.3%, 남은 날짜 303일(D-303)입니다."),
                ],
                "result": "전역일 2027년 11월 1일(월), 전체 복무일 610일입니다.",
            },
            {
                "title": "예시 3 — 공군(21개월) · 입대일 2026-03-02",
                "setup": "공군·사회복무요원은 21개월을 복무합니다.",
                "steps": [
                    ("전역일", "2026-03-02에서 21개월 뒤 같은 날의 전날인 2027-12-01입니다."),
                    ("전체 복무일", "640일입니다."),
                    ("진행률", "2027-01-02 기준 복무 진행률 48.0%, 남은 날짜 333일(D-333)입니다."),
                ],
                "result": "전역일 2027년 12월 1일(수), 전체 복무일 640일입니다.",
            },
        ],
        "pitfalls": [
            "전역일은 입대일에서 복무기간이 지난 같은 날의 전날입니다. 예를 들어 육군 18개월이면 입대일로부터 18개월 뒤 같은 날의 하루 전입니다.",
            "입대일은 입영통지서의 입영일을 기준으로 넣어야 합니다. 실제 전역일·진급일은 부대 복무기록과 인사명령에 따라 달라질 수 있습니다.",
            "복무기간은 병역법상 기준(육군·해병대 18개월, 해군 20개월, 공군 21개월, 사회복무요원 21개월)이며, 군별·병과별로 다를 수 있습니다.",
            "복무 진행률은 입대일부터 오늘까지 지난 날짜로 계산합니다. 날짜가 바뀌면 진행률도 조금씩 달라집니다.",
            "사회복무요원은 병 계급이 없어 소집해제일과 진행률만 표시합니다.",
        ],
        "sources": [
            ("병무청 — 병역이행 안내", "https://www.mma.go.kr", "군별 복무기간 확인"),
            ("병무청 — 사회복무 안내", "https://www.mma.go.kr", "사회복무요원 복무기간·소집해제 확인"),
            ("국가법령정보센터 — 병역법", "https://www.law.go.kr", "복무기간 기준 확인"),
        ],
    },
    "graduation-credit": {
        "examples": [
            {
                "title": "예시 1 — 졸업 130학점 · 이수 110학점 · 현재 평점 4.00/4.5 · 목표 4.00",
                "setup": "남은 20학점에서 목표 평점을 지키는 경우입니다.",
                "steps": [
                    ("남은 학점", "130 - 110 = 20학점입니다."),
                    ("필요 평점", "(4.00 × 130 - 4.00 × 110) ÷ 20 = 4.00점입니다."),
                    ("최대 달성 가능", "(4.5 × 20 + 4.00 × 110) ÷ 130 ≈ 4.08점입니다."),
                ],
                "result": "남은 20학점에서 평균 4.00점을 받으면 목표 4.00을 지킬 수 있습니다.",
            },
            {
                "title": "예시 2 — 졸업 130학점 · 이수 110학점 · 현재 평점 4.00/4.5 · 목표 3.50",
                "setup": "현재 평점이 목표보다 높아 여유가 있는 경우입니다.",
                "steps": [
                    ("남은 학점", "20학점입니다."),
                    ("필요 평점", "(3.50 × 130 - 4.00 × 110) ÷ 20 = (455 - 440) ÷ 20 = 0.75점입니다."),
                ],
                "result": "남은 학점 평균 0.75점 이상이면 목표 3.50을 달성합니다. 이미 달성에 가까운 상태입니다.",
            },
            {
                "title": "예시 3 — 졸업 130학점 · 이수 96학점 · 현재 평점 3.80/4.5 · 목표 4.00",
                "setup": "남은 학점이 많아 목표 달성이 어려운 경우입니다.",
                "steps": [
                    ("남은 학점", "130 - 96 = 34학점입니다."),
                    ("필요 평점", "(4.00 × 130 - 3.80 × 96) ÷ 34 = (520 - 364.8) ÷ 34 ≈ 4.56점입니다."),
                    ("판정", "만점 4.5점보다 높아 현재 남은 학점만으로는 달성할 수 없습니다. 최대 달성 가능 평점은 3.98점입니다."),
                ],
                "result": "필요 평점 4.56점으로 달성 불가로 표시됩니다. 재수강이나 목표 조정이 필요합니다.",
            },
        ],
        "pitfalls": [
            "모든 과목의 학점 수가 같다고 가정한 계산입니다. 학점이 큰 과목의 성적이 평균에 더 크게 반영됩니다.",
            "P/NP 과목과 재수강 과목은 별도로 반영해야 합니다. 재수강 성적은 학교 규정에 따라 계산 방식이 다릅니다.",
            "학교마다 졸업 필요학점·전공학점·교양학점 요건이 다르므로 학과 졸업 요건표를 함께 확인하세요.",
            "편입·복수전공 학점은 인정 범위가 학교마다 달라 그대로 합산하면 실제와 달라질 수 있습니다.",
        ],
        "sources": [
            ("한국대학교육협의회", "https://www.kcue.or.kr", "대학 학사제도 관련 자료 확인"),
            ("국가평생교육진흥원 — 학점은행제", "https://www.cb.or.kr", "학점 인정 기준 확인"),
            ("교육부", "https://www.moe.go.kr", "대학 학사제도 안내 확인"),
        ],
    },
}

for _tool in TOOLS:
    extra = TOOL_ENRICHMENT.get(_tool["slug"])
    if extra:
        _tool.update(extra)
        _tool["updated"] = "2027-01-02"
