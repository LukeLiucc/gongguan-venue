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
    links = [('/', '首頁'), ('/4f/', '4F 包場'), ('/quote/', '查詢報價單')]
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
<div class="tourhint">拖曳旋轉、滑動縮放；點設備會飛過去並顯示照片與介紹。導覽左上角可切換樓層，4F 設備卡片有「包場詢價」。</div></div>'''

def items_html(f, with_quote):
    out = []
    for it in f['items']:
        acts = f'<div class="acts"><a class="btn s" href="/4f/#inquiry">包場詢價</a><a class="btn s o" href="/tour/#4f" target="_blank" rel="noopener">看 3D 位置</a></div>' if with_quote else ''
        qty = f'<span class="qty">{E(it["qty"])}</span>' if it.get('qty') else ''
        img = f'<img src="/tour/{it["id"]}.jpg" alt="{E(VENUE["name"])} {E(f["tab"])} {E(it["n"])}" loading="lazy">' if os.path.exists(os.path.join(ROOT, 'tour', it['id'] + '.jpg')) else '<div class="ph"></div>'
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
<div class="card" id="quick" style="margin-top:22px"><h3>快速試算 <small class="note">（原設施包場，未稅）</small></h3><div class="qrow"><label>人數 <input type="number" id="q_people" min="1" max="999" value="20"></label><label>時數 <select id="q_dur"><option value="2">2 小時</option><option value="4">4 小時</option><option value="6">6 小時</option><option value="8">8 小時</option></select></label><label>日別 <select id="q_day"><option>平日</option><option>假日</option></select></label><div id="q_out" class="qout"></div></div></div>
<h3 style="margin-top:22px">租借須知</h3><ol class="rules">{''.join('<li>' + E(r) + '</li>' for r in RATES['rules'])}</ol>'''

OPT = {"mode": ["原設施包場", "撤場辦活動"], "size": ["全場", "中型", "小型"], "purpose": ["商業", "體育"], "day": ["平日", "假日"],
       "extra": ["餐飲", "場佈", "看板／背板", "保險", "闖關活動", "活動主持", "攝影師"], "type": ["企業團建／尾牙", "家庭日", "學校／校外教學", "社團／協會", "生日／派對", "比賽／賽事", "旅行社團體", "拍攝／媒體", "其他"],
       "wd": ["週一", "週二", "週三", "週四", "週五", "週六", "週日", "平日皆可", "週末皆可"], "tp": ["上午", "中午", "下午", "晚上", "全天"], "budget": ["1 萬以下", "1–3 萬", "3–5 萬", "5–10 萬", "10 萬以上", "不確定"]}

