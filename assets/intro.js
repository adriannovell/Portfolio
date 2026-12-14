/* AN intro: line-drawn mark builds itself, then glides into the nav logo.
   Plays once per visit (sessionStorage), any input skips, reduced motion skips. */
(function () {
  var root = document.documentElement;
  if (!root.classList.contains('intro')) return;
  var ov = document.getElementById('intro');
  var mark = ov.querySelector('.intro-mark');
  var name = ov.querySelector('.intro-name');
  var target = document.querySelector('.site-header .brand-mark');
  var strokes = [].slice.call(ov.querySelectorAll('.st'));
  var frame = ov.querySelector('.fr');
  var running = [];
  var done = false;

  function anim(el, kf, opt) { var a = el.animate(kf, Object.assign({ fill: 'both', easing: 'cubic-bezier(.65,0,.35,1)' }, opt)); running.push(a); return a; }

  // 1. Letter strokes draw in, staggered, from alternating directions
  strokes.forEach(function (s, i) {
    var from = i % 2 ? -1 : 1;
    anim(s, [{ strokeDashoffset: from }, { strokeDashoffset: 0 }], { duration: 520, delay: 60 + i * 95 });
  });
  // 2. Frame draws around them
  anim(frame, [{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], { duration: 620, delay: 640, easing: 'cubic-bezier(.45,0,.2,1)' });
  // 3. Strokes thicken to the logo weight, name appears
  anim(mark, [{ strokeWidth: 1.2 }, { strokeWidth: 5 }], { duration: 380, delay: 1180 });
  anim(name, [{ opacity: 0, letterSpacing: '.5em' }, { opacity: 1, letterSpacing: '.28em' }], { duration: 520, delay: 1150, easing: 'ease-out' });

  var t = setTimeout(finish, 1900);

  function finish(fast) {
    if (done) return; done = true; clearTimeout(t);
    if (fast) running.forEach(function (a) { a.finish(); });
    try { sessionStorage.setItem('an-intro', '1'); } catch (e) {}
    var d = fast ? 260 : 620;
    var from = mark.getBoundingClientRect();
    var to = target ? target.getBoundingClientRect() : null;
    if (to && to.width) {
      var dx = (to.left + to.width / 2) - (from.left + from.width / 2);
      var dy = (to.top + to.height / 2) - (from.top + from.height / 2);
      var sc = to.height / from.height;
      anim(mark, [{ transform: 'none' }, { transform: 'translate(' + dx + 'px,' + dy + 'px) scale(' + sc + ')' }], { duration: d, easing: 'cubic-bezier(.7,0,.2,1)' });
    }
    anim(name, [{ opacity: 1 }, { opacity: 0 }], { duration: d * .5, easing: 'ease-in' });
    anim(ov, [{ backgroundColor: getComputedStyle(ov).backgroundColor }, { backgroundColor: 'rgba(12,12,14,0)' }], { duration: d, delay: d * .35 });
    root.classList.add('intro-out');
    setTimeout(function () {
      root.classList.remove('intro', 'intro-out');
      ov.remove();
      ['pointerdown', 'keydown', 'wheel', 'touchstart'].forEach(function (e) { removeEventListener(e, skip); });
    }, d * 1.35);
  }
  function skip() { finish(true); }
  ['pointerdown', 'keydown', 'wheel', 'touchstart'].forEach(function (e) { addEventListener(e, skip, { passive: true }); });
})();
