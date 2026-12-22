# -*- coding: utf-8 -*-
import json, os, html, datetime, sys
sys.path.insert(0, os.path.dirname(__file__))
from content import *
ROOT = os.path.join(os.path.dirname(__file__), '..')
E = html.escape
TODAY = datetime.date.today().isoformat()

def head(title, desc, path, ld=None, noindex=False, extra=''):
    url = SITE + path
    og = SITE + '/tour/' + ('racing' if path in ('/', '/4f/') else {'/3f/': 'ski', '/2f/': 'gym', '/pool/': 'pool'}.get(path, 'racing')) + '.jpg'
    return f'''<!DOCTYPE html>
<html lang="zh-Hant-TW" data-api="{API}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
{'<meta name="robots" content="noindex,nofollow">' if noindex else ''}
<meta property="og:type" content="website"><meta property="og:site_name" content="{E(VENUE['name'])}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{og}"><meta property="og:locale" content="zh_TW">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230a2350'/%3E%3Ccircle cx='16' cy='16' r='8' fill='%238dc63f'/%3E%3C/svg%3E">
<link rel="stylesheet" href="/assets/site.css">
{''.join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in (ld or []))}
{extra}
</head><body>'''

def nav(cur):
    links = [('/', '首頁'), ('/4f/', '4F 虛擬賽場'), ('/3f/', '3F 特訓場'), ('/2f/', '2F 體能基地'), ('/pool/', '游泳館'), ('/quote/', '查詢報價單')]
    a = ''.join(f'<a href="{p}"{" class=on" if p == cur else ""}>{t}</a>' for p, t in links)
    return f'''<header class="top"><div class="wrap"><a class="brand" href="/">公館運動館<small>TAIPEI GONGGUAN SPORTS CENTER</small></a>
<nav class="menu" aria-label="主選單">{a}<a class="cta" href="/4f/#inquiry">4F 包場詢價</a></nav></div></header>'''

def footer():
    return f'''<footer><div class="wrap"><b style="color:#fff">{VENUE['name']}</b>｜{VENUE['company']}<br>{VENUE['address']}｜電話 <a href="tel:{VENUE['phone'].replace('-', '')}">{VENUE['phone']}</a>｜<a href="mailto:{VENUE['email']}">{VENUE['email']}</a>｜LINE {VENUE['line']}｜{VENUE['hours']}<br>
<a href="{VENUE['site']}" rel="noopener">場館官網</a>・<a href="/4f/#price">4F 包場價目</a>・<a href="/quote/">查詢報價單</a></div></footer>
<div id="toast" class="toast" role="status"></div>
<script src="/assets/calc.js"></script><script src="/assets/site.js"></script></body></html>'''

def tour(key, h1, lead):
    return f'''<div class="hero"><div class="wrap"><h1>{E(h1)}</h1><p class="lead">{E(lead)}</p></div>
<div class="tourbox"><iframe id="tour" src="/tour/#{key}" title="{E(h1)} 3D 立體導覽" loading="eager" allow="fullscreen"></iframe></div>
<div class="tourhint">拖曳旋轉、滑動縮放；點設備會飛過去並顯示照片與介紹。左上角可切換樓層。</div></div>'''

def items_html(f, with_quote):
    out = []
    for it in f['items']:
        acts = f'<div class="acts"><a class="btn s" href="/4f/#inquiry">包場詢價</a><a class="btn s o" href="/tour/#4f" target="_blank" rel="noopener">看 3D 位置</a></div>' if with_quote else ''
        qty = f'<span class="qty">{E(it["qty"])}</span>' if it.get('qty') else ''
        img = f'<img src="/tour/{it["id"]}.jpg" alt="{E(VENUE["name"])} {E(f["tab"])} {E(it["n"])}" loading="lazy" width="900" height="600">' if os.path.exists(os.path.join(ROOT, 'tour', it['id'] + '.jpg')) else '<div style="aspect-ratio:3/2;background:linear-gradient(135deg,#0d2c63,#143a78)"></div>'
        out.append(f'<article class="item" id="{it["id"]}">{img}<div class="b"><h3>{E(it["n"])}</h3><p class="en">{E(it["e"])}</p>{qty}<ul>{"".join("<li>" + E(d) + "</li>" for d in it["d"])}</ul>{acts}</div></article>')
    return '<div class="grid">' + ''.join(out) + '</div>'

