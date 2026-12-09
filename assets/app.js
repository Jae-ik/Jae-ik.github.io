/* 데일리 레이더 — 공통 동작: 테마, 검색/필터, 카운트다운 */
(function () {
  "use strict";

  /* ------------------------------------------------------------ theme */
  var root = document.documentElement;
  var STORAGE_KEY = "daily-radar-theme";
  var toggle = document.querySelector("[data-theme-toggle]");

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    if (toggle) {
      var dark = theme === "dark";
      toggle.setAttribute("aria-label", dark ? "라이트 모드 전환" : "다크 모드 전환");
      toggle.setAttribute("title", dark ? "라이트 모드 전환" : "다크 모드 전환");
      toggle.setAttribute("aria-pressed", dark ? "true" : "false");
    }
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#121417" : "#f7f8fa");
  }

  var saved = null;
  try {
    saved = localStorage.getItem(STORAGE_KEY);
  } catch (err) {
    saved = null;
  }
  var prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  applyTheme(saved || (prefersDark ? "dark" : "light"));

  if (toggle) {
    toggle.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(next);
      try {
        localStorage.setItem(STORAGE_KEY, next);
      } catch (err) {
        /* 저장할 수 없어도 화면 전환은 유지한다 */
      }
    });
  }

  /* ------------------------------------------------------------ search / filter */
  var searchInput = document.querySelector("[data-home-search]");
  var grid = document.querySelector("[data-card-grid]");
  var note = document.querySelector("[data-search-note]");
  var empty = document.querySelector("[data-search-empty]");
  var clearButton = document.querySelector("[data-search-clear]");
  var chips = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
  var activeFilter = "all";

  function normalize(value) {
    return String(value || "").toLowerCase().replace(/\s+/g, "");
  }

  function updateCards() {
    if (!grid) return;
    var query = normalize(searchInput ? searchInput.value : "");
    var cards = Array.prototype.slice.call(grid.querySelectorAll(".tool-card"));
    var visible = 0;
    cards.forEach(function (card) {
      var matchesQuery = !query || normalize(card.getAttribute("data-search")).indexOf(query) !== -1;
      var matchesFilter = activeFilter === "all" || card.getAttribute("data-category") === activeFilter;
      var show = matchesQuery && matchesFilter;
      card.hidden = !show;
      if (show) visible += 1;
    });
    if (empty) empty.hidden = visible !== 0;
    if (note) {
      if (query) {
        note.textContent = "‘" + searchInput.value.trim() + "’ 도구 검색 결과 " + visible + "개";
      } else if (activeFilter !== "all") {
        note.textContent = (activeFilter === "calculator" ? "금융·생활 계산기" : "취업·실용 툴") + " " + visible + "개";
      } else {
        note.textContent = "";
      }
    }
    if (clearButton) clearButton.hidden = !query;
  }

  if (searchInput) {
    searchInput.addEventListener("input", updateCards);
    searchInput.addEventListener("search", updateCards);
  }

  if (clearButton) {
    clearButton.addEventListener("click", function () {
      if (!searchInput) return;
      searchInput.value = "";
      searchInput.focus();
      updateCards();
    });
  }

  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      activeFilter = chip.getAttribute("data-filter") || "all";
      chips.forEach(function (item) {
        item.setAttribute("aria-pressed", item === chip ? "true" : "false");
      });
      updateCards();
    });
  });

  document.addEventListener("keydown", function (event) {
    if (event.key !== "/" || !searchInput) return;
    var tag = (event.target && event.target.tagName) || "";
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
    event.preventDefault();
    searchInput.focus();
    searchInput.scrollIntoView({ block: "center", behavior: "smooth" });
  });

  updateCards();

  /* ------------------------------------------------------------ countdown */
  function pad(value) {
    return value < 10 ? "0" + value : String(value);
  }

  function tickCountdowns() {
    var nodes = document.querySelectorAll("[data-countdown][data-end]");
    if (!nodes.length) return;
    var now = Date.now();
    Array.prototype.forEach.call(nodes, function (node) {
      var end = Date.parse(node.getAttribute("data-end"));
      if (isNaN(end)) return;
      var diff = end - now;
      if (diff <= 0) {
        node.textContent = "종료됨";
        node.classList.add("is-ended");
        node.classList.remove("is-soon");
        return;
      }
      var days = Math.floor(diff / 86400000);
      var hours = Math.floor((diff % 86400000) / 3600000);
      var minutes = Math.floor((diff % 3600000) / 60000);
      var text;
      if (days > 0) text = days + "일 " + hours + "시간 남음";
      else if (hours > 0) text = hours + "시간 " + minutes + "분 남음";
      else text = minutes + "분 남음";
      node.textContent = text;
      node.classList.toggle("is-soon", diff < 86400000);
    });
  }

  tickCountdowns();
  window.setInterval(tickCountdowns, 60000);

  /* ------------------------------------------------------------ 최근 사용한 도구 */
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

  var recentBox = document.querySelector("[data-recent-tools]");
  var recentSection = document.querySelector("[data-recent-section]");
  if (recentBox && recentSection) {
    var registry = [];
    var registryNode = document.getElementById("tool-registry");
    if (registryNode) {
      try {
        registry = JSON.parse(registryNode.textContent) || [];
      } catch (err) {
        registry = [];
      }
    }
    var recent = readJSON("daily-radar-recent-tools", []);
    if (!Array.isArray(recent)) recent = [];

    recent.forEach(function (item) {
      if (!item || !item.slug) return;
      var entry = null;
      for (var i = 0; i < registry.length; i += 1) {
        if (registry[i].slug === item.slug) {
          entry = registry[i];
          break;
        }
      }
      if (!entry) return;

      var link = document.createElement("a");
      link.className = "recent-chip";
      link.href = entry.url;
      link.setAttribute("aria-label", entry.title + " 다시 열기");

      var emoji = document.createElement("span");
      emoji.className = "recent-dot";
      emoji.setAttribute("aria-hidden", "true");

      var name = document.createElement("span");
      name.className = "recent-name";
      name.textContent = entry.nav;

      var go = document.createElement("span");
      go.className = "recent-go";
      go.setAttribute("aria-hidden", "true");
      go.textContent = "→";

      link.appendChild(emoji);
      link.appendChild(name);
      link.appendChild(go);
      recentBox.appendChild(link);
    });

    recentSection.hidden = recentBox.children.length === 0;
  }

  /* ------------------------------------------------------------ game cover fallback */
  var covers = document.querySelectorAll(".game-art.is-cover img");
  Array.prototype.forEach.call(covers, function (img) {
    var fail = function () {
      var art = img.parentNode;
      if (!art || !art.classList) return;
      art.classList.remove("is-cover");
      art.classList.add("is-missing");
    };
    img.addEventListener("error", fail);
    if (img.complete && img.naturalWidth === 0) fail();
  });

  /* ------------------------------------------------------------ 맨 위로 */
  var toTop = document.querySelector("[data-to-top]");
  if (toTop) {
    var reduceMotion =
      window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var syncToTop = function () {
      toTop.classList.toggle("is-visible", window.scrollY > 640);
    };
    window.addEventListener("scroll", syncToTop, { passive: true });
    syncToTop();
    toTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
    });
  }
})();
