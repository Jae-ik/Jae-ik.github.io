# -*- coding: utf-8 -*-
"""계산기·실용 툴 9종의 본문과 입력 UI 정의.

각 항목은 build.py가 그대로 페이지에 렌더링한다. UI 문자열은 우리가 작성한
신뢰할 수 있는 마크업이며, 사용자 입력은 tools.js에서 숫자로만 처리한다.
"""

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
]


def by_slug(slug: str) -> dict:
    for tool in TOOLS:
        if tool["slug"] == slug:
            return tool
    raise KeyError(slug)


def of_category(category: str) -> list[dict]:
    return [tool for tool in TOOLS if tool["category"] == category]
