/* 4F 包場試算（前台與 Apps Script 共用同一份）。
   R = 價目表物件（由 Apps Script 的 getRates 產生）：
   { p:{slotH,minSlots,mustP,ticket,ticketMin,depOrig,halfH,fullMul,otMul,setupMul,cleanFee,staffHr},
     tiers:[{min,max,price,staff}], ev:{規模:{seats,wc,ws,hc,hs,dep}}, rules:[...] }
   q = 方案：{mode:'原設施包場'|'撤場辦活動', day:'平日'|'假日', purpose:'商業'|'體育', size:'全場'|'中型'|'小型',
              people, dur(小時), setupH, staff(加派人數), extras:[...] }
   回傳 {L:[[項目,金額,計算方式]...], N:[註記...], t:合計, dep:保證金} */
function calcQuote(R, q) {
  var L = [], N = [], dep = 0, P = Number(q.people) || 0, h = Number(q.dur) || 0, p = R.p;
  var mny = function (n) { return Math.round(n).toLocaleString('en-US'); };
  var hh = function (x) { var a = Math.floor(x), m = x % 1 ? '30 分鐘' : ''; return (a ? a + ' 小時' : '') + m; };
  if (!h) { N.push('請先選擇使用時長'); return { L: L, N: N, t: 0, dep: 0 }; }
  if (q.mode === '撤場辦活動') {
    var e = R.ev[q.size];
    if (!e) { N.push('請選擇場地規模（全場／中型／小型）'); }
    else {
      var hol = q.day === '假日', sp = q.purpose === '體育';
      var base = e[(hol ? 'h' : 'w') + (sp ? 's' : 'c')], hr = base / p.halfH, tag = q.size + (hol ? '假日' : '平日') + (sp ? '體育' : '商業');
      var O = [[base + Math.max(0, h - p.halfH) * hr * p.otMul, tag + '半天 ' + mny(base) + (h > p.halfH ? ' + 超時 ' + hh(h - p.halfH) + ' × ' + mny(hr) + ' × ' + p.otMul : '')]];
      if (h > p.halfH) O.push([base * p.fullMul + Math.max(0, h - p.halfH * 2) * hr * p.otMul, tag + '整天 ' + mny(base) + ' × ' + p.fullMul + (h > p.halfH * 2 ? ' + 超時 ' + hh(h - p.halfH * 2) + ' × ' + mny(hr) + ' × ' + p.otMul : '')]);
      O.sort(function (a, b) { return a[0] - b[0]; });
      L.push(['4F 場租費・' + q.size, O[0][0], O[0][1]]);
      var sh = Number(q.setupH) || 0;
      if (sh) L.push(['4F 場佈／撤場', sh * hr * p.setupMul, hh(sh) + ' × ' + mny(hr) + ' × ' + p.setupMul]);
      if (e.seats && P > e.seats) N.push(q.size + '約 ' + e.seats + ' 席，人數超過，請改選較大規模');
      dep = e.dep;
    }
  } else {
    if (P && P < p.mustP) {
      var nt = Math.ceil(h * 60 / p.ticketMin);
      L.push(['4F 購票入場', P * p.ticket * nt, P + ' 人 × ' + mny(p.ticket) + ' × ' + nt + ' 場（每場 ' + p.ticketMin + ' 分鐘）']);
      N.push(p.mustP + ' 人以上才需要包場；' + (p.mustP - 1) + ' 人以下購票入場即可，也可以選擇包場');
    } else if (!P) { N.push('請先選擇人數'); }
    else {
      var t = null;
      for (var i = 0; i < R.tiers.length; i++) if (P >= R.tiers[i].min && P <= R.tiers[i].max) t = R.tiers[i];
      if (!t) N.push('超過 ' + R.tiers[R.tiers.length - 1].max + ' 人，由館方另行報價');
      else {
        var n = Math.max(p.minSlots, Math.ceil(h / p.slotH));
        L.push(['4F 原設施包場', n * t.price, (t.min === 1 ? t.max + ' 人以下' : t.min + '–' + t.max + ' 人') + '級距 ' + mny(t.price) + ' × ' + n + ' 節（每節 ' + hh(p.slotH) + '，含工作人員 ' + t.staff + ' 位）']);
        if (n * p.slotH > h) N.push('以 ' + n + ' 節（' + hh(n * p.slotH) + '）計');
        q._inc = t.staff;
        dep = p.depOrig;
      }
    }
  }
  var st = Number(q.staff) || 0;
  if (st) L.push(['加派工作人員', st * h * p.staffHr, st + ' 位 × ' + hh(h) + ' × ' + mny(p.staffHr) + (q._inc ? '（包場已含 ' + q._inc + ' 位）' : '')]);
  var ex = q.extras || [];
  if (ex.indexOf('餐飲') >= 0) L.push(['飲食清潔費', p.cleanFee, '飲用水以外的飲食']);
  var other = ex.filter(function (x) { return x !== '餐飲'; });
  if (other.length) N.push(other.join('、') + '：費用另計，館方報價時列出');
  if (dep) N.push('保證金 ' + mny(dep) + ' 元另收，不計入合計');
  for (var k = 0; k < L.length; k++) L[k][1] = Math.round(L[k][1]);
  return { L: L, N: N, t: L.reduce(function (a, l) { return a + l[1]; }, 0), dep: dep };
}
if (typeof module !== 'undefined') module.exports = { calcQuote: calcQuote };