def venue_ld():
    return {"@context": "https://schema.org", "@type": "SportsActivityLocation", "name": VENUE['name'], "url": SITE + "/", "telephone": "+886-2-2366-0285", "email": VENUE['email'],
            "address": {"@type": "PostalAddress", "streetAddress": "思源街1號", "addressLocality": "中正區", "addressRegion": "臺北市", "postalCode": "100", "addressCountry": "TW"},
            "geo": {"@type": "GeoCoordinates", "latitude": VENUE['lat'], "longitude": VENUE['lng']},
            "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "06:00", "closes": "22:00"}],
            "parentOrganization": {"@type": "Organization", "name": VENUE['company']}, "sameAs": [VENUE['site']], "image": SITE + "/tour/racing.jpg"}

def faq_ld():
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}

def crumbs(path, name):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "公館運動館", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": name, "item": SITE + path}]}

def offers_ld():
    return {"@context": "https://schema.org", "@type": "Product", "name": "公館運動館 4F 虛擬賽場包場", "description": "4F 原設施包場，每節 2 小時，依人數級距計價，含館方工作人員。", "image": SITE + "/tour/racing.jpg", "brand": {"@type": "Organization", "name": VENUE['company']},
            "offers": [{"@type": "Offer", "name": f"{t['min']}–{t['max']} 人 每節 2 小時", "price": t['price'], "priceCurrency": "TWD", "url": SITE + "/4f/#price", "availability": "https://schema.org/InStock"} for t in RATES['tiers']]}

def faq_html():
    return '<div class="faq">' + ''.join(f'<details><summary>{E(q)}</summary><p>{E(a)}</p></details>' for q, a in FAQ) + '</div>'

def info_html():
    return f'''<div class="info"><div><b>地址</b>{VENUE['address']}<br>捷運公館站步行可達</div><div><b>包場專線</b><a href="tel:0223660285">{VENUE['phone']}</a><br>{VENUE['hours']}</div><div><b>Email／LINE</b><a href="mailto:{VENUE['email']}">{VENUE['email']}</a><br>LINE 官方帳號 {VENUE['line']}</div><div><b>官網</b><a href="{VENUE['site']}" rel="noopener">tgsc.landseedsports.com</a><br>課程、票價與最新公告</div></div>
<iframe class="map" style="margin-top:18px" loading="lazy" title="公館運動館地圖" src="https://www.google.com/maps?q={VENUE['lat']},{VENUE['lng']}&z=16&output=embed"></iframe>'''

