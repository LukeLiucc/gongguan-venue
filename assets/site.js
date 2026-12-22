/* 共用：API、3D 導覽溝通、詢價需求單、查詢碼 */
(function () {
  var API = document.documentElement.dataset.api, $ = function (id) { return document.getElementById(id); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); };
  var mny = function (n) { return Math.round(Number(n) || 0).toLocaleString('en-US'); };
  var hh = function (h) { var a = Math.floor(h), m = h % 1 ? '30 分鐘' : ''; return (a ? a + ' 小時' : '') + m; };
  function toast(t) { var e = $('toast'); if (!e) return; e.textContent = t; e.classList.add('on'); clearTimeout(toast.t); toast.t = setTimeout(function () { e.classList.remove('on'); }, 2400); }
  function api(params) { var u = API + '?' + new URLSearchParams(params); return fetch(u).then(function (r) { return r.json(); }); }
  function post(body) { return fetch(API, { method: 'POST', body: JSON.stringify(body) }).then(function (r) { return r.json(); }); }
  window.GG = { api: api, post: post, esc: esc, mny: mny, hh: hh, toast: toast };

  /* 3D 導覽 iframe：「包場詢價」 */
  var fr = $('tour');
  addEventListener('message', function (e) {
    if (!fr || e.source !== fr.contentWindow || !e.data) return;
    if (e.data.type === 'quote') { var f = $('inquiry'); if (f) { f.scrollIntoView({ behavior: 'smooth' }); var n = $('f_note'); if (n && !n.value) n.value = '想玩：' + e.data.name; } else location.href = '/4f/#inquiry'; }
  });

  var R = window.RATES, OPT = window.OPT;
  /* ---------- 快速試算（價目表區） ---------- */
  var qk = $('quick');
  function quick() {
    if (!qk || !R) return;
    var p = +$('q_people').value || 0, E = calcQuote(R, { mode: '原設施包場', day: $('q_day').value, purpose: '商業', size: '', people: p, dur: +$('q_dur').value, setupH: 0, staff: 0, extras: [] });
    $('q_out').innerHTML = E.L.length ? '<b>NT$ ' + mny(E.t) + '</b><span>' + esc(E.L.map(function (l) { return l[0] + ' ' + mny(l[1]); }).join('＋')) + '</span>' : '<span>' + esc(E.N[0] || '') + '</span>';
  }
  if (qk) { ['q_people', 'q_dur', 'q_day'].forEach(function (i) { $(i).oninput = quick; $(i).onchange = quick; }); quick(); }

  /* ---------- 需求單（只在 4F 頁） ---------- */
  var form = $('inquiry'); if (!form) return;
  api({ action: 'rates' }).then(function (j) { if (j.ok) { R = j.rates; if (j.options && j.options['活動類型']) OPT.type = j.options['活動類型']; if (j.options && j.options['加購項目']) OPT.extra = j.options['加購項目']; chipsAll(); quick(); } }).catch(function () { });

  var S = { mode: '原設施包場', purpose: '商業', size: '', extras: [], type: '', q: [], wd: [], tp: [], budget: '', ct: [] };
  function chips(id, list, key, multi) {
    var el = $(id); if (!el) return; el.innerHTML = list.map(function (v) { return '<label class="chip"><input type="' + (multi ? 'checkbox' : 'radio') + '" name="' + id + '" value="' + esc(v) + '"><span>' + esc(v) + '</span></label>'; }).join('');
    el.querySelectorAll('input').forEach(function (i) { i.checked = multi ? S[key].indexOf(i.value) >= 0 : S[key] === i.value; });
    el.onchange = function () { S[key] = multi ? [].slice.call(el.querySelectorAll('input:checked')).map(function (i) { return i.value; }) : ((el.querySelector('input:checked') || {}).value || ''); $('ev4').hidden = S.mode !== '撤場辦活動'; };
  }
  function quarters() { var d = new Date(), l = [], y = d.getFullYear(), q = Math.floor(d.getMonth() / 3) + 1; for (var i = 0; i < 4; i++) { l.push(y + ' Q' + q); if (++q > 4) { q = 1; y++; } } return l; }
  function chipsAll() {
    chips('c_mode', OPT.mode.concat(['還不確定']), 'mode'); chips('c_purpose', OPT.purpose, 'purpose'); chips('c_size', OPT.size, 'size');
    chips('c_extra', OPT.extra, 'extras', true); chips('c_type', OPT.type, 'type'); chips('c_q', quarters(), 'q', true); chips('c_wd', OPT.wd, 'wd', true); chips('c_tp', OPT.tp, 'tp', true); chips('c_budget', OPT.budget, 'budget'); chips('c_ct', ['上午', '下午', '晚上', '都可以'], 'ct', true);
  }
  chipsAll();
  var val = function (id) { return ($(id).value || '').trim(); };
  var isHd = function (d) { if (!d) return false; var w = new Date(d + 'T00:00:00').getDay(); return w === 0 || w === 6; };
  function plan() {
    var dates = [val('d1'), val('d2')].filter(Boolean), day = dates.length ? (dates.some(isHd) ? '假日' : '平日') : '平日';
    return { mode: S.mode === '還不確定' ? '原設施包場' : S.mode, day: day, purpose: S.purpose, size: S.size, people: +val('people') || 0, dur: +val('dur') || 2, setupH: 0, staff: 0, extras: S.extras.slice() };
  }
  $('submit').onclick = function () {
    var b = $('submit'), err = $('e1'); if (b.disabled) return; err.textContent = '';
    if (!S.type) return err.textContent = '請選活動類型。';
    if (!(+val('people') > 0)) return err.textContent = '請填預計人數。';
    if (!val('d1') && !S.q.length && !S.wd.length) return err.textContent = '請填第一希望日期，或先選預計季度／星期。';
    if (!val('name') || !val('org') || !val('phone') || !val('email')) return err.textContent = '請填聯絡人、單位／公司、電話與 Email。';
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val('email'))) return err.textContent = 'Email 格式不對，請再確認。';
    if (val('invTaxId') && !/^\d{8}$/.test(val('invTaxId'))) return err.textContent = '統一編號請填 8 碼數字。';
    if (!$('agree').checked) return err.textContent = '請勾選同意館方使用資料聯絡您。';
    b.disabled = true; b.textContent = '送出中…';
    var note = (S.mode === '還不確定' ? '【使用方式還不確定】' : '') + (val('dur') === '0' ? '【時數未定】' : '') + val('f_note');
    var d = { action: 'submit', name: val('name'), org: val('org'), phone: val('phone'), email: val('email'), contactTime: S.ct.join('、'), invTitle: val('invTitle'), invTaxId: val('invTaxId'), type: S.type, people: +val('people'), dur: +val('dur') || 0, plans: [plan()], quarters: S.q, dates: [val('d1'), val('d2')].filter(Boolean), weekdays: S.wd, timePrefs: S.tp, budget: S.budget, note: note, website: $('website').value };
    post(d).then(function (r) { if (!r.ok) throw new Error(r.error || '送出失敗'); $('okId').textContent = r.id; form.querySelector('.lay').hidden = true; $('s4').hidden = false; form.scrollIntoView({ behavior: 'smooth', block: 'start' }); }).catch(function (e) { b.disabled = false; b.textContent = '送出需求單'; err.textContent = '送出失敗：' + e.message; });
  };
  if (location.hash === '#inquiry') setTimeout(function () { form.scrollIntoView(); }, 300);
})();
