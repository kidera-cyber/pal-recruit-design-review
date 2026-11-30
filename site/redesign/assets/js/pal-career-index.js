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
})();