def price_html():
    p = RATES['p']; tiers = RATES['tiers']; ev = RATES['ev']
    t1 = ''.join(f'<tr><td>{("%d 人以下" % t["max"]) if t["min"] == 1 else "%d–%d 人" % (t["min"], t["max"])}</td><td class="n">{t["price"]:,}</td><td class="n">{t["staff"]} 位</td></tr>' for t in tiers)
    t2 = ''.join(f'<tr><td>{k}</td><td class="n">{v["seats"]}</td><td class="n">{v["wc"]:,}</td><td class="n">{v["ws"]:,}</td><td class="n">{v["hc"]:,}</td><td class="n">{v["hs"]:,}</td><td class="n">{v["dep"]:,}</td></tr>' for k, v in ev.items())
    return f'''<div class="pricegrid">
<div><h3>原設施包場 <small class="note">每節 {p['slotH']} 小時</small></h3><div class="tw"><table class="price"><tr><th>人數</th><th class="n">每節價格</th><th class="n">含工作人員</th></tr>{t1}<tr><td>超過 {tiers[-1]['max']} 人</td><td colspan="2">由館方另行報價</td></tr></table></div>
<p class="note">{p['mustP']} 人以上須包場；{p['mustP'] - 1} 人以下可購票入場（每人每場 {p['ticketMin']} 分鐘 {p['ticket']} 元）。保證金 {p['depOrig']:,} 元另收。加派工作人員每人每小時 {p['staffHr']} 元。</p></div>
<div><h3>撤場辦活動（場租費） <small class="note">半天 {p['halfH']} 小時</small></h3><div class="tw"><table class="price"><tr><th>規模</th><th class="n">席次</th><th class="n">平日商業</th><th class="n">平日體育</th><th class="n">假日商業</th><th class="n">假日體育</th><th class="n">保證金</th></tr>{t2}</table></div>
<p class="note">整天 = 半天 × {p['fullMul']}；超時以時價（半天 ÷ {p['halfH']}）× {p['otMul']} 計；場佈與撤場時段以時價 × {p['setupMul']} 計。飲用水以外的飲食加收清潔費 {p['cleanFee']:,} 元。</p></div></div>
<h3 style="margin-top:22px">租借須知</h3><ol class="rules">{''.join('<li>' + E(r) + '</li>' for r in RATES['rules'])}</ol>'''

OPT = {"mode": ["原設施包場", "撤場辦活動"], "size": ["全場", "中型", "小型"], "purpose": ["商業", "體育"], "day": ["平日", "假日"],
       "extra": ["餐飲", "場佈", "看板／背板", "保險", "闖關活動", "活動主持", "攝影師"], "type": ["企業團建／尾牙", "家庭日", "學校／校外教學", "社團／協會", "生日／派對", "比賽／賽事", "旅行社團體", "拍攝／媒體", "其他"],
       "wd": ["週一", "週二", "週三", "週四", "週五", "週六", "週日", "平日皆可", "週末皆可"], "tp": ["上午", "中午", "下午", "晚上", "全天"], "budget": ["1 萬以下", "1–3 萬", "3–5 萬", "5–10 萬", "10 萬以上", "不確定"]}

