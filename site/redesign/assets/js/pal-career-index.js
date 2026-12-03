/* ============================================================
   ===== PAL CAREER INDEX v1 =====
   9職種の切り替え。PCは右側の詳細を差し替え、スマートフォンは
   選んだ職種の直下を開く（同じDOM・CSSだけで出し分けている）。
   JavaScript が無い／失敗しても、9職種の情報とリンクはすべて読める。
   ============================================================ */
(function () {
  'use strict';
  var root = document.querySelector('.ci');
  if (!root) { return; }

  var rows = [].slice.call(root.querySelectorAll('.ci__row'));
  var details = [].slice.call(root.querySelectorAll('.ci__detail'));
  if (!rows.length) { return; }

  root.classList.add('is-js');

  var mqSP = window.matchMedia ? window.matchMedia('(max-width:860px)') : null;
  function isSP() { return !!(mqSP && mqSP.matches); }

  function detailOf(k) {
    for (var i = 0; i < details.length; i++) {
      if (details[i].getAttribute('data-k') === k) { return details[i]; }
    }
    return null;
  }

  function select(k, close) {
    rows.forEach(function (r) {
      var on = r.getAttribute('data-k') === k && !close;
      r.classList.toggle('is-on', on);
      r.setAttribute('aria-expanded', String(on));
    });
    details.forEach(function (d) {
      d.classList.toggle('is-on', d.getAttribute('data-k') === k && !close);
    });
  }

  rows.forEach(function (r) {
    r.addEventListener('click', function () {
      var k = r.getAttribute('data-k');
      // スマートフォンは同じ職種をもう一度押すと閉じる（アコーディオン）
      var close = isSP() && r.classList.contains('is-on');
      select(k, close);
    });
  });

  // ←→↑↓ / Home / End で職種を移動する
  root.addEventListener('keydown', function (e) {
    var cur = rows.indexOf(document.activeElement);
    if (cur < 0) { return; }
    var to = -1;
    if (e.key === 'ArrowDown' || e.key === 'ArrowRight') { to = (cur + 1) % rows.length; }
    else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') { to = (cur - 1 + rows.length) % rows.length; }
    else if (e.key === 'Home') { to = 0; }
    else if (e.key === 'End') { to = rows.length - 1; }
    else { return; }
    e.preventDefault();
    rows[to].focus();
    select(rows[to].getAttribute('data-k'), false);
  });

  // 幅が変わったとき：PCでは必ず1つ開いた状態にする
  function onResize() {
    if (!isSP() && !root.querySelector('.ci__detail.is-on')) {
      select(rows[0].getAttribute('data-k'), false);
    }
  }
  if (mqSP && mqSP.addEventListener) { mqSP.addEventListener('change', onResize); }
  window.addEventListener('resize', onResize, { passive: true });

  select(rows[0].getAttribute('data-k'), false);

  // 図版（外部SVG）。読み込めなかったら枠ごと隠す。職種名・説明・CTAはHTMLにあるので残る。
  var imgs = [].slice.call(root.querySelectorAll('.ci__svg'));
  imgs.forEach(function (im) {
    im.addEventListener('error', function () {
      var art = im.parentNode;
      if (art && art.classList.contains('ci__art')) { art.style.display = 'none'; }
    });
  });

  // 図版の先読み。非選択の職種は display:none なので lazy のまま読み込まれない。
  //   ・この節が画面に近づいたら、手すきの時間に残りを読んでおく
  //     （ここまで来ない人には読み込ませない）
  //   ・行に触れた／フォーカスが乗った時点で、その職種の1枚を先に読む
  //  読み込み済みの図版はブラウザのキャッシュから再利用され、二重には取りに行かない。
  var warmed = {};
  function warmOne(im) {
    if (!im || warmed[im.src]) { return; }
    warmed[im.src] = 1;
    var pre = new Image();
    pre.src = im.src;
  }
  function warmAll() { imgs.forEach(warmOne); }

  rows.forEach(function (r) {
    function hint() { var d = detailOf(r.getAttribute('data-k')); warmOne(d && d.querySelector('.ci__svg')); }
    r.addEventListener('pointerenter', hint);
    r.addEventListener('focus', hint);
    r.addEventListener('touchstart', hint, { passive: true });
  });

  function idle(fn) {
    if (window.requestIdleCallback) { window.requestIdleCallback(fn, { timeout: 2500 }); }
    else { window.setTimeout(fn, 1200); }
  }
  function nearby() {
    if (!window.IntersectionObserver) { idle(warmAll); return; }
    var io = new IntersectionObserver(function (es) {
      if (es.some(function (e) { return e.isIntersecting; })) { io.disconnect(); idle(warmAll); }
    }, { rootMargin: '600px 0px' });
    io.observe(root);
  }
  if (document.readyState === 'complete') { nearby(); }
  else { window.addEventListener('load', nearby, { once: true }); }
})();
