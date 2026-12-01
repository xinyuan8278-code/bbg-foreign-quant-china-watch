/* 公共渲染逻辑：首页与归档页共用 */
(function () {
  var TIERS = [
    { key: 'strong', label: '强命中', hint: '量化/外资 + 中国' },
    { key: 'policy', label: '政策侧', hint: '监管 + 中国' },
    { key: 'edge', label: '边缘', hint: '港台主体或纯宏观' },
    { key: 'background', label: '背景', hint: '量化行业，无中国' }
  ];

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function tierOf(k) {
    for (var i = 0; i < TIERS.length; i++) if (TIERS[i].key === k) return TIERS[i];
    return { key: k, label: k, hint: '' };
  }

  function counts(items) {
    var c = { total: items.length, strong: 0, policy: 0, edge: 0, background: 0 };
    items.forEach(function (it) { if (c[it.tier] !== undefined) c[it.tier]++; });
    return c;
  }

  function itemHTML(it) {
    var t = tierOf(it.tier);
    var link = it.url ? '<a class="src" href="' + esc(it.url) + '" target="_blank" rel="noopener">bloomberg.com ↗</a>' : '<span class="src">仅标题</span>';
    return '' +
      '<article class="item" data-tier="' + esc(it.tier) + '">' +
        '<div class="head">' +
          '<span class="date">' + esc(it.date) + '</span>' +
          '<h3><a href="' + esc(it.url || '#') + '" target="_blank" rel="noopener">' + esc(it.title) + '</a></h3>' +
        '</div>' +
        '<p class="gist">' + esc(it.gist) + '</p>' +
        '<div class="foot">' +
          '<span class="tier ' + esc(t.key) + '">' + esc(t.label) + '</span>' +
          link +
        '</div>' +
      '</article>';
  }

  function renderList(el, items, filter) {
    var list = (filter && filter !== 'all')
      ? items.filter(function (it) { return it.tier === filter; })
      : items;
    if (!list.length) {
      el.innerHTML = '<div class="empty">该分类下本期无条目。</div>';
      return;
    }
    el.innerHTML = list.map(itemHTML).join('');
  }

  function renderFilters(el, items, active, onPick) {
    var c = counts(items);
    var html = '<span class="lbl">档位</span>';
    html += '<button class="chip' + (active === 'all' ? ' on' : '') + '" data-k="all">全部<span class="n">' + c.total + '</span></button>';
    TIERS.forEach(function (t) {
      if (!c[t.key]) return;
      html += '<button class="chip' + (active === t.key ? ' on' : '') + '" data-k="' + t.key + '">' + t.label + '<span class="n">' + c[t.key] + '</span></button>';
    });
    el.innerHTML = html;
    el.querySelectorAll('.chip').forEach(function (b) {
      b.addEventListener('click', function () {
        el.querySelectorAll('.chip').forEach(function (x) { x.classList.remove('on'); });
        b.classList.add('on');
        onPick(b.getAttribute('data-k'));
      });
    });
  }

  function niceDate(s) {
    if (!s) return '';
    var p = String(s).split('-');
    if (p.length !== 3) return s;
    return p[0] + ' 年 ' + parseInt(p[1], 10) + ' 月 ' + parseInt(p[2], 10) + ' 日';
  }

  window.Site = {
    TIERS: TIERS,
    esc: esc,
    tierOf: tierOf,
    counts: counts,
    itemHTML: itemHTML,
    renderList: renderList,
    renderFilters: renderFilters,
    niceDate: niceDate
  };
})();