def form_html():
    return f'''<section id="inquiry"><div class="wrap"><h2>4F 包場線上詢價</h2><p class="sub">選好需求就能看到參考金額；送出後館方 2 個工作天內聯絡，正式報價單完成可用查詢碼下載。</p>
<script>window.RATES={json.dumps(RATES, ensure_ascii=False)};window.OPT={json.dumps(OPT, ensure_ascii=False)};</script>
<div class="steps" id="steps"><span>1 選擇需求</span><span>2 時間與聯絡</span><span>3 確認送出</span></div>
<div id="s1"><div class="lay"><div>
 <div class="card"><h3>使用方式</h3><div class="chips" id="c_mode"></div>
  <div class="lbl">參加人數</div><div class="rng"><input type="range" id="people" min="1" max="100" value="20" aria-label="參加人數"><b id="peopleV"></b></div>
  <div class="lbl">使用時長 <small>（每格 30 分鐘）</small></div><div class="rng"><input type="range" id="dur" min="0.5" max="16" step="0.5" value="2" aria-label="使用時長"><b id="durV"></b></div>
  <div class="lbl">日別</div><div class="chips" id="c_day"></div>
  <div id="ev4" hidden><div class="lbl">場地規模</div><div class="chips" id="c_size"></div><div class="lbl">活動性質</div><div class="chips" id="c_purpose"></div><div class="lbl">場佈／撤場時數 <small>（時價 × 0.5）</small></div><span class="stp" data-k="setupH" data-max="12"></span></div>
  <div class="lbl">加派工作人員 <small>（包場已含人數以外，每人每小時 500）</small></div><span class="stp" data-k="staff" data-max="10"></span>
  <div class="lbl">活動類型</div><div class="chips" id="c_type"></div>
  <div class="lbl">加購項目 <small>（餐飲加收清潔費 5,000；其他項目館方報價時列出）</small></div><div class="chips" id="c_extra"></div></div>
</div><aside class="est" id="est"></aside></div>
<div class="err" id="e1"></div><div class="cta"><button class="btn" data-go="2" type="button">下一步：時間與聯絡 →</button></div></div>
<div id="s2" hidden><div class="card"><h3>預計使用時間 <small class="note">（可複選，不確定可略過）</small></h3>
  <div class="lbl">預計季度</div><div class="chips" id="c_q"></div>
  <div class="lbl">指定日期</div><div style="display:flex;gap:8px"><input type="date" id="dateIn" style="max-width:220px" aria-label="指定日期"><button class="btn o" type="button" id="dateAdd">加入</button></div><div class="dchips" id="dateL"></div>
  <div class="lbl">星期偏好</div><div class="chips" id="c_wd"></div><div class="lbl">時段偏好</div><div class="chips" id="c_tp"></div><div class="lbl">預算</div><div class="chips" id="c_budget"></div></div>
 <div class="card"><h3>聯絡資料</h3><div class="two">
  <div><div class="lbl">聯絡人 <span class="req">*</span></div><input type="text" id="name" maxlength="50" autocomplete="name"></div>
  <div><div class="lbl">單位／公司</div><input type="text" id="org" maxlength="80" autocomplete="organization"></div>
  <div><div class="lbl">電話 <span class="req">*</span> <small>（電話或 Email／LINE 擇一）</small></div><input type="tel" id="phone" maxlength="30" autocomplete="tel"></div>
  <div><div class="lbl">Email／LINE ID</div><input type="text" id="email" maxlength="100" autocomplete="email"></div></div>
  <div class="lbl">方便聯絡時間</div><div class="two" id="ctg"></div>
  <div class="lbl">其他需求或備註</div><textarea id="f_note" maxlength="1000" placeholder="例如：需要音響、想安排闖關活動、預計 10 點進場…"></textarea>
  <input class="hp" type="text" id="website" tabindex="-1" autocomplete="off" aria-hidden="true"></div>
 <div class="card"><h3>發票資訊 <small class="note">（需要開立公司發票再填）</small></h3><div class="two"><div><div class="lbl">發票抬頭</div><input type="text" id="invTitle" maxlength="80"></div><div><div class="lbl">統一編號</div><input type="text" id="invTaxId" maxlength="8" inputmode="numeric" placeholder="8 碼數字"></div></div>
  <label style="display:flex;gap:8px;margin-top:14px;font-size:14px;align-items:flex-start"><input type="checkbox" id="agree" style="margin-top:5px"> 我同意{VENUE['name']}使用以上資料與我聯絡並提供報價。</label></div>
 <div class="err" id="e2"></div><div class="cta"><button class="btn o" data-go="1" type="button">← 上一步</button><button class="btn" data-go="3" type="button">下一步：確認 →</button></div></div>
<div id="s3" hidden><div class="lay"><div class="card"><h3>請確認詢價內容</h3><dl class="sum" id="sum"></dl></div><aside class="est" id="est2"></aside></div>
 <div class="err" id="e3"></div><div class="cta"><button class="btn o" data-go="2" type="button">← 修改</button><button class="btn g" id="submit" type="button">送出詢價</button></div></div>
<div id="s4" hidden><div class="done"><h3 style="color:var(--blue2);font-size:24px;margin:0 0 6px">已收到您的詢價</h3><p>詢問編號 <b id="okId"></b></p><p>請保存查詢碼，正式報價單完成後可用它下載：</p><div class="code" id="okCode"></div>
 <p><a class="btn o" id="okLink" href="/quote/">前往查詢頁</a></p><p class="note">館方會在 2 個工作天內與您聯絡。有填 Email 的話，查詢碼也會寄到您的信箱。</p></div></div>
</div></section>'''

def write(path, s):
    full = os.path.join(ROOT, path.lstrip('/'))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(s)

