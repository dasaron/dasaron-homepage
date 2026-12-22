(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* header: 스크롤하면 흰 배경 */
  var hd = $("#hd");
  function onScroll() { hd.classList.toggle("is-solid", window.scrollY > 24 || document.body.classList.contains("drawer-open")); }
  window.addEventListener("scroll", onScroll, { passive: true });

  /* 모바일 메뉴 */
  var burger = $("#burger"), drawer = $("#drawer");
  function setDrawer(open) {
    document.body.classList.toggle("drawer-open", open);
    document.body.classList.toggle("is-locked", open);
    burger.setAttribute("aria-expanded", open ? "true" : "false");
    burger.setAttribute("aria-label", open ? "메뉴 닫기" : "메뉴 열기");
    drawer.setAttribute("aria-hidden", open ? "false" : "true");
    onScroll();
  }
  burger.addEventListener("click", function () { setDrawer(!document.body.classList.contains("drawer-open")); });
  $$("#drawer a").forEach(function (a) { a.addEventListener("click", function () { setDrawer(false); }); });

  /* 탭 */
  $$("[role=tablist]").forEach(function (list) {
    var btns = $$("[role=tab]", list);
    var panels = btns.map(function (b) { return document.getElementById(b.getAttribute("aria-controls")); });
    function select(i) {
      btns.forEach(function (b, j) {
        b.setAttribute("aria-selected", i === j ? "true" : "false");
        b.tabIndex = i === j ? 0 : -1;
        if (panels[j]) panels[j].hidden = i !== j;
      });
    }
    btns.forEach(function (b, i) {
      b.addEventListener("click", function () { select(i); });
      b.addEventListener("keydown", function (e) {
        var n = null;
        if (e.key === "ArrowRight" || e.key === "ArrowDown") n = (i + 1) % btns.length;
        if (e.key === "ArrowLeft" || e.key === "ArrowUp") n = (i - 1 + btns.length) % btns.length;
        if (e.key === "Home") n = 0;
        if (e.key === "End") n = btns.length - 1;
        if (n !== null) { e.preventDefault(); btns[n].focus(); select(n); }
      });
    });
  });

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && document.body.classList.contains("drawer-open")) setDrawer(false);
  });

  /* 나타나기 효과 */
  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    $$("[data-reveal]").forEach(function (el) { io.observe(el); });
  } else {
    $$("[data-reveal]").forEach(function (el) { el.classList.add("in"); });
  }

  /* 문의 양식: 메일로 보낼 내용 정리 (서버 전송 없음) */
  var form = $("#inq");
  if (form) {
    var nameEl = $("#f-name"), mailEl = $("#f-mail"), msgEl = $("#f-msg");
    var setInvalid = function (el, bad) {
      el.closest(".field").classList.toggle("invalid", !!bad);
      el.setAttribute("aria-invalid", bad ? "true" : "false");
    };
    [mailEl, msgEl].forEach(function (el) { el.addEventListener("input", function () { setInvalid(el, false); }); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var mail = mailEl.value.trim(), msg = msgEl.value.trim(), nm = nameEl.value.trim();
      var mailOk = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(mail);
      setInvalid(mailEl, !mailOk);
      setInvalid(msgEl, msg.length < 2);
      if (!mailOk) { mailEl.focus(); return; }
      if (msg.length < 2) { msgEl.focus(); return; }
      var subject = "[홈페이지 문의]" + (nm ? " " + nm : "");
      var body = "이름: " + (nm || "-") + "\n이메일: " + mail + "\n\n" + msg;
      $("#outText").textContent = "받는 사람: dasaron@dasaron.com\n제목: " + subject + "\n\n" + body;
      $("#mailgo").href = "mailto:dasaron@dasaron.com?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
      var out = $("#out");
      out.hidden = false;
      out.scrollIntoView({ behavior: "smooth", block: "nearest" });
    });
  }

  onScroll();
})();

/* 업계 뉴스 '더 보기': 처음 N건만 보이고 누를 때마다 9건씩 더 */
document.querySelectorAll("ul[data-more]").forEach(function (ul) {
  var first = +ul.dataset.more, step = 9, items = ul.children;
  if (items.length <= first) return;
  for (var i = first; i < items.length; i++) items[i].hidden = true;
  var btn = document.createElement("button");
  btn.type = "button"; btn.className = "btn more-btn";
  var shown = first;
  function label() { btn.textContent = "더 보기 (" + (items.length - shown) + "건 남음)"; }
  label();
  btn.addEventListener("click", function () {
    var end = Math.min(shown + step, items.length);
    for (var i = shown; i < end; i++) items[i].hidden = false;
    items[shown].querySelector("a").focus({ preventScroll: true });
    shown = end;
    if (shown >= items.length) btn.remove(); else label();
  });
  ul.after(btn);
});

