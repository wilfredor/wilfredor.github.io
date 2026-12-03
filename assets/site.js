// Lightbox of the photography page: a click on a photo opens a larger version
// with links to download it; the arrows move through the photos of the same
// gallery. Without JavaScript the links open the Commons file pages.
(function () {
  var d = document.getElementById('lb');
  if (!d || typeof d.showModal !== 'function') return;
  var img = d.querySelector('.stage img');
  var title = d.querySelector('.cap .t');
  var meta = d.querySelector('.cap .m');
  var links = d.querySelector('.dl .links');
  var go = d.querySelector('.go');
  var licLabel = d.getAttribute('data-lic') || 'License';
  var group = [];
  var cur = 0;

  // Commons makes no thumbnail as wide as the original or wider (data-w); then the original is used.
  function thumb(f, w) {
    var max = +f.getAttribute('data-w');
    return max && w >= max ? f.getAttribute('data-orig') : f.getAttribute('data-tpl').replace('{w}', w);
  }

  function viewWidth() {
    var px = Math.max(window.innerWidth, window.innerHeight) * (window.devicePixelRatio || 1);
    return px > 1400 ? 1920 : 1280;
  }

  // ?download makes Wikimedia's servers send the file as an attachment.
  function download(href, text) {
    var a = document.createElement('a');
    a.href = href + '?download';
    a.textContent = text;
    return a;
  }

  function show(n) {
    cur = (n + group.length) % group.length;
    var f = group[cur];
    img.removeAttribute('src');
    img.alt = f.querySelector('img').alt;
    img.src = thumb(f, viewWidth());
    title.innerHTML = f.querySelector('.cap').innerHTML;
    meta.innerHTML = Array.prototype.map.call(f.querySelectorAll('.meta'), function (m) { return m.innerHTML; }).join('<br>');
    if (meta.innerHTML) meta.appendChild(document.createElement('br'));
    meta.appendChild(document.createTextNode(licLabel + ' ' + (f.getAttribute('data-lic') || '')));
    links.textContent = '';
    var png = f.hasAttribute('data-png') ? 'PNG ' : '';
    (f.getAttribute('data-dl') || '').split(' ').forEach(function (w) {
      if (!w) return;
      links.appendChild(download(thumb(f, w), png + w + ' px'));
      links.appendChild(document.createTextNode(' '));
    });
    links.appendChild(download(f.getAttribute('data-orig'), f.getAttribute('data-olabel')));
    go.href = f.querySelector('.img').href;
  }

  Array.prototype.forEach.call(document.querySelectorAll('.jg'), function (g) {
    var figs = Array.prototype.slice.call(g.querySelectorAll('.ph'));
    // the two columns hold the photos out of order; data-i gives the original one
    figs.sort(function (x, y) { return (+x.getAttribute('data-i') || 0) - (+y.getAttribute('data-i') || 0); });
    figs.forEach(function (f, n) {
      f.querySelector('.img').addEventListener('click', function (e) {
        if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
        e.preventDefault();
        group = figs;
        show(n);
        d.showModal();
      });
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