# ---------- 首頁 ----------
home_title = "公館運動館｜3D 場館導覽、4F 虛擬運動包場與企業團建場地"
home_desc = "臺北市公館運動館 3D 立體導覽：4F 虛擬賽場、3F 運動特訓場、2F 體能基地、游泳館。4F 賽車模擬器、電競基地等九項虛擬運動可整層包場，企業團建、家庭日、校外教學線上試算與詢價。"
fc = ''.join(f'<a class="fc" href="{f["path"]}"><img src="/tour/{f["hero"]}.jpg" alt="{E(f["name"])}" loading="lazy"><span class="tag">{E(f["tab"])}</span><div class="t"><b>{E(f["name"])}</b><span>{E(f["en"])}・{len(f["items"])} 個區域</span></div></a>' for f in FLOORS)
f4 = FLOORS[0]
home = head(home_title, home_desc, '/', [venue_ld(), faq_ld()]) + nav('/') + tour('4f', '公館運動館 3D 場館導覽', '4F 虛擬賽場、3F 運動特訓場、2F 體能基地、游泳館，先在線上走一圈。4F 九項虛擬運動與電競基地可以整層包場，企業團建、家庭日、校外教學都適合。') + f'''
<section><div class="wrap"><h2>四個樓層，先在線上走一圈</h2><p class="sub">點樓層進去看設備介紹與 3D 位置。只有 4F 開放線上試算與包場詢價。</p><div class="floors">{fc}</div></div></section>
<section class="alt"><div class="wrap"><h2>4F 虛擬賽場包場</h2><p class="sub">{E(f4['intro'])}</p>{items_html(f4, True)}<div class="cta" style="justify-content:center;margin-top:26px"><a class="btn g" href="/4f/#inquiry">4F 包場線上詢價</a><a class="btn o" href="/4f/#price">看包場價目</a></div></div></section>
<section><div class="wrap"><h2>常見問題</h2><p class="sub">包場人數、餐飲、付款與取消規定。</p>{faq_html()}</div></section>
<section class="alt"><div class="wrap"><h2>場館資訊與交通</h2><p class="sub">{E(VENUE['name'])}由{E(VENUE['company'])}營運。</p>{info_html()}</div></section>''' + footer()
write('/index.html', home)

# ---------- 樓層頁 ----------
for f in FLOORS:
    is4 = f['key'] == '4f'
    ld = [crumbs(f['path'], f['name'])]
    if is4: ld += [offers_ld(), faq_ld()]
    body = head(f['title'] + '｜公館運動館', f['desc'], f['path'], ld) + nav(f['path']) + tour(f['key'], f['name'] + '｜' + f['en'], f['intro'])
    body += f'<section><div class="wrap"><h2>{E(f["tab"])} 設備與區域</h2><p class="sub">{len(f["items"])} 個區域，點「看 3D 位置」會在導覽裡飛到該區。</p>{items_html(f, is4)}</div></section>' if is4 else f'<section><div class="wrap"><h2>{E(f["tab"])} 設備與區域</h2><p class="sub">{len(f["items"])} 個區域。</p>{items_html(f, False)}<div class="callout" style="margin-top:22px"><b>{E(f["tab"])} 場地租借</b>：請電洽 <a href="tel:0223660285">{VENUE["phone"]}</a>（{VENUE["hours"]}），或改看 <a href="/4f/">4F 虛擬賽場</a>的線上包場。</div></div></section>'
    if is4:
        body += f'<section class="alt" id="price"><div class="wrap"><h2>4F 包場價目</h2><p class="sub">未稅價。頁面載入後會以館方最新價目表為準。</p>{price_html()}</div></section>' + form_html() + f'<section class="alt"><div class="wrap"><h2>常見問題</h2>{faq_html()}</div></section>'
    body += f'<section><div class="wrap"><h2>場館資訊與交通</h2>{info_html()}</div></section>' + footer()
    write(f['path'] + 'index.html', body)

