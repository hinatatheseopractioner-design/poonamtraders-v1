(function () {
  var btn = document.querySelector('.menu'), nav = document.getElementById('nav'), hdr = document.querySelector('.hdr');
  function setOpen(o) {
    if (!btn || !nav) return;
    if (o) document.documentElement.style.setProperty('--navtop', hdr.getBoundingClientRect().bottom + 'px');
    nav.classList.toggle('open', o);
    btn.setAttribute('aria-expanded', o ? 'true' : 'false');
    btn.setAttribute('aria-label', o ? 'Close menu' : 'Open menu');
  }
  if (btn) btn.addEventListener('click', function () { setOpen(btn.getAttribute('aria-expanded') !== 'true'); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setOpen(false); });
  window.addEventListener('resize', function () { if (window.innerWidth > 1180) setOpen(false); });
  if (nav) nav.addEventListener('click', function (e) { if (e.target.closest('a')) setOpen(false); });
  var cn = document.querySelector('.chipnav [aria-current]'); if (cn && cn.scrollIntoView) cn.parentNode.scrollLeft = cn.offsetLeft - 18;

  document.querySelectorAll('.dd-b').forEach(function (b) {
    b.addEventListener('click', function () {
      var o = b.getAttribute('aria-expanded') !== 'true';
      document.querySelectorAll('.dd-b').forEach(function (x) { x.setAttribute('aria-expanded', 'false'); });
      b.setAttribute('aria-expanded', o ? 'true' : 'false');
      b.closest('.dd').classList.toggle('open', o);
      document.querySelectorAll('.dd.open').forEach(function (d) { if (d !== b.closest('.dd')) d.classList.remove('open'); });
    });
  });
  document.addEventListener('click', function (e) { if (!e.target.closest('.dd')) { document.querySelectorAll('.dd-b').forEach(function (x) { x.setAttribute('aria-expanded', 'false'); }); document.querySelectorAll('.dd.open').forEach(function (d) { d.classList.remove('open'); }); } });
  document.querySelectorAll('.dd').forEach(function (d) { d.addEventListener('mouseleave', function () { if (window.innerWidth > 1180) { d.classList.remove('open'); var b = d.querySelector('.dd-b'); if (b) b.setAttribute('aria-expanded', 'false'); } }); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') document.querySelectorAll('.dd-b').forEach(function (x) { x.setAttribute('aria-expanded', 'false'); }); });

  var f = document.getElementById('quote');
  if (f) {
    var err = f.querySelector('.qf-err');
    f.addEventListener('input', function (e) { e.target.removeAttribute('aria-invalid'); err.textContent = ''; });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var bad = null;
      ['company', 'name', 'phone'].forEach(function (n) {
        var el = f.elements[n], v = el.value.trim();
        var ok = n === 'phone' ? v.replace(/\D/g, '').length >= 10 : v.length > 1;
        if (!ok) { el.setAttribute('aria-invalid', 'true'); bad = bad || el; }
      });
      if (bad) { err.textContent = 'Please fill company name, your name and a 10 digit phone number.'; bad.focus(); return; }
      var g = function (n) { return f.elements[n].value.trim(); };
      var who = f.querySelector('input[name=who]:checked');
      var t = 'Hello Poonam Traders, we have scrap to sell.\n\n' + (who ? 'We are: ' + who.value + '\n' : '') + 'Company: ' + g('company') + '\nContact: ' + g('name') + ', ' + g('phone') +
        '\nLocation: ' + g('loc') + '\nMaterial: ' + g('mat') + '\nQuantity: ' + g('qty') + (g('msg') ? '\nDetails: ' + g('msg') : '');
      window.open('https://wa.me/' + (f.dataset.wa || '919737444434') + '?text=' + encodeURIComponent(t), '_blank', 'noopener');
    });
  }

  var state = { f: 'All', q: '' };
  function items() { return document.querySelectorAll('#rtab tbody tr, #pgrid .pcard'); }
  function apply() {
    items().forEach(function (el) {
      var okF = state.f === 'All' || el.dataset.type === state.f;
      var okQ = !state.q || el.textContent.toLowerCase().indexOf(state.q) > -1;
      el.hidden = !(okF && okQ);
    });
  }
  document.querySelectorAll('.filters').forEach(function (g) {
    var bs = g.querySelectorAll('button');
    bs.forEach(function (b) {
      b.addEventListener('click', function () {
        state.f = b.dataset.f;
        bs.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        apply();
      });
    });
  });
  var rs = document.getElementById('rsearch');
  if (rs) rs.addEventListener('input', function () { state.q = rs.value.trim().toLowerCase(); apply(); });
})();