def form_html():
    return f"""<section id="inquiry"><div class="wrap"><h2>4F 包場需求單</h2><p class="sub">填好需求送出，館方 2 個工作天內與您聯絡確認檔期並提供正式報價；報價單完成後可用查詢碼下載。</p>
<script>window.RATES={json.dumps(RATES, ensure_ascii=False)};window.OPT={json.dumps(OPT, ensure_ascii=False)};</script>
<div class="lay"><div>
 <div class="card"><h3>1 活動內容</h3>
  <div class="lbl">活動類型 <span class="req">*</span></div><div class="chips" id="c_type"></div>
  <div class="two"><div><div class="lbl">預計人數 <span class="req">*</span></div><input type="number" id="people" min="1" max="999" inputmode="numeric" placeholder="例：40"></div>
  <div><div class="lbl">預計使用時數</div><select id="dur"><option value="2">2 小時（一節）</option><option value="4">4 小時（兩節）</option><option value="6">6 小時（半天）</option><option value="8">8 小時</option><option value="12">整天</option><option value="0">還不確定</option></select></div></div>
  <div class="lbl">使用方式</div><div class="chips" id="c_mode"></div>
  <div id="ev4" hidden><div class="lbl">活動規模</div><div class="chips" id="c_size"></div><div class="lbl">活動性質</div><div class="chips" id="c_purpose"></div></div>
  <div class="lbl">加購需求 <small>（可複選，館方報價時列出）</small></div><div class="chips" id="c_extra"></div>
  <div class="lbl">預算</div><div class="chips" id="c_budget"></div></div>
 <div class="card"><h3>2 預計時間</h3>
  <div class="two"><div><div class="lbl">第一希望日期 <span class="req">*</span></div><input type="date" id="d1"></div><div><div class="lbl">第二希望日期 <small>（備用）</small></div><input type="date" id="d2"></div></div>
  <div class="lbl">時段</div><div class="chips" id="c_tp"></div>
  <div class="lbl">日期還沒定？</div><div class="chips" id="c_q"></div><div class="chips" id="c_wd" style="margin-top:6px"></div></div>
 <div class="card"><h3>3 聯絡資料</h3><div class="two">
  <div><div class="lbl">聯絡人 <span class="req">*</span></div><input type="text" id="name" maxlength="50" autocomplete="name"></div>
  <div><div class="lbl">單位／公司</div><input type="text" id="org" maxlength="80" autocomplete="organization"></div>
  <div><div class="lbl">電話 <span class="req">*</span></div><input type="tel" id="phone" maxlength="30" autocomplete="tel"></div>
  <div><div class="lbl">Email／LINE ID</div><input type="text" id="email" maxlength="100" autocomplete="email"></div></div>
  <div class="lbl">方便聯絡時段</div><div class="chips" id="c_ct"></div>
  <div class="two" style="margin-top:4px"><div><div class="lbl">發票抬頭 <small>（需要公司發票再填）</small></div><input type="text" id="invTitle" maxlength="80"></div><div><div class="lbl">統一編號</div><input type="text" id="invTaxId" maxlength="8" inputmode="numeric" placeholder="8 碼數字"></div></div>
  <div class="lbl">其他需求或備註</div><textarea id="f_note" maxlength="1000" placeholder="例如：需要音響、想安排闖關活動、預計 10 點進場…"></textarea>
  <input class="hp" type="text" id="website" tabindex="-1" autocomplete="off" aria-hidden="true">
  <label style="display:flex;gap:8px;margin-top:14px;font-size:14px;align-items:flex-start"><input type="checkbox" id="agree" style="margin-top:5px"> 我同意{VENUE['name']}使用以上資料與我聯絡並提供報價。</label></div>
 <div class="err" id="e1"></div><div class="cta"><button class="btn g" id="submit" type="button">送出需求單</button></div>
</div><aside class="est side" id="est"><h3>怎麼進行</h3><ol class="howto"><li>送出需求單，拿到查詢碼</li><li>館方 2 個工作天內聯絡，確認檔期與細節</li><li>收到正式報價單，付訂金保留檔期</li><li>活動前一週確認流程與人數</li></ol><p class="nt" style="padding:0">10 人以上才能包場；9 人以下可直接購票入場。價格見上方價目表，正式報價以館方報價單為準。</p><p class="nt" style="padding:0">急件請直接來電 <a href="tel:0223660285">{VENUE['phone']}</a>（{VENUE['hours']}）</p></aside></div>
<div id="s4" hidden><div class="done"><h3 style="color:var(--blue2);font-size:24px;margin:0 0 6px">已收到您的需求單</h3><p>詢問編號 <b id="okId"></b></p><p>請保存查詢碼，正式報價單完成後可用它下載：</p><div class="code" id="okCode"></div>
 <p><a class="btn o" id="okLink" href="/quote/">前往查詢頁</a></p><p class="note">館方會在 2 個工作天內與您聯絡。有填 Email 的話，查詢碼也會寄到您的信箱。</p></div></div>
</div></section>"""

def write(path, s):
    full = os.path.join(ROOT, path.lstrip('/'))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(s)