# ---------- 查詢頁 ----------
q = head("查詢報價單｜公館運動館包場", "輸入 8 碼查詢碼，查看包場詢問的處理進度並下載正式報價單 PDF。", '/quote/', [crumbs('/quote/', '查詢報價單')]) + nav('/quote/') + f'''
<section><div class="wrap" style="max-width:600px"><h2>查詢報價單</h2><p class="sub">輸入送出詢價時拿到的 8 碼查詢碼。</p>
<div class="card"><div class="lbl">查詢碼</div><div style="display:flex;gap:8px"><input type="text" id="codeIn" maxlength="8" style="text-transform:uppercase;letter-spacing:3px" autocomplete="off" aria-label="查詢碼"><button class="btn" type="button" id="check">查詢</button></div><div id="res" style="margin-top:16px"></div></div>
<p class="note">找不到查詢碼？請來電 {VENUE['phone']} 或寫信到 {VENUE['email']}，告訴我們聯絡人姓名即可。</p></div></section>
<script>
(function(){{var $=function(i){{return document.getElementById(i)}};var API="{API}";
function lookup(){{var c=$('codeIn').value.toUpperCase().trim();if(!/^[A-Z0-9]{{8}}$/.test(c)){{$('res').innerHTML='<div class="err">請輸入 8 碼查詢碼。</div>';return}}$('check').disabled=true;$('res').textContent='查詢中…';
 fetch(API+'?action=quote&code='+c).then(function(r){{return r.json()}}).then(function(r){{$('check').disabled=false;if(!r.ok||!r.found){{$('res').innerHTML='<div class="err">找不到這個查詢碼，請確認後再試。</div>';return}}
  var q=r.quote,d=function(s){{return s?String(s).slice(0,10):''}};
  $('res').innerHTML='<p>詢問編號 <b>'+r.id+'</b>｜聯絡人 '+r.name+'</p><p>目前狀態：<span class="st">'+(r.status||'處理中')+'</span></p>'+(q?'<p>報價單 <b>'+q.no+'</b>（第 '+q.version+' 版）｜含稅總計 NT$ '+Number(q.total).toLocaleString()+'｜有效期至 '+d(q.validUntil)+'</p><div class="cta" style="justify-content:flex-start"><a class="btn g" href="'+API+'?action=pdf&code='+c+'&v='+q.version+'" target="_blank" rel="noopener">下載報價單 PDF</a></div>':'<p class="note">報價單準備中，完成後即可在這裡下載。</p>')}}).catch(function(){{$('check').disabled=false;$('res').innerHTML='<div class="err">查詢失敗，請稍後再試。</div>'}})}}
$('check').onclick=lookup;$('codeIn').onkeydown=function(e){{if(e.key==='Enter')lookup()}};var h=location.hash.replace('#','').replace('quote=','');if(/^[A-Za-z0-9]{{8}}$/.test(h)){{$('codeIn').value=h.toUpperCase();lookup()}}}})();
</script>''' + footer()
write('/quote/index.html', q)

# ---------- sitemap / robots / 404 / CNAME ----------
pages = ['/', '/4f/', '/3f/', '/2f/', '/pool/', '/quote/']
write('/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod><priority>{"1.0" if p in ("/", "/4f/") else "0.7"}</priority></url>' for p in pages) + '</urlset>\n')
write('/robots.txt', f'User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /tour/\nSitemap: {SITE}/sitemap.xml\n')
write('/CNAME', SITE.replace('https://', '') + '\n')
write('/404.html', head('找不到頁面｜公館運動館', '這個頁面不存在。', '/404.html', noindex=True) + nav('') + '<section><div class="wrap" style="text-align:center"><h2>找不到這個頁面</h2><p class="sub">可能是網址打錯或頁面已移動。</p><a class="btn" href="/">回首頁</a> <a class="btn o" href="/4f/">4F 虛擬賽場</a></div></section>' + footer())
print('built', len(pages) + 1, 'pages')
