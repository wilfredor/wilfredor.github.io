// Lightbox for the gallery: a click opens a larger version of the photo;
// arrows and buttons move through the ranking. Without JavaScript the
// links simply open the Commons file pages.
(function () {
  var d = document.getElementById('lb');
  if (!d || typeof d.showModal !== 'function') return;
  var figs = Array.prototype.slice.call(document.querySelectorAll('.jg .ph'));
  if (!figs.length) return;
  var img = d.querySelector('.stage img');
  var title = d.querySelector('.cap .t');
  var meta = d.querySelector('.cap .meta');
  var go = d.querySelector('.cap .go');
  var licLabel = go.getAttribute('data-lic') || 'License';
  var cur = 0;

  function bigWidth() {
    var px = Math.max(window.innerWidth, window.innerHeight) * (window.devicePixelRatio || 1);
    return px > 1400 ? 1920 : 1280;
  }

  function show(n) {
    cur = (n + figs.length) % figs.length;
    var f = figs[cur];
    var link = f.querySelector('.img');
    img.removeAttribute('src');
    img.alt = f.querySelector('img').alt;
    img.src = link.getAttribute('data-full') + '?width=' + bigWidth();
    title.innerHTML = f.querySelector('.cap').innerHTML;
    var extra = f.querySelector('.poty');
    meta.innerHTML = f.querySelector('.meta').innerHTML + ' · ' + licLabel + ' ' +
      (f.getAttribute('data-lic') || '') + (extra ? '<br>' + extra.outerHTML : '');
    go.href = link.href;
  }

  figs.forEach(function (f, n) {
    f.querySelector('.img').addEventListener('click', function (e) {
      if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      show(n);
      d.showModal();
    });
  });
  d.querySelector('.prev').addEventListener('click', function () { show(cur - 1); });
  d.querySelector('.next').addEventListener('click', function () { show(cur + 1); });
  d.querySelector('.close').addEventListener('click', function () { d.close(); });
  d.addEventListener('click', function (e) {
    if (e.target === d || e.target.classList.contains('stage')) d.close();
  });
  d.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') { show(cur - 1); e.preventDefault(); }
    else if (e.key === 'ArrowRight') { show(cur + 1); e.preventDefault(); }
  });
  d.addEventListener('close', function () { img.removeAttribute('src'); });
})();

// The menu marks the section being read.
(function () {
  if (!('IntersectionObserver' in window)) return;
  var links = Array.prototype.slice.call(document.querySelectorAll('.top nav a[href^="#"]'));
  var byId = {};
  links.forEach(function (a) { byId[a.getAttribute('href').slice(1)] = a; });
  var seen = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      links.forEach(function (a) { a.classList.remove('on'); });
      if (byId[e.target.id]) byId[e.target.id].classList.add('on');
    });
  }, { rootMargin: '-40% 0px -55% 0px' });
  Object.keys(byId).forEach(function (id) {
    var s = document.getElementById(id);
    if (s) seen.observe(s);
  });
})();
