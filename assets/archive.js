/* 归档页：读取 archive/index.json，点击某期按需载入 archive/<date>.js */
(function () {
  var listEl = document.getElementById('arc-list');
  var S = window.Site;

  function scriptLoad(src) {
    return new Promise(function (resolve, reject) {
      var s = document.createElement('script');
      s.src = src;
      s.async = true;
      s.onload = resolve;
      s.onerror = function () { reject(new Error('load fail: ' + src)); };
      document.head.appendChild(s);
    });
  }

  function detailHTML(D) {
    var items = D.items || [];
    var c = S.counts(items);
    var head = '<div class="lede" style="margin:22px 0 16px;">' +
      '<span class="tag">' + S.esc(D.meta && D.meta.scanDate) + ' 期结论</span>' +
      '<p>' + S.esc(D.summary || '—') + '</p></div>';
    var bars = '<p class="note" style="margin:0 0 14px;">本期 ' + c.total + ' 条 · 强命中 ' + c.strong +
      ' · 政策侧 ' + c.policy + ' · 边缘 ' + c.edge + ' · 背景 ' + c.background + '</p>';
    return head + bars + '<div class="list">' + items.map(S.itemHTML).join('') + '</div>';
  }

  function toggle(row, date) {
    var next = row.nextElementSibling;
    if (next && next.classList.contains('arc-detail')) {
      next.remove();
      return;
    }
    document.querySelectorAll('.arc-detail').forEach(function (n) { n.remove(); });
    var box = document.createElement('div');
    box.className = 'arc-detail';
    box.innerHTML = '<div class="empty">载入中…</div>';
    row.parentNode.insertBefore(box, row.nextSibling);

    window.ARCHIVE_DATA = null;
    scriptLoad('archive/' + date + '.js').then(function () {
      var D = window.ARCHIVE_DATA;
      box.innerHTML = D ? detailHTML(D) : '<div class="empty">该期数据载入失败。</div>';
    }).catch(function () {
      box.innerHTML = '<div class="empty">该期归档文件缺失：archive/' + S.esc(date) + '.js</div>';
    });
  }

  fetch('archive/index.json', { cache: 'no-store' })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (idx) {
      var list = (idx.items || []).slice().sort(function (a, b) {
        return a.date < b.date ? 1 : -1;
      });

      if (!list.length) {
        listEl.innerHTML = '<div class="empty">还没有归档。自动化任务首次运行后会生成第一期。</div>';
        return;
      }

      var totalItems = 0, totalStrong = 0;
      list.forEach(function (x) { totalItems += (x.total || 0); totalStrong += (x.strong || 0); });
      document.getElementById('a-count').innerHTML = list.length + ' <small>期</small>';
      document.getElementById('a-items').innerHTML = totalItems + ' <small>条</small>';
      document.getElementById('a-latest').textContent = S.niceDate(list[0].date);

      var groups = {};
      list.forEach(function (x) {
        var m = String(x.date).slice(0, 7);
        (groups[m] = groups[m] || []).push(x);
      });

      var html = '';
      Object.keys(groups).sort().reverse().forEach(function (m) {
        var p = m.split('-');
        html += '<div class="month"><h2>' + p[0] + ' 年 ' + parseInt(p[1], 10) + ' 月</h2>';
        groups[m].forEach(function (x) {
          html += '<a class="arc-row" href="#' + S.esc(x.date) + '" data-date="' + S.esc(x.date) + '">' +
            '<span class="d">' + S.esc(x.date) + '</span>' +
            '<span class="m">' + S.esc(x.summary || '') + '</span>' +
            '<span class="badge">强命中 ' + (x.strong || 0) + ' / ' + (x.total || 0) + '</span>' +
            '<span class="go">展开 ▾</span>' +
          '</a>';
        });
        html += '</div>';
      });
      listEl.innerHTML = html;

      listEl.addEventListener('click', function (e) {
        var a = e.target.closest('.arc-row');
        if (!a) return;
        e.preventDefault();
        toggle(a, a.getAttribute('data-date'));
      });

      var h = location.hash.replace('#', '');
      if (h) {
        var row = listEl.querySelector('.arc-row[data-date="' + h + '"]');
        if (row) { row.scrollIntoView({ block: 'center' }); toggle(row, h); }
      }
    })
    .catch(function () {
      listEl.innerHTML = '<div class="empty">archive/index.json 读取失败，请检查部署是否完整。</div>';
    });
})();