# ---------- 首頁 ----------
fc = ''.join(f'<a class="fc" href="{f["path"]}"><img src="/tour/{f["hero"]}.jpg" alt="{E(f["name"])}" loading="lazy"><span class="tag">{E(f["tab"])}</span><div class="t"><b>{E(f["name"])}</b><span>{E(f["en"])}・{len(f["items"])} 個區域</span></div></a>' for f in FLOORS)
f4 = FLOORS[0]
home_title = "公館運動館企業團建・包場｜台北虛擬運動場地、賽車模擬器、電競基地"
home_desc = "台北公館運動館 4F 虛擬賽場整層包場：賽車模擬器、電競基地、虛擬自行車等九項虛擬運動，10 人以上可辦企業團建、家庭日、校外教學，230 席活動場地可辦講座、記者會。線上看價目、填需求單，館方 2 個工作天內報價。捷運公館站步行可達。"
home = head(home_title, home_desc, '/', [venue_ld(), offers_ld(), faq_ld()]) + nav('/') + f'''
<section class="hero2"><div class="wrap"><div class="h2grid"><div>
<h1>公館運動館企業團建・包場<small>台北虛擬運動場地｜4F 虛擬賽場</small></h1>
<p class="lead">賽車模擬器、電競基地、虛擬自行車等九項虛擬運動整層包場，10 人以上就能辦，捷運公館站步行可達。</p>
<div class="cta"><a class="btn g" href="#inquiry">填包場需求單</a><a class="btn o" href="#price">看價目與試算</a></div>
</div><img src="/tour/racing.jpg" alt="公館運動館 4F 賽車模擬器包場" width="1200" height="800" fetchpriority="high"></div>
<div class="h2text">
<h2>為什麼把團建、家庭日辦在公館運動館</h2>
<p>企業團建、家庭日、校外教學，最難的是找一個每個人都能參與、不用體力門檻、下雨也照辦的地方。公館運動館 4F 虛擬賽場把賽車、摩托車、自行車、划船、棒球、匹克球、熱舞、滑板和電競放在同一層，10 人到 230 人都排得進來，館方配工作人員帶玩，不用自己想流程。</p>
<h2>兩種用法</h2>
<p>原設施包場：整層只留給你們這一團，依人數級距計價、每節 2 小時，含館方工作人員。撤場辦活動：把設備撤到旁邊，當 230 席的活動場地辦講座、記者會、尾牙或賽事，半天 6 小時起租。下方可以直接看價目、試算，填需求單後館方 2 個工作天內聯絡。</p>
</div></div></section>
<section class="alt"><div class="wrap"><h2>4F 虛擬賽場九項設施</h2><p class="sub">{E(f4['intro'])}</p>{items_html(f4, True)}</div></section>
<section id="price"><div class="wrap"><h2>4F 包場價目</h2><p class="sub">未稅價。頁面載入後會以館方最新價目表為準。</p>{price_html()}</div></section>
<div class="alt">{form_html()}</div>
<section class="tour2" id="tour3d"><div class="wrap"><h2>3D 場館導覽</h2><p class="sub">想先看環境再決定？4F 虛擬賽場、3F 運動特訓場、2F 體能基地、游泳館都能在線上走一圈，點設備看照片與介紹。</p></div>
<div class="tourbox"><iframe id="tour" src="/tour/#4f" title="公館運動館 3D 立體導覽" loading="lazy" allow="fullscreen"></iframe></div>
<div class="tourhint">拖曳旋轉、滑動縮放；導覽左上角可切換樓層，4F 設備卡片有「包場詢價」。</div></section>
<section><div class="wrap"><h2>常見問題</h2><p class="sub">包場人數、餐飲、付款與取消規定。</p>{faq_html()}</div></section>
<section class="alt"><div class="wrap"><h2>場館資訊與交通</h2><p class="sub">{E(VENUE['name'])}由{E(VENUE['company'])}營運。</p>{info_html()}</div></section>''' + footer()
write('/index.html', home.replace('href="/4f/#inquiry"','href="#inquiry"'))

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
