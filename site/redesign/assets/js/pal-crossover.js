/* ============================================================
   ===== PAL CROSSOVER v3 =====
   #crossover の図解を操作できるようにする。
   JavaScript が無い／失敗しても、CSSだけで完成した図解と3領域の説明が読める。
   ここで足すのは「出現演出・動き・選択の切り替え・停止」だけ。
   ============================================================ */
(function () {
  'use strict';
  var root = document.querySelector('.xv3');
  if (!root) return;

  var KEYS = ['bpo', 'fde', 'sys'];
  var nodes = [].slice.call(root.querySelectorAll('.xv3__node'));
  var descs = [].slice.call(root.querySelectorAll('.xv3__desc'));
  var toggle = root.querySelector('.xv3__toggle');
  var reduce = false;
  try {
    reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  } catch (e) { reduce = false; }

  root.classList.add('is-js');

  /* ---------- 選択（クリック・タップ・キーボード） ---------- */
  function select(k) {
    if (KEYS.indexOf(k) < 0) return;
    root.setAttribute('data-sel', k);
    nodes.forEach(function (n) {
      n.setAttribute('aria-pressed', String(n.getAttribute('data-k') === k));
    });
    descs.forEach(function (d) {
      d.classList.toggle('is-on', d.getAttribute('data-k') === k);
    });
  }
  nodes.forEach(function (n) {
    n.addEventListener('click', function () { select(n.getAttribute('data-k')); });
  });
  select(root.getAttribute('data-sel') || 'bpo');

  /* ---------- 出現演出 ---------- */
  //  ・既定は「見える」。ここで隠すのは is-pre が付いている間だけ。
  //  ・IntersectionObserver が使えない／callback が来ない環境でも、
  //    スクロール監視と 2.5 秒の保険で必ず表示する。
  var shown = false, started = false, io = null;

  function show(run) {
    shown = true;
    root.classList.remove('is-pre');
    root.classList.add('is-in');
    if (run && !reduce && !started) {
      started = true;
      root.classList.add('is-run');   // 画面に入ってから動かす
    }
    setTimeout(function () { root.classList.add('is-done'); }, 1700);
  }
  function near() {
    var b = root.getBoundingClientRect();
    return b.top < window.innerHeight * 0.88 && b.bottom > 0;
  }
  function off() {
    window.removeEventListener('scroll', check);
    window.removeEventListener('resize', check);
    if (io) { try { io.disconnect(); } catch (e) {} io = null; }
  }
  function check() { if (near()) { show(true); off(); } }

  if (!reduce) {
    root.classList.add('is-pre');
    try {
      io = new IntersectionObserver(function (es) {
        for (var i2 = 0; i2 < es.length; i2++) {
          if (es[i2].isIntersecting) { show(true); off(); return; }
        }
      }, { rootMargin: '0px 0px -12% 0px', threshold: 0.12 });
      io.observe(root);
    } catch (e) { io = null; }
    window.addEventListener('scroll', check, { passive: true });
    window.addEventListener('resize', check, { passive: true });
    check();
    setTimeout(function () { if (!shown) show(false); }, 2500);
  } else {
    show(false);
  }

  /* ---------- 停止・再生 ---------- */
  if (toggle) {
    var label = toggle.querySelector('.xv3__togglelabel');
    var icon = toggle.querySelector('.xv3__toggleicon');
    var setLabel = function (stopped) {
      if (label) label.textContent = stopped ? 'アニメーションを再生' : 'アニメーションを停止';
      if (icon) icon.textContent = stopped ? '\u25B6' : '\u2161';
      toggle.setAttribute('aria-pressed', String(stopped));
    };
    setLabel(reduce);
    if (reduce) root.classList.add('is-static');
    toggle.addEventListener('click', function () {
      var stopped = root.classList.toggle('is-static');
      if (!stopped) { root.classList.add('is-in'); root.classList.add('is-run'); }
      setLabel(stopped);
    });
  }
})();
