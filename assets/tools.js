/* 데일리 레이더 — 계산기·실용 툴 동작
   모든 계산은 브라우저에서만 이뤄지며 입력값을 서버로 보내지 않습니다. */
(function () {
  "use strict";

  function $(id) {
    return document.getElementById(id);
  }

  function num(id) {
    var el = $(id);
    if (!el) return 0;
    var value = parseFloat(String(el.value).replace(/,/g, ""));
    return isFinite(value) ? value : 0;
  }

  function intVal(id) {
    return Math.round(num(id));
  }

  function won(value) {
    if (!isFinite(value)) return "0원";
    return Math.round(value).toLocaleString("ko-KR") + "원";
  }

  function manwon(value) {
    return (value / 10000).toLocaleString("ko-KR", { maximumFractionDigits: 1 }) + "만 원";
  }

  function pct(value) {
    return (Math.round(value * 100) / 100).toFixed(2) + "%";
  }

  function esc(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function hero(label, value, sub) {
    return (
      '<dl class="result-hero"><dt>' +
      esc(label) +
      "</dt><dd>" +
      esc(value) +
      (sub ? '<span class="sub">' + esc(sub) + "</span>" : "") +
      "</dd></dl>"
    );
  }

  function stat(label, value, minus) {
    return (
      '<div class="result-stat"><dt>' +
      esc(label) +
      '</dt><dd' +
      (minus ? ' class="is-minus"' : "") +
      ">" +
      esc(value) +
      "</dd></div>"
    );
  }

  function grid(items) {
    return '<div class="result-grid">' + items.join("") + "</div>";
  }

  function table(headers, rows, numericFrom) {
    var head =
      "<thead><tr>" +
      headers
        .map(function (h) {
          return "<th scope=\"col\">" + esc(h) + "</th>";
        })
        .join("") +
      "</tr></thead>";
    var body =
      "<tbody>" +
      rows
        .map(function (row) {
          return (
            "<tr>" +
            row
              .map(function (cell, index) {
                var cls = numericFrom !== undefined && index >= numericFrom ? ' class="num"' : "";
                return "<td" + cls + ">" + cell + "</td>";
              })
              .join("") +
            "</tr>"
          );
        })
        .join("") +
      "</tbody>";
    return '<div class="table-scroll"><table class="result-table">' + head + body + "</table></div>";
  }

  /* ================================================================ 공통 UI */
  var INPUT_KEY = "daily-radar-tool-inputs";
  var RECENT_KEY = "daily-radar-recent-tools";
  var RECENT_MAX = 6;
  var BAR_COLORS = ["var(--seg-1)", "var(--seg-2)", "var(--seg-3)", "var(--seg-2)"];
  var saveTimer = null;
  var pendingSave = null;
  var toastTimer = null;

  function readJSON(key, fallback) {
    try {
      var raw = window.localStorage.getItem(key);
      if (!raw) return fallback;
      var parsed = JSON.parse(raw);
      return parsed || fallback;
    } catch (err) {
      return fallback;
    }
  }

  function writeJSON(key, value) {
    try {
      window.localStorage.setItem(key, JSON.stringify(value));
    } catch (err) {
      /* 저장 공간이 막혀도 계산은 그대로 동작한다 */
    }
  }

  /* 구성 비율 막대: [{ label, value, color }] */
  function bar(segments) {
    var total = segments.reduce(function (sum, seg) {
      return sum + Math.max(0, seg.value);
    }, 0);
    if (!(total > 0)) return "";
    var parts = [];
    var legend = [];
    segments.forEach(function (seg, index) {
      var color = seg.color || BAR_COLORS[index % BAR_COLORS.length];
      var share = Math.max(0, seg.value) / total;
      if (share > 0) {
        parts.push('<span style="width:' + (share * 100).toFixed(2) + "%;background:" + color + '"></span>');
      }
      legend.push(
        '<span><i style="background:' + color + '"></i>' + esc(seg.label) + " " + pct(share * 100) + "</span>"
      );
    });
    var label = segments
      .map(function (seg) {
        return seg.label + " " + Math.round((Math.max(0, seg.value) / total) * 100) + "%";
      })
      .join(", ");
    return (
      '<div class="split-bar" role="img" aria-label="' +
      esc(label) +
      '">' +
      parts.join("") +
      "</div>" +
      '<div class="split-legend">' +
      legend.join("") +
      "</div>"
    );
  }

  function toast(message) {
    var el = document.getElementById("dr-toast");
    if (!el) {
      el = document.createElement("div");
      el.id = "dr-toast";
      el.className = "toast";
      el.setAttribute("role", "status");
      el.setAttribute("aria-live", "polite");
      document.body.appendChild(el);
    }
    el.textContent = message;
    el.classList.add("is-visible");
    if (toastTimer) window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () {
      el.classList.remove("is-visible");
    }, 2200);
  }

  function plainText(node) {
    if (!node) return "";
    var text = node.innerText || node.textContent || "";
    return text
      .replace(/\u00a0/g, " ")
      .replace(/[ \t]+\n/g, "\n")
      .replace(/\n{3,}/g, "\n\n")
      .trim();
  }

  function copyText(text, done) {
    function fallback() {
      var area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "readonly");
      area.style.position = "fixed";
      area.style.top = "-1000px";
      document.body.appendChild(area);
      var ok = false;
      try {
        area.select();
        ok = document.execCommand("copy");
      } catch (err) {
        ok = false;
      }
      document.body.removeChild(area);
      done(ok);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(
        function () {
          done(true);
        },
        fallback
      );
    } else {
      fallback();
    }
  }

  function copyResult(targetId) {
    var text = plainText($(targetId));
    if (!text) {
      toast("복사할 결과가 없습니다");
      return;
    }
    var title = document.querySelector("h1");
    var body = [
      "[데일리 레이더] " + (title ? title.textContent.trim() : "계산 결과"),
      "",
      text,
      "",
      "출처: " + location.href
    ].join("\n");
    copyText(body, function (ok) {
      toast(ok ? "복사되었습니다" : "복사하지 못했습니다. 결과를 선택해 직접 복사해 주세요");
    });
  }

  function syncResultActions(box) {
    var buttons = box.querySelectorAll("[data-copy]");
    Array.prototype.forEach.call(buttons, function (button) {
      var node = $(button.getAttribute("data-copy"));
      button.hidden = !node || !plainText(node);
    });
  }

  function syncPresetStates() {
    var buttons = document.querySelectorAll("[data-target][data-value]");
    Array.prototype.forEach.call(buttons, function (button) {
      var el = $(button.getAttribute("data-target"));
      var active = el && String(el.value) === button.getAttribute("data-value");
      button.setAttribute("aria-pressed", active ? "true" : "false");
    });
  }

  function fire(el) {
    try {
      el.dispatchEvent(new Event("input", { bubbles: true }));
      el.dispatchEvent(new Event("change", { bubbles: true }));
    } catch (err) {
      /* 이벤트를 못 보내도 값은 반영되어 있다 */
    }
  }

  function fieldValue(el) {
    return el.type === "checkbox" ? (el.checked ? "1" : "0") : el.value;
  }

  function saveInputs(tool, ids) {
    var all = readJSON(INPUT_KEY, {});
    var record = {};
    ids.forEach(function (id) {
      var el = $(id);
      if (el) record[id] = fieldValue(el);
    });
    all[tool] = record;
    writeJSON(INPUT_KEY, all);
  }

  function scheduleSave(tool, ids) {
    pendingSave = { tool: tool, ids: ids };
    if (saveTimer) window.clearTimeout(saveTimer);
    saveTimer = window.setTimeout(function () {
      saveTimer = null;
      if (pendingSave) saveInputs(pendingSave.tool, pendingSave.ids);
    }, 400);
  }

  function restoreInputs(tool, ids) {
    var record = readJSON(INPUT_KEY, {})[tool];
    if (!record) return false;
    var restored = false;
    ids.forEach(function (id) {
      var el = $(id);
      if (!el || !Object.prototype.hasOwnProperty.call(record, id)) return;
      if (el.type === "checkbox") el.checked = record[id] === "1";
      else el.value = record[id];
      restored = true;
    });
    return restored;
  }

  function recordRecent(slug) {
    var list = readJSON(RECENT_KEY, []);
    list = list.filter(function (item) {
      return item && item.slug !== slug;
    });
    list.unshift({ slug: slug, visited: new Date().toISOString() });
    writeJSON(RECENT_KEY, list.slice(0, RECENT_MAX));
  }

  /* ================================================================ 연봉 */
  function calcSalary() {
    var out = $("salary-result");
    if (!out) return;
    var annual = num("salary-annual") * 10000;
    var deps = Math.max(1, intVal("salary-dependents"));
    var nontaxMonthly = num("salary-nontax") * 10000;
    var monthlyGross = annual / 12;

    if (annual <= 0) {
      out.innerHTML = '<div class="empty-state"><strong>연봉을 입력해 주세요.</strong>만원 단위로 입력하면 바로 계산됩니다.</div>';
      return;
    }

    var monthlyTaxable = Math.max(0, monthlyGross - nontaxMonthly);
    var pensionBase = Math.min(monthlyTaxable, 6590000);
    var pension = Math.floor(pensionBase * 0.0475);
    var health = Math.floor(monthlyTaxable * 0.03595);
    var ltc = Math.floor(health * 0.1314);
    var employment = Math.floor(monthlyTaxable * 0.009);
    var insurance = pension + health + ltc + employment;

    var grossAnnual = monthlyTaxable * 12;
    var deduction;
    if (grossAnnual <= 5000000) deduction = grossAnnual * 0.7;
    else if (grossAnnual <= 15000000) deduction = 3500000 + (grossAnnual - 5000000) * 0.4;
    else if (grossAnnual <= 45000000) deduction = 7500000 + (grossAnnual - 15000000) * 0.15;
    else if (grossAnnual <= 100000000) deduction = 12000000 + (grossAnnual - 45000000) * 0.05;
    else deduction = 14750000 + (grossAnnual - 100000000) * 0.02;

    var incomeAmount = Math.max(0, grossAnnual - deduction);
    var basic = 1500000 * deps;
    var pensionAnnual = pension * 12;
    var healthAnnual = (health + ltc + employment) * 12;
    var taxBase = Math.max(0, incomeAmount - basic - pensionAnnual - healthAnnual);

    var computed;
    if (taxBase <= 14000000) computed = taxBase * 0.06;
    else if (taxBase <= 50000000) computed = 840000 + (taxBase - 14000000) * 0.15;
    else if (taxBase <= 88000000) computed = 6240000 + (taxBase - 50000000) * 0.24;
    else if (taxBase <= 150000000) computed = 15360000 + (taxBase - 88000000) * 0.35;
    else if (taxBase <= 300000000) computed = 37060000 + (taxBase - 150000000) * 0.38;
    else if (taxBase <= 500000000) computed = 94060000 + (taxBase - 300000000) * 0.4;
    else if (taxBase <= 1000000000) computed = 174060000 + (taxBase - 500000000) * 0.42;
    else computed = 384060000 + (taxBase - 1000000000) * 0.45;

    var credit = computed <= 1300000 ? computed * 0.55 : 715000 + (computed - 1300000) * 0.3;
    var cap = grossAnnual <= 33000000 ? 740000 : grossAnnual <= 70000000 ? 660000 : grossAnnual <= 120000000 ? 500000 : 200000;
    credit = Math.min(credit, cap, computed);
    var determined = Math.max(0, computed - credit - 70000);
    var localTax = determined * 0.1;
    var annualIncomeTax = determined + localTax;
    var monthlyIncomeTax = annualIncomeTax / 12;
    var net = monthlyGross - insurance - monthlyIncomeTax;
    var totalDeduction = insurance + monthlyIncomeTax;

    out.innerHTML =
      hero("월 예상 실수령액", won(net), "연 약 " + won(net * 12) + " · 세전 월급 " + won(monthlyGross)) +
      grid([
        stat("월 급여 (세전)", won(monthlyGross)),
        stat("4대보험", won(insurance), true),
        stat("소득세 + 지방소득세", won(monthlyIncomeTax), true),
        stat("월 공제 합계", won(totalDeduction), true)
      ]) +
      bar([
        { label: "실수령", value: net, color: "var(--seg-1)" },
        { label: "4대보험", value: insurance, color: "var(--seg-2)" },
        { label: "세금", value: monthlyIncomeTax, color: "var(--seg-3)" }
      ]) +
      table(
        ["항목", "월 금액", "연 금액"],
        [
          ["국민연금 (4.75%)", won(pension), won(pension * 12)],
          ["건강보험 (3.595%)", won(health), won(health * 12)],
          ["장기요양 (건강보험료의 13.14%)", won(ltc), won(ltc * 12)],
          ["고용보험 (0.9%)", won(employment), won(employment * 12)],
          ["소득세", won(determined / 12), won(determined)],
          ["지방소득세 (10%)", won(localTax / 12), won(localTax)],
          ["<strong>공제 합계</strong>", "<strong>" + won(totalDeduction) + "</strong>", "<strong>" + won(totalDeduction * 12) + "</strong>"]
        ],
        1
      ) +
      '<p class="result-note-line">2026년 4대보험 요율과 단순화한 근로소득세 공식을 적용한 참고값입니다. 부양가족 ' +
      deps +
      "명, 월 비과세 " +
      manwon(nontaxMonthly) +
      " 기준. 상여·수당·연말정산에 따라 실제 금액은 달라집니다.</p>";
  }

  /* ================================================================ 예금·적금 */
  function calcSavings() {
    var out = $("savings-result");
    if (!out) return;
    var mode = $("savings-mode").value;
    var amount = num("savings-amount") * 10000;
    var rate = num("savings-rate") / 100;
    var months = Math.max(1, intVal("savings-months"));
    var interestType = $("savings-interest").value;
    var taxRate = num("savings-tax") / 100;
    var monthlyRate = rate / 12;

    if (amount <= 0) {
      out.innerHTML = '<div class="empty-state"><strong>금액을 입력해 주세요.</strong>예금은 원금, 적금은 월 납입액을 넣습니다.</div>';
      return;
    }

    var principal;
    var interest;
    if (mode === "deposit") {
      principal = amount;
      interest =
        interestType === "simple"
          ? principal * rate * (months / 12)
          : principal * (Math.pow(1 + monthlyRate, months) - 1);
    } else {
      principal = amount * months;
      if (interestType === "simple") {
        interest = amount * monthlyRate * ((months * (months + 1)) / 2);
      } else {
        var total = 0;
        for (var k = 1; k <= months; k += 1) {
          total += amount * Math.pow(1 + monthlyRate, months - k + 1);
        }
        interest = total - principal;
      }
    }

    var tax = interest * taxRate;
    var afterTax = interest - tax;
    var maturity = principal + afterTax;
    var generalTax = interest * 0.154;
    var generalAfter = interest - generalTax;

    var label = mode === "deposit" ? "예금" : "적금";
    out.innerHTML =
      hero("세후 만기 수령액", won(maturity), label + " · " + months + "개월 · " + (interestType === "simple" ? "단리" : "월 복리")) +
      grid([
        stat("납입 " + (mode === "deposit" ? "원금" : "총액"), won(principal)),
        stat("세전 이자", won(interest)),
        stat("이자소득세", won(tax), true),
        stat("세후 이자", won(afterTax))
      ]) +
      bar([
        { label: "납입 " + (mode === "deposit" ? "원금" : "총액"), value: principal, color: "var(--seg-1)" },
        { label: "세후 이자", value: afterTax, color: "var(--seg-2)" },
        { label: "이자소득세", value: tax, color: "var(--seg-3)" }
      ]) +
      table(
        ["구분", "금액"],
        [
          ["세전 이자", won(interest)],
          ["적용 세율", pct(taxRate * 100)],
          ["세금", won(tax)],
          ["세후 이자", won(afterTax)],
          ["<strong>만기 수령액</strong>", "<strong>" + won(maturity) + "</strong>"]
        ],
        1
      ) +
      table(
        ["과세 방식", "세후 이자", "만기 수령액"],
        [
          ["일반과세 15.4%", won(generalAfter), won(principal + generalAfter)],
          ["비과세 0%", won(interest), won(principal + interest)],
          ["차이", won(interest - generalAfter), won(interest - generalAfter)]
        ],
        1
      ) +
      '<p class="result-note-line">이자는 월 단위로 계산했으며, 실제 상품의 우대금리·중도해지 조건·이자 지급 방식에 따라 달라질 수 있습니다.</p>';
  }

  /* ================================================================ 대출 */
  function calcLoan() {
    var out = $("loan-result");
    if (!out) return;
    var principal = num("loan-amount") * 10000;
    var rate = num("loan-rate") / 100;
    var years = Math.max(1, intVal("loan-years"));
    var method = $("loan-method").value;
    var n = years * 12;
    var r = rate / 12;

    if (principal <= 0) {
      out.innerHTML = '<div class="empty-state"><strong>대출금액을 입력해 주세요.</strong>만원 단위로 입력합니다.</div>';
      return;
    }

    var payment;
    if (method === "equal-payment") {
      payment = r === 0 ? principal / n : (principal * r) / (1 - Math.pow(1 + r, -n));
    } else if (method === "equal-principal") {
      payment = principal / n + principal * r;
    } else {
      payment = principal * r;
    }

    var remaining = principal;
    var totalInterest = 0;
    var yearly = [];
    var yearInterest = 0;
    var yearPrincipal = 0;
    var fixedPrincipal = principal / n;

    for (var m = 1; m <= n; m += 1) {
      var interestPart = remaining * r;
      var principalPart;
      if (method === "equal-payment") {
        principalPart = payment - interestPart;
        if (m === n) principalPart = remaining;
      } else if (method === "equal-principal") {
        principalPart = m === n ? remaining : fixedPrincipal;
      } else {
        principalPart = m === n ? remaining : 0;
      }
      remaining = Math.max(0, remaining - principalPart);
      totalInterest += interestPart;
      yearInterest += interestPart;
      yearPrincipal += principalPart;
      if (m % 12 === 0 || m === n) {
        yearly.push([Math.ceil(m / 12) + "년차", won(yearPrincipal), won(yearInterest), won(remaining)]);
        yearInterest = 0;
        yearPrincipal = 0;
      }
    }

    var totalPayment = principal + totalInterest;
    var methodLabel =
      method === "equal-payment" ? "원리금균등" : method === "equal-principal" ? "원금균등" : "만기일시";
    var firstLabel = method === "equal-principal" ? "첫 달 납입액" : method === "bullet" ? "월 이자" : "월 납입액";

    out.innerHTML =
      hero(firstLabel, won(payment), methodLabel + " · " + years + "년 · 연 " + pct(rate * 100)) +
      grid([
        stat("총 이자", won(totalInterest), true),
        stat("총 상환액", won(totalPayment)),
        stat("원금", won(principal)),
        stat("총 이자 비율", pct((totalInterest / principal) * 100))
      ]) +
      bar([
        { label: "원금", value: principal, color: "var(--seg-1)" },
        { label: "총 이자", value: totalInterest, color: "var(--seg-3)" }
      ]) +
      table(["연차", "원금 상환", "이자", "남은 원금"], yearly, 1) +
      '<p class="result-note-line">' +
      (method === "equal-principal"
        ? "원금균등은 매달 원금을 같게 나누므로 납입액이 조금씩 줄어듭니다. 표의 첫 달 납입액이 가장 큽니다."
        : method === "bullet"
        ? "만기일시는 매달 이자만 내고 만기에 원금을 한꺼번에 갚는 방식입니다."
        : "원리금균등은 매달 같은 금액을 내며, 초반에는 이자 비중이 큽니다.") +
      " 중도상환수수료·보증료·인지세는 포함하지 않았습니다.</p>";
  }

  /* ================================================================ 전월세 */
  function calcRent() {
    var out = $("rent-result");
    if (!out) return;
    var direction = $("rent-direction").value;
    var deposit = num("rent-deposit") * 10000;
    var monthly = num("rent-monthly") * 10000;
    var rate = num("rent-rate") / 100;

    if (!(deposit > 0) || !(monthly >= 0) || !(rate > 0)) {
      out.innerHTML = '<div class="empty-state"><strong>보증금과 전환율을 확인해 주세요.</strong>월세는 0원이어도 계산됩니다.</div>';
      return;
    }

    var legalMax = 5.25;
    var converted;
    var extra;
    var mainLabel;
    var mainValue;
    if (direction === "deposit-to-rent") {
      converted = (deposit * rate) / 12;
      extra = monthly + converted;
      mainLabel = "보증금을 월세로 전환한 금액";
      mainValue = "월 " + won(converted);
    } else {
      converted = (monthly * 12) / rate;
      extra = deposit + converted;
      mainLabel = "월세를 보증금으로 전환한 금액";
      mainValue = won(converted);
    }

    var hwanSan = deposit + (monthly * 12) / rate;
    var warning =
      rate * 100 > legalMax + 0.0001
        ? '<p class="result-note-line" style="color:var(--danger)">입력한 전환율 ' +
          pct(rate * 100) +
          "은 2026년 12월 7일 기준 법정 상한 " +
          pct(legalMax) +
          "을 넘습니다. 주택임대차보호법상 상한을 확인하세요.</p>"
        : "";

    out.innerHTML =
      hero(mainLabel, mainValue, "적용 전환율 연 " + pct(rate * 100)) +
      grid([
        stat("법정 전환율 상한", pct(legalMax)),
        stat(direction === "deposit-to-rent" ? "기존 월세 포함 총 월세" : "기존 보증금 포함 총 보증금", direction === "deposit-to-rent" ? won(extra) : won(extra)),
        stat("환산보증금", won(hwanSan)),
        stat("기준금리", "연 3.25%")
      ]) +
      bar([
        { label: "보증금", value: deposit, color: "var(--seg-1)" },
        { label: "연간 월세 (월세×12)", value: monthly * 12, color: "var(--seg-2)" }
      ]) +
      table(
        ["계산 항목", "값"],
        [
          [direction === "deposit-to-rent" ? "전환 대상 보증금" : "전환 대상 월세", direction === "deposit-to-rent" ? won(deposit) : won(monthly) + " / 월"],
          ["적용 전환율", pct(rate * 100)],
          [direction === "deposit-to-rent" ? "월 전환액" : "보증금 전환액", won(converted)],
          ["환산보증금 (보증금 + 월세×12÷전환율)", won(hwanSan)]
        ],
        1
      ) +
      warning +
      '<p class="result-note-line">법정 상한 = 한국은행 기준금리 3.25% + 주택임대차보호법 시행령상 2%p = 5.25%(2026-12-07 기준). 임대료 증액 청구의 5% 상한과는 다른 제도입니다.</p>';
  }

  /* ================================================================ 시급·주휴 */
  function calcHourly() {
    var out = $("hourly-result");
    if (!out) return;
    var wage = num("hourly-wage");
    var hours = num("hourly-hours");
    var includeHoliday = $("hourly-holiday").checked;

    if (wage <= 0 || hours <= 0) {
      out.innerHTML = '<div class="empty-state"><strong>시급과 근로시간을 입력해 주세요.</strong>주 15시간 이상이면 주휴수당이 발생합니다.</div>';
      return;
    }

    var base = wage * hours;
    var holidayHours = hours >= 15 ? hours / 5 : 0;
    var holidayPay = holidayHours * wage;
    var weekly = base + (includeHoliday ? holidayPay : 0);
    var monthly = weekly * 4.345;
    var annual = monthly * 12;
    var minimum = 10320;
    var below = wage < minimum;

    out.innerHTML =
      hero("월 예상 급여", won(monthly), "주급 " + won(weekly) + " × 4.345주") +
      grid([
        stat("주급", won(weekly)),
        stat("주휴수당", won(includeHoliday ? holidayPay : 0)),
        stat("연봉 환산", won(annual)),
        stat("주 소정근로", hours + "시간")
      ]) +
      bar([
        { label: "기본급 (주)", value: base, color: "var(--seg-1)" },
        { label: "주휴수당", value: includeHoliday ? holidayPay : 0, color: "var(--seg-2)" }
      ]) +
      table(
        ["항목", "계산", "금액"],
        [
          ["기본급 (주)", wage.toLocaleString("ko-KR") + "원 × " + hours + "시간", won(base)],
          ["주휴시간", hours >= 15 ? hours + " ÷ 5 = " + holidayHours.toFixed(1) + "시간" : "주 15시간 미만 (없음)", holidayHours.toFixed(1) + "시간"],
          ["주휴수당", holidayHours.toFixed(1) + "시간 × " + wage.toLocaleString("ko-KR") + "원", won(includeHoliday ? holidayPay : 0)],
          ["<strong>주급 합계</strong>", "", "<strong>" + won(weekly) + "</strong>"],
          ["월평균 (4.345주)", won(weekly) + " × 4.345", won(monthly)],
          ["연봉 환산", won(monthly) + " × 12", won(annual)]
        ],
        2
      ) +
      (below
        ? '<p class="result-note-line" style="color:var(--danger)">입력한 시급이 2026년 최저임금 10,320원보다 낮습니다. 최저임금법 위반 여부를 확인하세요.</p>'
        : "") +
      '<p class="result-note-line">2026년 최저임금 10,320원 기준. 주휴수당은 주 15시간 이상·소정근로일 개근 시 발생하며, 5인 이상 사업장에 근로기준법이 적용됩니다. 연장·야간·휴일 가산수당은 포함하지 않았습니다.</p>';
  }

  /* ================================================================ 글자수 */
  function calcChar() {
    var textarea = $("char-text");
    var stats = $("char-stats");
    if (!textarea || !stats) return;
    var text = textarea.value;
    var chars = Array.from(text).length;
    var noSpace = Array.from(text.replace(/\s/g, "")).length;
    var bytes;
    try {
      bytes = new TextEncoder().encode(text).length;
    } catch (err) {
      bytes = unescape(encodeURIComponent(text)).length;
    }
    var words = text.trim() ? text.trim().split(/\s+/).filter(Boolean).length : 0;
    var lines = text ? text.split(/\n/).length : 0;
    var minutes = noSpace / 500;
    var readTime = minutes < 1 ? "1분 미만" : Math.round(minutes) + "분";

    stats.innerHTML = [
      stat("공백 포함", chars.toLocaleString("ko-KR") + "자"),
      stat("공백 제외", noSpace.toLocaleString("ko-KR") + "자"),
      stat("UTF-8 바이트", bytes.toLocaleString("ko-KR") + "B"),
      stat("단어 수", words.toLocaleString("ko-KR") + "개"),
      stat("줄 수", lines.toLocaleString("ko-KR") + "줄"),
      stat("예상 읽기 시간", readTime)
    ].join("");

    var bar = $("char-progress-bar");
    var label = $("char-progress-label");
    var wrap = document.querySelector(".progress");
    var percent = Math.min(100, (chars / 1000) * 100);
    if (bar) bar.style.width = percent + "%";
    if (label) label.textContent = chars.toLocaleString("ko-KR") + " / 1,000자";
    if (wrap) wrap.classList.toggle("is-over", chars > 1000);
  }

  /* ================================================================ 학점 */
  function calcGpa() {
    var out = $("gpa-result");
    if (!out) return;
    var scale = num("gpa-scale");
    var score = num("gpa-score");
    if (scale <= 0) return;
    if (score < 0 || score > scale) {
      out.innerHTML = '<div class="empty-state"><strong>학점을 확인해 주세요.</strong>' + scale + "점 만점 기준으로 0~" + scale + " 사이 값을 입력합니다.</div>";
      return;
    }
    var percentage = (score / scale) * 100;
    var g45 = (percentage / 100) * 4.5;
    var g43 = (percentage / 100) * 4.3;
    var g40 = (percentage / 100) * 4.0;

    out.innerHTML =
      hero("백분위 환산", percentage.toFixed(2) + "점", "입력 " + score + " / " + scale + " 만점") +
      grid([
        stat("4.5 만점", g45.toFixed(2)),
        stat("4.3 만점", g43.toFixed(2)),
        stat("4.0 만점", g40.toFixed(2)),
        stat("100점 만점", percentage.toFixed(1))
      ]) +
      table(
        ["기준", "환산 학점"],
        [
          ["4.5 만점", g45.toFixed(2)],
          ["4.3 만점", g43.toFixed(2)],
          ["4.0 만점", g40.toFixed(2)],
          ["100점 만점", percentage.toFixed(2)]
        ],
        1
      ) +
      '<p class="result-note-line">단순 비례 환산입니다. 대학·기업별 공식 환산표에 따라 결과가 달라질 수 있으니 지원 기관의 기준을 우선하세요.</p>';
  }

  /* ================================================================ 어학 */
  var TOEIC_TO_OPIC = [
    [950, "AL"], [900, "AL~IH"], [850, "IH"], [800, "IH~IM3"], [750, "IM3"],
    [700, "IM3~IM2"], [650, "IM2"], [600, "IM2~IM1"], [550, "IM1"], [500, "IM1~IL"],
    [450, "IL"], [400, "IL~NH"], [350, "NH"], [300, "NH~NM"], [250, "NM"], [0, "NL"]
  ];
  var TOEIC_TO_TS = [
    [950, "190~200"], [900, "180~190"], [850, "170~180"], [800, "160~170"],
    [750, "150~160"], [700, "140~150"], [650, "130~140"], [600, "120~130"],
    [550, "110~120"], [500, "100~110"], [450, "90~100"], [400, "80~90"],
    [350, "70~80"], [300, "60~70"], [0, "0~60"]
  ];
  var OPIC_TO_TOEIC = {
    AL: "900~990", IH: "800~899", IM3: "750~799", IM2: "700~749",
    IM1: "650~699", IL: "550~649", NH: "450~549", NM: "350~449", NL: "0~349"
  };
  var OPIC_TO_TS = {
    AL: "180~200", IH: "160~180", IM3: "150~160", IM2: "140~150",
    IM1: "130~140", IL: "110~130", NH: "90~110", NM: "70~90", NL: "0~70"
  };
  var TS_TO_TOEIC = [
    [190, "900~990"], [180, "850~899"], [170, "800~849"], [160, "750~799"],
    [150, "700~749"], [140, "650~699"], [130, "600~649"], [120, "550~599"],
    [110, "500~549"], [100, "450~499"], [90, "400~449"], [80, "350~399"],
    [70, "300~349"], [60, "250~299"], [0, "0~249"]
  ];
  var TS_TO_OPIC = [
    [190, "AL"], [180, "AL~IH"], [170, "IH"], [160, "IH~IM3"], [150, "IM3"],
    [140, "IM3~IM2"], [130, "IM2"], [120, "IM2~IM1"], [110, "IM1"],
    [100, "IM1~IL"], [90, "IL"], [80, "IL~NH"], [70, "NH"], [60, "NH~NM"], [0, "NM~NL"]
  ];

  function rangeLookup(table, value) {
    for (var i = 0; i < table.length; i += 1) {
      if (value >= table[i][0]) return table[i][1];
    }
    return "-";
  }

  function syncEnglishFields() {
    var test = $("eng-test");
    if (!test) return;
    var value = test.value;
    var scoreField = $("eng-score-field");
    var levelField = $("eng-level-field");
    var score = $("eng-score");
    if (value === "opic") {
      if (scoreField) scoreField.hidden = true;
      if (levelField) levelField.hidden = false;
    } else {
      if (scoreField) scoreField.hidden = false;
      if (levelField) levelField.hidden = true;
      if (score) {
        var maxValue = value === "ts" ? 200 : 990;
        score.max = String(maxValue);
        score.step = value === "ts" ? "1" : "5";
        if (num("eng-score") > maxValue) score.value = String(maxValue);
      }
    }
  }

  function calcEnglish() {
    var out = $("eng-result");
    if (!out) return;
    var test = $("eng-test").value;
    var rows = [];
    var heroLabel = "";
    var heroValue = "";
    var sub = "";

    if (test === "toeic") {
      var toeic = Math.max(0, Math.min(990, num("eng-score")));
      var opic = rangeLookup(TOEIC_TO_OPIC, toeic);
      var ts = rangeLookup(TOEIC_TO_TS, toeic);
      heroLabel = "토익 " + toeic + "점 비교";
      heroValue = "오픽 " + opic;
      sub = "토익스피킹 " + ts + " 구간";
      rows = [["토익 (TOEIC)", toeic + "점", "입력값"], ["오픽 (OPIc)", opic, "참고 구간"], ["토익스피킹", ts, "참고 구간"]];
    } else if (test === "opic") {
      var level = $("eng-level").value;
      heroLabel = "오픽 " + level + " 비교";
      heroValue = "토익 " + (OPIC_TO_TOEIC[level] || "-");
      sub = "토익스피킹 " + (OPIC_TO_TS[level] || "-") + " 구간";
      rows = [["오픽 (OPIc)", level, "입력값"], ["토익 (TOEIC)", OPIC_TO_TOEIC[level] || "-", "참고 구간"], ["토익스피킹", OPIC_TO_TS[level] || "-", "참고 구간"]];
    } else {
      var tsScore = Math.max(0, Math.min(200, num("eng-score")));
      var toeicRange = rangeLookup(TS_TO_TOEIC, tsScore);
      var opicRange = rangeLookup(TS_TO_OPIC, tsScore);
      heroLabel = "토익스피킹 " + tsScore + "점 비교";
      heroValue = "오픽 " + opicRange;
      sub = "토익 " + toeicRange + " 구간";
      rows = [["토익스피킹", tsScore + "점", "입력값"], ["오픽 (OPIc)", opicRange, "참고 구간"], ["토익 (TOEIC)", toeicRange, "참고 구간"]];
    }

    out.innerHTML =
      hero(heroLabel, heroValue, sub) +
      table(["시험", "비교 결과", "구분"], rows) +
      '<p class="result-note-line">공식 환산표가 아닙니다. 시험별 평가 방식이 달라 점수를 1:1로 바꿀 수 없으며, 채용 공고에 특정 시험 기준이 있으면 그 기준을 우선하세요.</p>';
  }

  /* ================================================================ D-day */
  function startOfDay(date) {
    return new Date(date.getFullYear(), date.getMonth(), date.getDate());
  }

  function fmtDate(date) {
    var weekdays = ["일", "월", "화", "수", "목", "금", "토"];
    return date.getFullYear() + "년 " + (date.getMonth() + 1) + "월 " + date.getDate() + "일 (" + weekdays[date.getDay()] + ")";
  }

  function addDays(date, days) {
    var copy = new Date(date.getFullYear(), date.getMonth(), date.getDate());
    copy.setDate(copy.getDate() + days);
    return copy;
  }

  function calcDday() {
    var out = $("dday-result");
    if (!out) return;
    var input = $("dday-date");
    if (!input || !input.value) {
      out.innerHTML = '<div class="empty-state"><strong>목표일을 선택해 주세요.</strong>D-day와 기념일 날짜를 계산합니다.</div>';
      return;
    }
    var parts = input.value.split("-").map(Number);
    var target = new Date(parts[0], parts[1] - 1, parts[2]);
    var today = startOfDay(new Date());
    var diff = Math.round((target - today) / 86400000);
    var name = ($("dday-name") && $("dday-name").value.trim()) || "목표일";
    var ddayText = diff > 0 ? "D-" + diff : diff === 0 ? "D-Day" : "D+" + Math.abs(diff);

    var firstAnniversary = new Date(target.getFullYear() + 1, target.getMonth(), target.getDate());
    if (target.getMonth() === 1 && target.getDate() === 29) {
      firstAnniversary = new Date(target.getFullYear() + 1, 2, 1);
    }

    out.innerHTML =
      hero(name + " " + ddayText, diff > 0 ? diff.toLocaleString("ko-KR") + "일 남음" : diff === 0 ? "오늘이 목표일입니다" : Math.abs(diff).toLocaleString("ko-KR") + "일 지났습니다", fmtDate(target)) +
      grid([
        stat("목표일 요일", ["일", "월", "화", "수", "목", "금", "토"][target.getDay()] + "요일"),
        stat("100일째", fmtDate(addDays(target, 99)).replace(/\(.*\)/, "").trim()),
        stat("1주년", fmtDate(firstAnniversary).replace(/\(.*\)/, "").trim()),
        stat("1,000일째", fmtDate(addDays(target, 999)).replace(/\(.*\)/, "").trim())
      ]) +
      table(
        ["기념일", "날짜"],
        [
          ["100일째", fmtDate(addDays(target, 99))],
          ["200일째", fmtDate(addDays(target, 199))],
          ["300일째", fmtDate(addDays(target, 299))],
          ["1주년", fmtDate(firstAnniversary)],
          ["1,000일째", fmtDate(addDays(target, 999))]
        ]
      ) +
      '<p class="result-note-line">한국 시간 자정 기준, 양력 계산입니다. 100일은 목표일을 1일로 세는 방식입니다. 음력 기념일과 법정 기한은 별도로 확인하세요.</p>';
  }

  /* ================================================================ 중개보수 */
  var FEE_SALE = [
    [0, 50000000, 0.006, 250000],
    [50000000, 200000000, 0.005, 800000],
    [200000000, 900000000, 0.004, 0],
    [900000000, 1200000000, 0.005, 0],
    [1200000000, 1500000000, 0.006, 0],
    [1500000000, Infinity, 0.007, 0]
  ];
  var FEE_RENT = [
    [0, 50000000, 0.005, 200000],
    [50000000, 100000000, 0.004, 300000],
    [100000000, 600000000, 0.003, 0],
    [600000000, 1200000000, 0.004, 0],
    [1200000000, 1500000000, 0.005, 0],
    [1500000000, Infinity, 0.006, 0]
  ];

  function feeBracket(type, amount) {
    var table = type === "sale" ? FEE_SALE : FEE_RENT;
    for (var i = 0; i < table.length; i += 1) {
      if (amount >= table[i][0] && amount < table[i][1]) {
        return { rate: table[i][2], cap: table[i][3] };
      }
    }
    return { rate: 0.007, cap: 0 };
  }

  function syncBrokerFields() {
    var type = $("broker-type");
    if (!type) return;
    var monthly = type.value === "monthly";
    var priceField = $("broker-price-field");
    var depositField = $("broker-deposit-field");
    var monthlyField = $("broker-monthly-field");
    if (priceField) priceField.hidden = monthly;
    if (depositField) depositField.hidden = !monthly;
    if (monthlyField) monthlyField.hidden = !monthly;
  }

  function calcBrokerage() {
    var out = $("brokerage-fee-result");
    if (!out) return;
    var type = $("broker-type").value;
    var amount = 0;
    var conversion = "";
    var typeLabel = "매매·교환";
    if (type === "monthly") {
      var deposit = num("broker-deposit") * 10000;
      var monthly = num("broker-monthly") * 10000;
      amount = deposit + monthly * 100;
      conversion = "보증금 + (월세 × 100)";
      if (amount < 50000000) {
        amount = deposit + monthly * 70;
        conversion = "환산액 5천만 원 미만 → 보증금 + (월세 × 70)";
      }
      typeLabel = "월세";
    } else {
      amount = num("broker-price") * 10000;
      typeLabel = type === "jeonse" ? "전세" : "매매·교환";
    }

    if (amount <= 0) {
      out.innerHTML =
        '<div class="empty-state"><strong>거래금액을 입력해 주세요.</strong>만원 단위로 입력하면 법정 상한요율로 계산합니다.</div>';
      return;
    }

    var bracket = feeBracket(type === "sale" ? "sale" : "rent", amount);
    var byRate = amount * bracket.rate;
    var fee = bracket.cap > 0 ? Math.min(byRate, bracket.cap) : byRate;
    var limited = bracket.cap > 0 && byRate > bracket.cap;
    var vat = $("broker-vat").value === "1" ? fee * 0.1 : 0;
    var total = fee + vat;

    out.innerHTML =
      hero("중개보수 상한", won(fee), typeLabel + " · 상한요율 " + pct(bracket.rate * 100)) +
      grid([
        stat("환산 거래금액", won(amount)),
        stat("상한요율", pct(bracket.rate * 100)),
        stat("한도액", bracket.cap > 0 ? won(bracket.cap) : "없음"),
        stat("부가세 10%", won(vat))
      ]) +
      bar([
        { label: "중개보수", value: fee, color: "var(--seg-1)" },
        { label: "부가세", value: vat, color: "var(--seg-3)" }
      ]) +
      table(
        ["항목", "금액"],
        [
          ["거래금액" + (conversion ? " (" + conversion + ")" : ""), won(amount)],
          ["상한요율", pct(bracket.rate * 100)],
          ["요율 적용액", won(byRate)],
          ["한도액", bracket.cap > 0 ? won(bracket.cap) : "없음"],
          ["<strong>중개보수 상한</strong>", "<strong>" + won(fee) + "</strong>"],
          ["부가세 10%", won(vat)],
          ["<strong>부가세 포함 합계</strong>", "<strong>" + won(total) + "</strong>"]
        ],
        1
      ) +
      '<p class="result-note-line">' +
      (limited ? "한도액이 적용되어 요율을 곱한 금액보다 낮습니다. " : "") +
      "상한요율은 법정 최대치이며 실제 중개보수는 이 범위 안에서 협의해 정합니다. 매도인·매수인(임대인·임차인)이 각각 부담하는 금액입니다.</p>";
  }

  /* ================================================================ 취득세 */
  function baseAcquireRate(price) {
    if (price <= 600000000) return 0.01;
    if (price <= 900000000) {
      var point = Math.round((price / 100000000) * 2 / 3 * 10000 - 30000) / 10000;
      return point / 100;
    }
    return 0.03;
  }

  function calcAcquisition() {
    var out = $("acquisition-tax-result");
    if (!out) return;
    var price = num("acquire-price") * 10000;
    var count = intVal("acquire-count");
    var regulated = $("acquire-regulated").value === "1";
    var over85 = $("acquire-area").value === "1";
    var first = $("acquire-first").value === "1";

    if (price <= 0) {
      out.innerHTML =
        '<div class="empty-state"><strong>취득가액을 입력해 주세요.</strong>매매 계약 금액을 만원 단위로 입력합니다.</div>';
      return;
    }

    var rate = baseAcquireRate(price);
    var rateLabel = "1주택 기본세율";
    if (count === 2 && regulated) {
      rate = 0.08;
      rateLabel = "조정대상지역 2주택 중과";
    } else if (count === 3) {
      rate = regulated ? 0.12 : 0.08;
      rateLabel = regulated ? "조정대상지역 3주택 중과" : "비조정지역 3주택 중과";
    } else if (count >= 4) {
      rate = 0.12;
      rateLabel = "4주택 이상 중과";
    } else if (count === 2) {
      rateLabel = "비조정지역 2주택 (1주택과 동일)";
    }

    var heavy = rate >= 0.08;
    var tax = Math.round(price * rate);
    var edu = heavy ? Math.round(price * 0.004) : Math.round(tax * 0.1);
    var farmRate = rate >= 0.12 ? 0.01 : heavy ? 0.006 : 0.002;
    var farm = over85 ? Math.round(price * farmRate) : 0;

    var eligible = first && count === 1 && price <= 1200000000;
    var discount = eligible ? Math.min(2000000, tax) : 0;
    if (eligible && over85 && discount > 0) {
      farm = Math.round(discount * 0.2);
    }
    var total = tax - discount + edu + farm;
    var notes = [];
    if (first && !eligible) {
      notes.push("생애최초 감면 요건(1주택·취득가액 12억 원 이하)을 충족하지 않아 감면을 적용하지 않았습니다.");
    }
    if (eligible && over85) {
      notes.push("85㎡ 초과 주택에 생애최초 감면을 받으면 감면액의 20%가 농어촌특별세로 부과됩니다.");
    }
    notes.push("감면은 취득세 본세에만 적용했습니다. 실제 고지액은 위택스 모의계산으로 확인하세요.");

    out.innerHTML =
      hero("총 납부 예상액", won(total), rateLabel + " · 취득세율 " + pct(rate * 100)) +
      grid([
        stat("취득세", won(tax)),
        stat("지방교육세", won(edu)),
        stat("농어촌특별세", over85 ? won(farm) : "비과세"),
        stat("생애최초 감면", discount > 0 ? won(discount) : "해당 없음", discount > 0)
      ]) +
      bar([
        { label: "취득세", value: Math.max(0, tax - discount), color: "var(--seg-1)" },
        { label: "지방교육세", value: edu, color: "var(--seg-2)" },
        { label: "농특세", value: farm, color: "var(--seg-3)" }
      ]) +
      table(
        ["항목", "금액", "비고"],
        [
          ["취득가액", won(price), "유상취득(매매)"],
          ["적용 세율", pct(rate * 100), rateLabel],
          ["취득세", won(tax), "표준세율 기준"],
          ["지방교육세", won(edu), heavy ? "취득가액의 0.4%" : "취득세의 10%"],
          ["농어촌특별세", over85 ? won(farm) : "0원", over85 ? "전용 85㎡ 초과" : "85㎡ 이하 비과세"],
          ["생애최초 감면", discount > 0 ? "-" + won(discount) : "0원", eligible ? "200만 원 한도" : "요건 미충족"],
          ["<strong>합계</strong>", "<strong>" + won(total) + "</strong>", "신고·납부는 60일 이내"]
        ],
        1
      ) +
      '<p class="result-note-line">' +
      notes.join(" ") +
      "</p>";
  }

  /* ================================================================ 청약가점 */
  function noownPoints(value) {
    if (value < 0) return 0;
    if (value < 1) return 2;
    return Math.min(32, 2 + Math.floor(value) * 2);
  }

  function accountPoints(value) {
    if (value < 0.5) return 1;
    if (value < 1) return 2;
    return Math.min(17, 2 + Math.floor(value));
  }

  function scoreRow(label, score, max) {
    var share = max > 0 ? Math.round((score / max) * 100) : 0;
    return (
      '<div class="progress-wrap"><div class="progress-head"><span>' +
      esc(label) +
      "</span><span>" +
      score +
      " / " +
      max +
      "점</span></div>" +
      '<div class="progress"><span style="width:' +
      share +
      '%"></span></div></div>'
    );
  }

  function calcHousingScore() {
    var out = $("housing-score-result");
    if (!out) return;
    var noownRaw = num("score-noown");
    var noown = noownPoints(noownRaw);
    var deps = Math.min(6, intVal("score-dependents"));
    var depScore = 5 + deps * 5;
    var account = accountPoints(num("score-account"));
    var spouse = Math.min(3, intVal("score-spouse"));
    var accountTotal = Math.min(17, account + spouse);
    var total = noown + depScore + accountTotal;

    out.innerHTML =
      hero("청약가점 총점", total + "점", "84점 만점 · 민영주택 일반공급") +
      grid([
        stat("무주택기간", noown + "점"),
        stat("부양가족 수", depScore + "점"),
        stat("청약통장", accountTotal + "점"),
        stat("총점", total + " / 84점")
      ]) +
      scoreRow("무주택기간", noown, 32) +
      scoreRow("부양가족 수", depScore, 35) +
      scoreRow("청약통장 가입기간", accountTotal, 17) +
      table(
        ["항목", "점수", "만점", "비고"],
        [
          ["무주택기간", noown + "점", "32점", noownRaw < 0 ? "유주택·30세 미만 미혼" : "만 30세 또는 혼인신고일부터"],
          ["부양가족 수", depScore + "점", "35점", "본인 제외 " + deps + (deps >= 6 ? "명 이상" : "명")],
          ["청약통장 가입기간", accountTotal + "점", "17점", spouse > 0 ? "배우자 가산 " + spouse + "점 포함" : "최초 가입일부터"],
          ["<strong>합계</strong>", "<strong>" + total + "점</strong>", "84점", "입주자모집공고일 기준"]
        ]
      ) +
      '<p class="result-note-line">민영주택 일반공급 가점입니다. 부양가족 인정 여부는 등본 등재 기간과 실제 거주를 함께 확인하며, 점수에 대한 책임은 신청자에게 있습니다. 청약 전 청약홈에서 다시 확인하세요.</p>';
  }

  /* ================================================================ 공휴일·연차 */
  var HOLIDAYS = [
    ["2026-01-01", "신정"], ["2026-02-16", "설날 연휴"], ["2026-02-17", "설날"],
    ["2026-02-18", "설날 연휴"], ["2026-03-01", "삼일절"], ["2026-03-02", "대체공휴일"],
    ["2026-05-01", "노동절"], ["2026-05-05", "어린이날"], ["2026-05-24", "부처님오신날"],
    ["2026-05-25", "대체공휴일"], ["2026-06-03", "지방선거일"], ["2026-06-06", "현충일"],
    ["2026-07-17", "제헌절"], ["2026-08-15", "광복절"], ["2026-08-17", "대체공휴일"],
    ["2026-09-24", "추석 연휴"], ["2026-09-25", "추석"], ["2026-09-26", "추석 연휴"],
    ["2026-10-03", "개천절"], ["2026-10-05", "대체공휴일"], ["2026-10-09", "한글날"],
    ["2026-12-25", "성탄절"],
    ["2027-01-01", "신정"], ["2027-02-06", "설날 연휴"], ["2027-02-07", "설날"],
    ["2027-02-08", "설날 연휴"], ["2027-02-09", "대체공휴일"], ["2027-03-01", "삼일절"],
    ["2027-05-01", "노동절"], ["2027-05-03", "대체공휴일"], ["2027-05-05", "어린이날"],
    ["2027-05-13", "부처님오신날"], ["2027-06-06", "현충일"], ["2027-07-17", "제헌절"],
    ["2027-07-19", "대체공휴일"], ["2027-08-15", "광복절"], ["2027-08-16", "대체공휴일"],
    ["2027-09-14", "추석 연휴"], ["2027-09-15", "추석"], ["2027-09-16", "추석 연휴"],
    ["2027-10-03", "개천절"], ["2027-10-04", "대체공휴일"], ["2027-10-09", "한글날"],
    ["2027-10-11", "대체공휴일"], ["2027-12-25", "성탄절"], ["2027-12-27", "대체공휴일"]
  ];

  function dateFromInput(id) {
    var el = $(id);
    if (!el || !el.value) return null;
    var parts = el.value.split("-").map(Number);
    if (parts.length < 3 || !isFinite(parts[0])) return null;
    return new Date(parts[0], parts[1] - 1, parts[2]);
  }

  function monthDiff(from, to) {
    var months = (to.getFullYear() - from.getFullYear()) * 12 + (to.getMonth() - from.getMonth());
    if (to.getDate() < from.getDate()) months -= 1;
    return Math.max(0, months);
  }

  function nextHoliday(base) {
    for (var i = 0; i < HOLIDAYS.length; i += 1) {
      var parts = HOLIDAYS[i][0].split("-").map(Number);
      var day = new Date(parts[0], parts[1] - 1, parts[2]);
      if (day >= base) {
        return { date: day, name: HOLIDAYS[i][1], diff: Math.round((day - base) / 86400000) };
      }
    }
    return null;
  }

  function leaveForYears(years) {
    return Math.min(25, 15 + Math.floor((years - 1) / 2));
  }

  function calcLeave() {
    var out = $("holiday-leave-result");
    if (!out) return;
    var hire = dateFromInput("leave-hire");
    var base = dateFromInput("leave-base") || startOfDay(new Date());
    if (!hire) {
      out.innerHTML = '<div class="empty-state"><strong>입사일을 선택해 주세요.</strong>입사일 기준으로 연차 발생 일수를 계산합니다.</div>';
      return;
    }
    if (base < hire) {
      out.innerHTML = '<div class="empty-state"><strong>기준일이 입사일보다 빠릅니다.</strong>날짜를 다시 확인해 주세요.</div>';
      return;
    }
    var months = monthDiff(hire, base);
    var years = Math.floor(months / 12);
    var annual;
    var basis;
    if (years >= 1) {
      annual = leaveForYears(years);
      basis = "1년 이상 · 기본 15일 + 근속 2년마다 1일";
    } else {
      annual = Math.min(11, months);
      basis = "1년 미만 · 1개월 개근 시 1일";
    }
    var used = Math.max(0, num("leave-used"));
    var remaining = annual - used;
    var holiday = nextHoliday(base);

    var rows = [];
    var marks = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20, 25];
    for (var i = 0; i < marks.length; i += 1) {
      var y = marks[i];
      rows.push([y + "년차", leaveForYears(y) + "일", y === years ? "현재 근속" : ""]);
    }

    out.innerHTML =
      hero("발생 연차", annual + "일", basis) +
      grid([
        stat("근속기간", years + "년 " + (months % 12) + "개월"),
        stat("사용 연차", used + "일"),
        stat("남은 연차", remaining + "일"),
        stat("다음 공휴일", holiday ? holiday.name + (holiday.diff === 0 ? " (오늘)" : " D-" + holiday.diff) : "확인 필요")
      ]) +
      bar([
        { label: "남은 연차", value: Math.max(0, remaining), color: "var(--seg-1)" },
        { label: "사용 연차", value: used, color: "var(--seg-3)" }
      ]) +
      table(["근속", "발생 연차", "비고"], rows) +
      '<p class="result-note-line">개근과 출근율 80% 이상을 가정한 값입니다. 회사가 회계연도(1월 1일) 기준으로 연차를 부여하면 실제 일수는 달라집니다. 5인 미만 사업장은 적용이 다를 수 있습니다.</p>';
  }

  /* ================================================================ 전역일 */
  var BRANCH = {
    army: { name: "육군", months: 18, ranks: true },
    marine: { name: "해병대", months: 18, ranks: true },
    navy: { name: "해군", months: 20, ranks: true },
    airforce: { name: "공군", months: 21, ranks: true },
    social: { name: "사회복무요원", months: 21, ranks: false }
  };

  function addMonths(date, months) {
    var total = date.getFullYear() * 12 + date.getMonth() + months;
    var year = Math.floor(total / 12);
    var month = total % 12;
    var last = new Date(year, month + 1, 0).getDate();
    return new Date(year, month, Math.min(date.getDate(), last));
  }

  function calcMilitary() {
    var out = $("military-discharge-result");
    if (!out) return;
    var enlist = dateFromInput("military-enlist");
    if (!enlist) {
      out.innerHTML = '<div class="empty-state"><strong>입대일을 선택해 주세요.</strong>입영통지서의 입영일을 기준으로 계산합니다.</div>';
      return;
    }
    var branch = BRANCH[$("military-branch").value] || BRANCH.army;
    var discharge = addMonths(enlist, branch.months);
    discharge = new Date(discharge.getFullYear(), discharge.getMonth(), discharge.getDate() - 1);
    var totalDays = Math.round((discharge - enlist) / 86400000) + 1;
    var today = startOfDay(new Date());
    var served = Math.round((today - enlist) / 86400000) + 1;
    var left = Math.round((discharge - today) / 86400000);
    var progress = Math.max(0, Math.min(100, (served / totalDays) * 100));
    var dday = left > 0 ? "D-" + left : left === 0 ? "D-Day" : "전역 완료";

    var rankRows = [];
    if (branch.ranks) {
      rankRows.push(["이병", fmtDate(enlist).replace(/\(.*\)/, "").trim(), "입대 즉시"]);
      rankRows.push(["일병", fmtDate(addMonths(enlist, 2)).replace(/\(.*\)/, "").trim(), "복무 2개월"]);
      rankRows.push(["상병", fmtDate(addMonths(enlist, 8)).replace(/\(.*\)/, "").trim(), "복무 8개월"]);
      rankRows.push(["병장", fmtDate(addMonths(enlist, 14)).replace(/\(.*\)/, "").trim(), "복무 14개월"]);
    }

    out.innerHTML =
      hero("전역일", fmtDate(discharge), branch.name + " " + branch.months + "개월 · " + dday) +
      grid([
        stat("복무 진행률", progress.toFixed(1) + "%"),
        stat("전체 복무일", totalDays.toLocaleString("ko-KR") + "일"),
        stat("남은 날짜", left > 0 ? left.toLocaleString("ko-KR") + "일" : "전역"),
        stat("진행/남은 비율", Math.round(progress) + "% / " + Math.round(100 - progress) + "%")
      ]) +
      bar([
        { label: "지난 복무", value: Math.max(0, Math.min(served, totalDays)), color: "var(--seg-1)" },
        { label: "남은 복무", value: Math.max(0, left), color: "var(--seg-2)" }
      ]) +
      (branch.ranks
        ? table(["계급", "진급 예정일", "기준"], rankRows)
        : '<p class="result-note-line">사회복무요원은 병 계급이 없어 소집해제일과 복무 진행률만 계산합니다.</p>') +
      '<p class="result-note-line">전역일은 입영일에서 복무기간이 지난 같은 날의 전날입니다. 실제 전역일과 진급일은 부대 복무기록·인사명령에 따라 달라질 수 있습니다.</p>';
  }

  /* ================================================================ 졸업학점 */
  function needGpa(target, need, current, earned, remaining) {
    if (remaining <= 0) return null;
    return (target * need - current * earned) / remaining;
  }

  function calcGraduation() {
    var out = $("graduation-credit-result");
    if (!out) return;
    var need = Math.max(1, intVal("grad-need"));
    var earned = Math.max(0, num("grad-earned"));
    var current = num("grad-current");
    var scale = num("grad-scale");
    var target = num("grad-target");

    if (current < 0 || current > scale || target < 0 || target > scale) {
      out.innerHTML = '<div class="empty-state"><strong>평점을 확인해 주세요.</strong>' + scale + "점 만점 기준으로 0~" + scale + " 사이 값을 입력합니다.</div>";
      return;
    }

    var remaining = need - earned;
    if (remaining <= 0) {
      out.innerHTML =
        hero("졸업 학점 충족", earned.toLocaleString("ko-KR") + " / " + need.toLocaleString("ko-KR") + "학점", "남은 학점이 없습니다") +
        table(["항목", "값"], [["현재 평점", current.toFixed(2)], ["졸업 기준", need + "학점"], ["이수 학점", earned + "학점"]]);
      return;
    }

    var required = needGpa(target, need, current, earned, remaining);
    var maxAchievable = (scale * remaining + current * earned) / need;
    var impossible = required > scale;
    var already = required <= 0;
    var heroValue = impossible ? "달성 불가" : already ? "이미 달성" : required.toFixed(2) + "점";

    var rows = [];
    var targets = [3.0, 3.5, 4.0, 4.3, 4.5];
    for (var i = 0; i < targets.length; i += 1) {
      var t = targets[i];
      if (t > scale) continue;
      var r = needGpa(t, need, current, earned, remaining);
      var label = r === null ? "-" : r > scale ? "달성 불가" : r <= 0 ? "이미 달성" : r.toFixed(2) + "점";
      rows.push([t.toFixed(1) + " 목표", label, t === target ? "현재 목표" : ""]);
    }

    out.innerHTML =
      hero("필요 평균 평점", heroValue, "남은 " + remaining + "학점 기준 · " + scale + "점 만점") +
      grid([
        stat("남은 학점", remaining + "학점"),
        stat("현재 평점", current.toFixed(2)),
        stat("목표 평점", target.toFixed(2)),
        stat("최대 달성 가능", maxAchievable.toFixed(2))
      ]) +
      bar([
        { label: "이수 학점", value: earned, color: "var(--seg-1)" },
        { label: "남은 학점", value: remaining, color: "var(--seg-2)" }
      ]) +
      table(["목표 평점", "남은 학점 필요 평점", "비고"], rows) +
      '<p class="result-note-line">' +
      (impossible
        ? "필요 평점이 만점(" + scale + "점)보다 높아 현재 남은 학점만으로는 목표를 달성할 수 없습니다. 재수강이나 목표 조정이 필요합니다. "
        : already
        ? "이미 목표 평점을 넘었습니다. 남은 과목에서 만점을 받지 않아도 목표를 유지할 수 있습니다. "
        : "") +
      "모든 과목의 학점 수가 같다고 가정한 계산입니다. P/NP 과목과 재수강은 별도로 반영하세요.</p>";
  }

  /* ================================================================ wiring */
  function bind(id, handler) {
    var el = $(id);
    if (!el) return;
    var eventName = el.tagName === "SELECT" || el.type === "checkbox" || el.type === "date" ? "change" : "input";
    el.addEventListener(eventName, handler);
  }

  function syncSavingsLabel() {
    var mode = $("savings-mode");
    var label = $("savings-amount-label");
    if (mode && label) label.textContent = mode.value === "deposit" ? "원금 (만원)" : "월 납입액 (만원)";
  }

  function setup(tool, handler, ids, before) {
    var box = document.querySelector('[data-tool="' + tool + '"]');
    if (!box) return;

    var defaults = {};
    ids.forEach(function (id) {
      var el = $(id);
      if (el) defaults[id] = fieldValue(el);
    });

    var restored = restoreInputs(tool, ids);

    function run() {
      if (before) before();
      handler();
      scheduleSave(tool, ids);
      syncResultActions(box);
      syncPresetStates();
    }

    ids.forEach(function (id) {
      bind(id, run);
    });

    var button = box.querySelector('[data-run="' + tool + '"]');
    if (button) button.addEventListener("click", run);

    var reset = box.querySelector('[data-reset="' + tool + '"]');
    if (reset) {
      reset.addEventListener("click", function () {
        ids.forEach(function (id) {
          var el = $(id);
          if (!el) return;
          if (el.type === "checkbox") el.checked = defaults[id] === "1";
          else el.value = defaults[id];
        });
        var all = readJSON(INPUT_KEY, {});
        delete all[tool];
        writeJSON(INPUT_KEY, all);
        if (before) before();
        handler();
        syncResultActions(box);
        syncPresetStates();
        var hint = box.querySelector('[data-hint="' + tool + '"]');
        if (hint) hint.hidden = true;
        toast(tool === "charcount" ? "입력한 글을 지웠습니다" : "입력값을 처음 상태로 되돌렸습니다");
      });
    }

    var hint = box.querySelector('[data-hint="' + tool + '"]');
    if (hint) hint.hidden = !restored;

    if (before) before();
    handler();
    syncResultActions(box);
    syncPresetStates();
  }

  setup("salary", calcSalary, ["salary-annual", "salary-dependents", "salary-nontax"]);
  setup(
    "savings",
    calcSavings,
    ["savings-mode", "savings-amount", "savings-rate", "savings-months", "savings-interest", "savings-tax"],
    syncSavingsLabel
  );
  setup("loan", calcLoan, ["loan-amount", "loan-rate", "loan-years", "loan-method"]);
  setup("rent", calcRent, ["rent-direction", "rent-deposit", "rent-monthly", "rent-rate"]);
  setup("hourly", calcHourly, ["hourly-wage", "hourly-hours", "hourly-holiday"]);
  setup("charcount", calcChar, ["char-text"]);
  setup("gpa", calcGpa, ["gpa-score", "gpa-scale"]);
  setup("dday", calcDday, ["dday-date", "dday-name"]);
  setup("english", calcEnglish, ["eng-test", "eng-score", "eng-level"], syncEnglishFields);
  setup(
    "brokerage-fee",
    calcBrokerage,
    ["broker-type", "broker-price", "broker-deposit", "broker-monthly", "broker-vat"],
    syncBrokerFields
  );
  setup("acquisition-tax", calcAcquisition, ["acquire-price", "acquire-count", "acquire-regulated", "acquire-area", "acquire-first"]);
  setup("housing-score", calcHousingScore, ["score-noown", "score-dependents", "score-account", "score-spouse"]);
  setup("holiday-leave", calcLeave, ["leave-hire", "leave-base", "leave-used"]);
  setup("military-discharge", calcMilitary, ["military-branch", "military-enlist"]);
  setup("graduation-credit", calcGraduation, ["grad-need", "grad-earned", "grad-current", "grad-scale", "grad-target"]);

  /* 빠른 입력 버튼 */
  Array.prototype.forEach.call(document.querySelectorAll("[data-target][data-value]"), function (button) {
    button.addEventListener("click", function () {
      var typeId = button.getAttribute("data-set-type-id");
      if (typeId) {
        var typeEl = $(typeId);
        if (typeEl) {
          typeEl.value = button.getAttribute("data-set-type");
          fire(typeEl);
        }
      }
      var el = $(button.getAttribute("data-target"));
      if (!el) return;
      el.value = button.getAttribute("data-value");
      fire(el);
      syncPresetStates();
    });
  });

  /* 결과 복사 */
  Array.prototype.forEach.call(document.querySelectorAll("[data-copy]"), function (button) {
    button.addEventListener("click", function () {
      copyResult(button.getAttribute("data-copy"));
    });
  });

  /* 이 브라우저에서 최근에 쓴 도구 기록 */
  var pageMatch = location.pathname.match(/^\/(?:calculators|tools)\/([a-z0-9-]+)\.html$/);
  if (pageMatch) recordRecent(pageMatch[1]);
})();
