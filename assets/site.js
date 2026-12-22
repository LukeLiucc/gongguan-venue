/* 共用：API、3D 導覽溝通、詢價表單、查詢碼 */
(function () {
  var API = document.documentElement.dataset.api, $ = function (id) { return document.getElementById(id); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); };
  var mny = function (n) { return Math.round(Number(n) || 0).toLocaleString('en-US'); };
  var hh = function (h) { var a = Math.floor(h), m = h % 1 ? '30 分鐘' : ''; return (a ? a + ' 小時' : '') + m; };
  function toast(t) { var e = $('toast'); if (!e) return; e.textContent = t; e.classList.add('on'); clearTimeout(toast.t); toast.t = setTimeout(function () { e.classList.remove('on'); }, 2400); }
  function api(params) { var u = API + '?' + new URLSearchParams(params); return fetch(u).then(function (r) { return r.json(); }); }
  function post(body) { return fetch(API, { method: 'POST', body: JSON.stringify(body) }).then(function (r) { return r.json(); }); }
  window.GG = { api: api, post: post, esc: esc, mny: mny, hh: hh, toast: toast };

  /* 3D 導覽 iframe：樓層同步與「包場詢價」 */
  var fr = $('tour');
  addEventListener('message', function (e) {
    if (!fr || e.source !== fr.contentWindow || !e.data) return;
    if (e.data.type === 'quote') { var f = $('inquiry'); if (f) { f.scrollIntoView({ behavior: 'smooth' }); var n = $('f_note'); if (n && !n.value) n.value = '想玩：' + e.data.name; show(1); } else location.href = '/4f/#inquiry'; }
  });

  /* ---------- 詢價表單（只在 4F 頁） ---------- */
  var form = $('inquiry'); if (!form) return;
  var R = window.RATES, OPT = window.OPT;
  api({ action: 'rates' }).then(function (j) { if (j.ok) { R = j.rates; if (j.options && j.options['活動類型']) OPT.type = j.options['活動類型']; if (j.options && j.options['加購項目']) OPT.extra = j.options['加購項目']; chipsAll(); render(); } }).catch(function () { });

  var S = { mode: '原設施包場', day: '平日', purpose: '商業', size: '', people: 20, dur: 2, setupH: 0, staff: 0, extras: [], type: '', q: [], dates: [], wd: [], tp: [], budget: '', ctt: { wd: { on: true, a: 9, b: 18 }, hd: { on: false, a: 10, b: 18 } } };
  function chips(id, list, key, multi) {
    var el = $(id); if (!el) return; el.innerHTML = list.map(function (v) { return '<label class="chip"><input type="' + (multi ? 'checkbox' : 'radio') + '" name="' + id + '" value="' + esc(v) + '"><span>' + esc(v) + '</span></label>'; }).join('');
    el.querySelectorAll('input').forEach(function (i) { i.checked = multi ? S[key].indexOf(i.value) >= 0 : S[key] === i.value; });
    el.onchange = function () { S[key] = multi ? [].slice.call(el.querySelectorAll('input:checked')).map(function (i) { return i.value; }) : ((el.querySelector('input:checked') || {}).value || ''); render(); };
  }
  function quarters() { var d = new Date(), l = [], y = d.getFullYear(), q = Math.floor(d.getMonth() / 3) + 1; for (var i = 0; i < 6; i++) { l.push(y + ' Q' + q); if (++q > 4) { q = 1; y++; } } return l; }
  function chipsAll() {
    chips('c_mode', OPT.mode, 'mode'); chips('c_day', OPT.day, 'day'); chips('c_purpose', OPT.purpose, 'purpose'); chips('c_size', OPT.size, 'size');
    chips('c_extra', OPT.extra, 'extras', true); chips('c_type', OPT.type, 'type'); chips('c_q', quarters(), 'q', true); chips('c_wd', OPT.wd, 'wd', true); chips('c_tp', OPT.tp, 'tp', true); chips('c_budget', OPT.budget, 'budget');
  }
  chipsAll();
  function stepper(el, key, max) { el.innerHTML = '<button type="button" aria-label="減少">−</button><output>' + S[key] + '</output><button type="button" aria-label="增加">＋</button>'; var m = el.children[0], o = el.children[1], p = el.children[2]; m.onclick = function () { if (S[key] > 0) { S[key]--; o.value = S[key]; render(); } }; p.onclick = function () { if (S[key] < max) { S[key]++; o.value = S[key]; render(); } }; }
  document.querySelectorAll('.stp[data-k]').forEach(function (el) { stepper(el, el.dataset.k, +el.dataset.max || 10); });
  $('people').oninput = function (e) { S.people = +e.target.value; render(); };
  $('dur').oninput = function (e) { S.dur = +e.target.value; render(); };
  $('dateAdd').onclick = function () { var v = $('dateIn').value; if (v && S.dates.indexOf(v) < 0) { S.dates.push(v); S.dates.sort(); drawDates(); } $('dateIn').value = ''; };
  function drawDates() { $('dateL').innerHTML = S.dates.map(function (d, i) { return '<span>' + esc(d) + ' <button type="button" data-i="' + i + '" aria-label="移除">✕</button></span>'; }).join(''); }
  $('dateL').onclick = function (e) { var b = e.target.closest('button'); if (b) { S.dates.splice(+b.dataset.i, 1); drawDates(); } };
  /* 方便聯絡時間 */
  var hm = function (x) { return String(Math.floor(x)).padStart(2, '0') + ':' + (x % 1 ? '30' : '00'); }, CTN = { wd: '平日', hd: '假日' };
  $('ctg').innerHTML = Object.keys(CTN).map(function (k) { return '<div class="ctd card" data-k="' + k + '" style="margin:0"><label style="display:flex;gap:8px;align-items:center;font-weight:700"><input type="checkbox">' + CTN[k] + '<b style="margin-left:auto;color:var(--blue2)"></b></label><div class="rng"><span class="note">從</span><input type="range" min="0" max="24" step="0.5" data-e="a" aria-label="' + CTN[k] + '起"></div><div class="rng"><span class="note">到</span><input type="range" min="0" max="24" step="0.5" data-e="b" aria-label="' + CTN[k] + '迄"></div></div>'; }).join('');
  function ctDraw() { $('ctg').querySelectorAll('.ctd').forEach(function (el) { var c = S.ctt[el.dataset.k]; el.querySelector('input[type=checkbox]').checked = c.on; el.querySelectorAll('input[type=range]').forEach(function (r) { r.value = c[r.dataset.e]; r.disabled = !c.on; }); el.querySelector('b').textContent = c.on ? hm(c.a) + '–' + hm(c.b) : '不方便'; }); }
  $('ctg').addEventListener('input', function (e) { var el = e.target.closest('.ctd'); if (!el) return; var c = S.ctt[el.dataset.k]; if (e.target.type === 'checkbox') c.on = e.target.checked; else { c[e.target.dataset.e] = +e.target.value; if (c.a > c.b) { if (e.target.dataset.e === 'a') c.b = c.a; else c.a = c.b; } } ctDraw(); });
  var ctText = function () { return Object.keys(CTN).filter(function (k) { return S.ctt[k].on; }).map(function (k) { return CTN[k] + ' ' + hm(S.ctt[k].a) + '–' + hm(S.ctt[k].b); }).join('；'); };
  ctDraw();

  function plan() { return { mode: S.mode, day: S.day, purpose: S.purpose, size: S.size, people: S.people, dur: S.dur, setupH: S.setupH, staff: S.staff, extras: S.extras.slice() }; }
  function estHTML(E) { return '<h3>參考金額（未稅）</h3>' + E.L.map(function (l) { return '<div class="el"><div>' + esc(l[0]) + '<span class="f">' + esc(l[2]) + '</span></div><b>' + mny(l[1]) + '</b></div>'; }).join('') + '<div class="tot"><span>合計</span><b>NT$ ' + mny(E.t) + '</b></div>' + (E.N.length ? '<ul class="nt">' + E.N.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul>' : '') + '<p class="nt" style="padding:0">這是依現行價目的參考金額，正式報價以館方報價單為準。</p>'; }
  function render() {
    $('peopleV').textContent = S.people >= 100 ? '100 人以上' : S.people + ' 人'; $('durV').textContent = hh(S.dur);
    var ev = S.mode === '撤場辦活動'; $('ev4').hidden = !ev;
    var E = calcQuote(R, plan()); $('est').innerHTML = estHTML(E); var e2 = $('est2'); if (e2) e2.innerHTML = estHTML(E); form._E = E;
  }
  var step = 1;
  function show(n) { step = n; [1, 2, 3, 4].forEach(function (i) { $('s' + i).hidden = i !== n; }); var st = $('steps'); st.hidden = n > 3; [].forEach.call(st.children, function (s, i) { s.className = i + 1 === n ? 'on' : (i + 1 < n ? 'done' : ''); }); if (n === 3) drawSum(); form.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  var val = function (id) { return $(id).value.trim(); };
  function check(n) {
    if (n >= 2) { var E = form._E; if (!E.L.length && !/另行報價/.test(E.N.join())) { $('e1').textContent = E.N[0] || '請先完成選項'; return 1; } $('e1').textContent = ''; }
    if (n >= 3) { if (!val('name') || (!val('phone') && !val('email'))) { $('e2').textContent = '請填聯絡人，以及電話或 Email／LINE。'; return 2; } if (val('invTaxId') && !/^\d{8}$/.test(val('invTaxId'))) { $('e2').textContent = '統一編號請填 8 碼數字。'; return 2; } if (!$('agree').checked) { $('e2').textContent = '請勾選同意館方使用資料聯絡您。'; return 2; } $('e2').textContent = ''; }
    return n;
  }
  document.querySelectorAll('[data-go]').forEach(function (b) { b.onclick = function () { var n = +b.dataset.go; show(n > step ? check(n) : n); }; });
  function planText() { return S.mode + (S.mode === '撤場辦活動' ? '（' + (S.size || '規模未選') + '・' + S.purpose + (S.setupH ? '・場佈 ' + S.setupH + ' 小時' : '') + '）' : '') + '・' + S.day + (S.staff ? '・加派工作人員 ' + S.staff + ' 位' : ''); }
  function drawSum() {
    var rows = [['活動類型', S.type || '未選'], ['人數', $('peopleV').textContent], ['使用時長', hh(S.dur)], ['方案', planText()], ['加購項目', S.extras.join('、') || '無'], ['預計時間', [S.q.join('、'), S.dates.join('、'), S.wd.join('、'), S.tp.join('、')].filter(Boolean).join('｜') || '未定'], ['預算', S.budget || '未填'],
    ['聯絡人', val('name') + (val('org') ? '（' + val('org') + '）' : '')], ['電話', val('phone') || '—'], ['Email／LINE', val('email') || '—'], ['方便聯絡時間', ctText() || '—'], ['發票抬頭', val('invTitle') || '—'], ['統一編號', val('invTaxId') || '—'], ['備註', val('f_note') || '—']];
    $('sum').innerHTML = rows.map(function (r) { return '<dt>' + esc(r[0]) + '</dt><dd>' + esc(r[1]) + '</dd>'; }).join('');
  }
  $('submit').onclick = function () {
    var b = $('submit'); if (b.disabled) return; b.disabled = true; b.textContent = '送出中…'; $('e3').textContent = '';
    var d = { action: 'submit', name: val('name'), org: val('org'), phone: val('phone'), email: val('email'), contactTime: ctText(), invTitle: val('invTitle'), invTaxId: val('invTaxId'), type: S.type, people: S.people, dur: S.dur, plans: [plan()], quarters: S.q, dates: S.dates, weekdays: S.wd, timePrefs: S.tp, budget: S.budget, note: val('f_note'), website: $('website').value };
    post(d).then(function (r) { if (!r.ok) throw new Error(r.error || '送出失敗'); $('okId').textContent = r.id; $('okCode').textContent = r.code; $('okLink').href = '/quote/#' + r.code; show(4); }).catch(function (e) { b.disabled = false; b.textContent = '送出詢價'; $('e3').textContent = '送出失敗：' + e.message; });
  };
  render();
  if (location.hash === '#inquiry') setTimeout(function () { form.scrollIntoView(); }, 300);
})();
