#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""静态站生成：中文根目录 + /en 英文镜像，输出到 site/。"""
import os, re, json, shutil, datetime, html, urllib.parse
from jinja2 import Environment, BaseLoader, select_autoescape

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC_DATA = os.path.join(ROOT, "data", "content.json")
OUT = os.path.join(ROOT, "site")
ASSETS = os.path.join(ROOT, "site", "assets")
IMGOUT = os.path.join(ROOT, "site", "images")
HOST = "https://nbq.nhpwr.com"
TODAY = datetime.date(2026, 12, 23).isoformat()

C = json.load(open(SRC_DATA, encoding="utf-8"))
PRODUCTS = C["products"]
NEWS = C["news"]

COMPANY = {
    "zh": {
        "name": "济南能华机电设备有限公司",
        "short": "能华机电",
        "en_name": "Jinan Nenghua Electromechanical Equipment Co., Ltd.",
        "addr": "济南市高新区联合财富广场1号楼1506",
        "tel": "0531-68684888",
        "mobile": "18766446695",
        "whatsapp": "+8618766446695",
        "email": "18766446695@163.com",
        "hours": "周一至周六 08:30–18:00",
        "hero": "48V 通信电源 · 逆变电源 · UPS 不间断电源 · 直流变换器成套设备",
        "hero_sub": "集研发、制造、销售与服务于一体，产品覆盖通信基站、电力电厂、数据中心、轨道交通、安防监控与新能源供电场景，按工况定制功率与配置。",
        "intro": "济南能华机电设备有限公司位于济南市高新区联合财富广场1号楼1506，专业研制、生产、销售通信电源、逆变电源、直流变换器、电力专用 UPS、EPS 应急电源、高频开关电源模块及户外一体化机柜等成套电源设备。公司拥有技术精良的研发队伍与规范的质量管理流程，从器件选型、生产工艺、售前售后形成闭环，确保交付性能稳定、可靠的供电产品与方案。",
    },
    "en": {
        "name": "Jinan Nenghua Electromechanical Equipment Co., Ltd.",
        "short": "Nenghua",
        "en_name": "Jinan Nenghua Electromechanical Equipment Co., Ltd.",
        "addr": "Room 1506, Building 1, Lianhe Caifu Plaza, High-tech Zone, Jinan, Shandong, China",
        "tel": "+86-531-68684888",
        "mobile": "+8618766446695",
        "whatsapp": "+8618766446695",
        "email": "18766446695@163.com",
        "hours": "Mon–Sat 08:30–18:00 (CST)",
        "hero": "48V Communication Power · Inverters · UPS · DC-DC Converters",
        "hero_sub": "R&D, manufacturing, sales and service in one. Products serve telecom base stations, power plants, data centers, rail transit, security monitoring and renewable power systems, customized to your duty cycle.",
        "intro": "Jinan Nenghua Electromechanical Equipment Co., Ltd. is located in Room 1506, Building 1, Lianhe Caifu Plaza, High-tech Zone, Jinan. We design, manufacture and supply communication power supplies, inverters, DC-DC converters, power-special UPS, EPS emergency power supplies, high-frequency switching rectifier modules and integrated outdoor cabinets, with closed-loop quality control from component selection to after-sales service.",
    },
}

CATS = [
    ("comm", "通信电源", "Communication Power Supplies"),
    ("inv", "逆变器", "Inverters"),
    ("conv", "直流变换器", "DC-DC Converters"),
    ("ups", "UPS/EPS 电源系统", "UPS / EPS Power Systems"),
    ("custom", "定制电源", "Custom Power Supplies"),
]
CAT_CN = {k: a for k, a, _ in CATS}
CAT_EN = {k: b for k, _, b in CATS}

I18N = {
    "zh": {
        "home": "首页", "products": "产品中心", "news": "资讯中心", "about": "关于我们",
        "contact": "联系我们", "more": "查看全部", "products_title": "产品中心",
        "news_title": "资讯中心", "about_title": "关于我们", "contact_title": "联系我们",
        "all": "全部", "summary": "产品简介", "details": "产品详情", "inquiry": "获取选型方案",
        "phone": "服务热线", "mobile": "手机 / 微信", "whatsapp": "WhatsApp", "email": "邮箱",
        "address": "地址", "company": "公司名称", "news_list": "技术资讯", "related": "相关产品",
        "visit": "在线留言 · 索取配置单", "scan": "扫码加微信", "quick": "快速入口",
        "product_cat": "产品分类", "footer_about": "通信电源、逆变电源、UPS 不间断电源、直流变换器、高频开关电源模块与户外一体化机柜成套供应商。",
        "news_exc": "资讯摘要", "last_mod": "更新日期", "contact_intro": "如需选型、报价或技术方案，欢迎通过电话、微信、WhatsApp 或邮件联系我们，工程师将在工作时间内尽快回复。",
        "about_cert": "质量与服务", "about_f": ["规范的器件选型与来料检验", "高频开关与逆变成套制造能力", "售前工况咨询与售后运维支持", "按功率、电压与使用场景定制"],
    },
    "en": {
        "home": "Home", "products": "Products", "news": "News", "about": "About",
        "contact": "Contact", "more": "View all", "products_title": "Products",
        "news_title": "News & Insights", "about_title": "About Us", "contact_title": "Contact",
        "all": "All", "summary": "Overview", "details": "Details", "inquiry": "Request a Quote",
        "phone": "Hotline", "mobile": "Mobile / WeChat", "whatsapp": "WhatsApp", "email": "Email",
        "address": "Address", "company": "Company", "news_list": "Technical Articles", "related": "Related Products",
        "visit": "Leave a message · Get a configuration", "scan": "Scan to add WeChat", "quick": "Quick Links",
        "product_cat": "Categories", "footer_about": "Supplier of communication power, inverters, UPS, DC-DC converters, switching rectifier modules and integrated outdoor cabinets.",
        "news_exc": "Abstract", "last_mod": "Updated", "contact_intro": "For selection, quotation or technical proposals, reach us by phone, WeChat, WhatsApp or email. Our engineers reply during business hours.",
        "about_cert": "Quality & Service", "about_f": ["Structured component selection and incoming inspection", "Integrated switching and inverter manufacturing", "Pre-sales consultation and after-sales support", "Customized by power, voltage and application"],
    },
}

# 标题/摘要常用术语对照（粗粒度，用于英文镜像）
GLOSS = [
    ("通信电源系统", "Communication Power System"), ("通信电源屏", "Communication Power Panel"),
    ("通信电源", "Communication Power Supply"), ("高频开关电源模块", "High-frequency Switching Rectifier Module"),
    ("高频开关电源", "High-frequency Switching Power Supply"), ("嵌入式通信电源系统", "Embedded Communication Power System"),
    ("嵌入式通信电源", "Embedded Communication Power Supply"), ("嵌入式直流通信电源", "Embedded DC Communication Power"),
    ("交转直模块", "AC/DC Converter Module"), ("交转直电源", "AC/DC Converter"),
    ("5G微电源", "5G Micro Power Unit"), ("户外一体化机柜", "Integrated Outdoor Cabinet"),
    ("户外机柜", "Outdoor Cabinet"), ("远供电源", "Remote Feeding Power Supply"),
    ("逆变器", "Inverter"), ("逆变电源", "Inverter Power Supply"), ("光伏逆变器", "PV Inverter"),
    ("储能逆变器", "Storage Inverter"), ("正弦波逆变器", "Sine Wave Inverter"), ("直流屏", "DC Panel"),
    ("直流变换器", "DC-DC Converter"), ("直流转换器", "DC-DC Converter"), ("电源转换器", "DC-DC Converter"),
    ("转换器", "Converter"), ("变换器", "Converter"), ("电力专用UPS", "Power-Special UPS"),
    ("UPS不间断电源", "UPS Uninterruptible Power Supply"), ("UPS电源", "UPS Power Supply"), ("UPS", "UPS"),
    ("EPS应急电源", "EPS Emergency Power Supply"), ("EPS", "EPS"), ("应急电源", "Emergency Power Supply"),
    ("开关电源模块", "Switching Rectifier Module"), ("电源柜", "Power Cabinet"), ("电池屏", "Battery Panel"),
    ("电源模块", "Power Module"), ("整流模块", "Rectifier Module"), ("监控模块", "Monitoring Module"),
    ("蓄电池", "Battery"), ("机架式", "Rack-mounted"), ("模块化", "Modular"), ("高频", "High-frequency"),
    ("直流", "DC"), ("交流", "AC"), ("变电站", "Substation"), ("基站", "Base Station"),
    ("数据中心", "Data Center"), ("机柜", "Cabinet"), ("变压器", "Transformer"),
]

def en_title(zh):
    s = zh
    for a, b in GLOSS:
        s = s.replace(a, b)
    if re.search(r"[一-鿿]", s):
        kept = [t for t in re.findall(r"[A-Za-z0-9][A-Za-z0-9./-]*", s)]
        return (" ".join(kept) if kept else "Power Supply Product")
    return s.strip(" -·")

def en_summary(zh):
    s = zh
    for a, b in GLOSS:
        s = s.replace(a, b)
    s = re.sub(r"\s+", " ", s)
    if re.search(r"[一-鿿]", s):
        return ("Reliable power supply solution for telecom, industrial and power-system "
                "applications. Contact us for specifications, quotation and customization.")
    return s[:220]

# ---------------- 模板 ----------------
TPL = {}

TPL["base"] = """<!DOCTYPE html>
<html lang="{{ lang }}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{ title }}</title>
<meta name="description" content="{{ desc }}">
<meta name="keywords" content="{{ keywords }}">
<link rel="canonical" href="{{ canonical }}">
<link rel="alternate" hreflang="zh-CN" href="{{ hz }}">
<link rel="alternate" hreflang="en" href="{{ he }}">
<link rel="alternate" hreflang="x-default" href="{{ hz }}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">
<meta name="baidu-site-verification" content="codeva-o6G4GASDwf">
<meta name="msvalidate.01" content="6AD877B328987A6992A62F83A4A03260">
<meta property="og:type" content="{{ og_type|default('website') }}">
<meta property="og:title" content="{{ title }}">
<meta property="og:description" content="{{ desc }}">
<meta property="og:url" content="{{ canonical }}">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
{% for j in jsonld %}<script type="application/ld+json">{{ j|safe }}</script>{% endfor %}
</head>
<body>
<div class="topbar"><div class="wrap">
  <span>{{ co["name"] }} · {{ co["hero"] }}</span>
  <div class="tb-right"><span>{{ i18n.phone }}：<a href="tel:{{ co.tel }}">{{ co.tel }}</a></span>
  <span>{{ i18n.mobile }}：{{ co.mobile }}</span><span>{{ co.hours }}</span></div>
</div></div>
<header class="header"><div class="wrap">
  <a class="logo" href="{{ base }}/"><span class="mark"><svg width="22" height="22" viewBox="0 0 24 24" fill="none"><path d="M13 2 4 14h6l-1 8 9-12h-6l1-8Z" fill="#fff"/></svg></span>
  <span><b>{{ co.short }}</b><small>NENGHUA POWER</small></span></a>
  <ul class="nav">
    <li><a href="{{ base }}/" {% if nav=='home' %}class="on"{% endif %}>{{ i18n.home }}</a></li>
    <li><a href="{{ base }}/products.html" {% if nav=='products' %}class="on"{% endif %}>{{ i18n.products }}</a>
      <div class="sub">{% for k,cn,en in cats %}<a href="{{ base }}/products.html#cat-{{ k }}">{{ cn if is_zh else en }}</a>{% endfor %}</div></li>
    <li><a href="{{ base }}/news.html" {% if nav=='news' %}class="on"{% endif %}>{{ i18n.news }}</a></li>
    <li><a href="{{ base }}/about.html" {% if nav=='about' %}class="on"{% endif %}>{{ i18n.about }}</a></li>
    <li><a href="{{ base }}/contact.html" {% if nav=='contact' %}class="on"{% endif %}>{{ i18n.contact }}</a></li>
  </ul>
  <button class="burger" id="burgerBtn" aria-label="menu"><span></span><span></span><span></span></button>
  <div class="hd-cta">
    <a class="lang-sw" href="{{ alt_url }}" style="margin-right:12px;font-size:13px;font-weight:600;color:#5b6b7c;border:1px solid #d7e0ea;border-radius:16px;padding:4px 10px;white-space:nowrap">{{ alt_label }}</a>
    <div class="hd-tel"><span>{{ i18n.phone }}</span><b>{{ co.tel }}</b></div>
    <a class="btn btn-pri" href="{{ base }}/contact.html">{{ i18n.inquiry }}</a>
  </div>
</div></header>
<div class="mnav" id="mnav">
  <div class="mnav-h"><b>{{ co.short }}</b><button id="mnavClose" aria-label="close">✕</button></div>
  <a href="{{ base }}/">{{ i18n.home }}</a><a href="{{ base }}/products.html">{{ i18n.products }}</a>
  {% for k,cn,en in cats %}<a class="sub" href="{{ base }}/products.html#cat-{{ k }}">{{ cn if is_zh else en }}</a>{% endfor %}
  <a href="{{ base }}/news.html">{{ i18n.news }}</a><a href="{{ base }}/about.html">{{ i18n.about }}</a>
  <a href="{{ base }}/contact.html">{{ i18n.contact }}</a>
  <div class="mnav-tel">{{ co.tel }}<br>{{ co.mobile }}</div>
</div>
{{ body|safe }}
<footer class="footer"><div class="wrap">
  <div class="cols">
    <div class="f-brand"><a class="logo" href="{{ base }}/"><span class="mark"><svg width="20" height="20" viewBox="0 0 24 24" fill="none"><path d="M13 2 4 14h6l-1 8 9-12h-6l1-8Z" fill="#fff"/></svg></span><span><b>{{ co.short }}</b><small>NENGHUA POWER</small></span></a>
      <p>{{ co["name"] }}<br>{{ i18n.footer_about }}<br>{{ i18n.address }}：{{ co.addr }}</p></div>
    <div><h4>{{ i18n.product_cat }}</h4><ul>
      {% for k,cn,en in cats %}<li><a href="{{ base }}/products.html#cat-{{ k }}">{{ cn if is_zh else en }}</a></li>{% endfor %}
    </ul></div>
    <div><h4>{{ i18n.quick }}</h4><ul>
      <li><a href="{{ base }}/products.html">{{ i18n.products }}</a></li>
      <li><a href="{{ base }}/news.html">{{ i18n.news }}</a></li>
      <li><a href="{{ base }}/about.html">{{ i18n.about }}</a></li>
      <li><a href="{{ base }}/contact.html">{{ i18n.contact }}</a></li>
      <li><a href="/sitemap.xml">Sitemap</a></li><li><a href="/llms.txt">AI Index (llms.txt)</a></li>
    </ul></div>
    <div><h4>{{ i18n.contact }}</h4><ul class="f-contact">
      <li><span>{{ i18n.phone }}</span><a href="tel:{{ co.tel }}">{{ co.tel }}</a></li>
      <li><span>{{ i18n.mobile }}</span>{{ co.mobile }}</li>
      <li><span>{{ i18n.whatsapp }}</span>{{ co.whatsapp }}</li>
      <li><span>{{ i18n.email }}</span><a href="mailto:{{ co.email }}">{{ co.email }}</a></li>
    </ul></div>
  </div>
  <div class="bottom"><span>© 2026 {{ co["name"] }} · nbq.nhpwr.com</span><span>{{ co.addr }}</span></div>
</div></footer>
<div class="float-cs">
  <div class="cs-panel off" id="csPanel">
    <button class="cs-close" id="csClose" aria-label="close">✕</button>
    <div class="cs-head"><b>{{ i18n.scan }}</b><span>{{ co.mobile }}</span></div>
    <div class="cs-body"><div class="qr"><img src="/assets/wechat-qr.jpg" alt="WeChat QR"></div>
      <div class="qr-cap">{{ i18n.scan }}</div>
      <div class="cs-row"><span>{{ i18n.phone }}</span><b>{{ co.tel }}</b></div>
      <div class="cs-row"><span>{{ i18n.whatsapp }}</span><b>{{ co.whatsapp }}</b></div>
      <div class="cs-row"><span>{{ i18n.email }}</span><b>{{ co.email }}</b></div>
      <div class="cs-tip">{{ i18n.contact_intro }}</div>
    </div>
  </div>
  <div class="cs-btns"><button class="cs-btn" id="csBtn" aria-label="contact">✆</button></div>
</div>
<script>
(function(){var b=document.getElementById('csBtn'),p=document.getElementById('csPanel'),c=document.getElementById('csClose');
if(p&&window.matchMedia&&window.matchMedia('(min-width:1081px)').matches){p.classList.remove('off')}
b&&b.addEventListener('click',function(){p.classList.toggle('off')});c&&c.addEventListener('click',function(){p.classList.add('off')});
var burger=document.getElementById('mnav'),close=document.getElementById('mnavClose');
document.querySelectorAll('.burger').forEach(function(x){x.addEventListener('click',function(){burger.classList.add('on')})});
close&&close.addEventListener('click',function(){burger.classList.remove('on')});})();
</script>
</body></html>"""

TPL["home"] = """
<section class="hero"><div class="grid-lines"></div><div class="wrap">
  <div>
    <span class="eyebrow">{{ co["hero"] }}</span>
    <h1>{{ co["hero"] }}</h1>
    <p class="hero-sub">{{ co["hero_sub"] }}</p>
    <div class="hero-acts"><a class="btn btn-pri" href="{{ base }}/products.html">{{ i18n.products }}</a>
      <a class="btn btn-ghost" href="{{ base }}/contact.html">{{ i18n.inquiry }}</a></div>
    <div class="hero-stats">
      <div><b>{{ cats|length }}+</b><span>{{ i18n.product_cat }}</span></div>
      <div><b>{{ products|length }}</b><span>{{ i18n.products }}</span></div>
      <div><b>{{ news|length }}</b><span>{{ i18n.news_list }}</span></div>
      <div><b>24h</b><span>{{ i18n.about_f[2] }}</span></div>
    </div>
  </div>
  <div class="hero-visual"><div class="frame">
    {% if featured_img %}<img src="/images/{{ featured_img }}" alt="{{ co.short }}">
    {% else %}<img src="/assets/wechat-qr.jpg" alt="{{ co.short }}">{% endif %}
  </div></div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">{{ i18n.product_cat }}</span><h2>{{ i18n.products_title }}</h2></div>
    <a class="more" href="{{ base }}/products.html">{{ i18n.more }} →</a></div>
  <div class="grid-4">
  {% for p in products[:8] %}
    <a class="prod-card" href="{{ base }}/{{ p.url }}">
      <div class="pc-media">{% if p.images %}<img src="/images/{{ p.images[0] }}" alt="{{ p.title }}" loading="lazy">{% endif %}</div>
      <div class="pc-body"><div class="pc-title">{{ p.title }}</div>
      <div class="pc-foot"><span>{{ cat_name(p.cat) }}</span><span class="go">→</span></div></div>
    </a>
  {% endfor %}
  </div>
</div></section>

<section class="section alt"><div class="wrap">
  <div class="sec-head"><div><span class="eyebrow">{{ i18n.news_list }}</span><h2>{{ i18n.news_title }}</h2></div>
    <a class="more" href="{{ base }}/news.html">{{ i18n.more }} →</a></div>
  <div class="news-list">
  {% for n in news[:6] %}
    <div class="news-row"><time>{{ n.date }}</time><div>
      <h3><a href="{{ base }}/{{ n.url }}">{{ n.title }}</a></h3>
      <p>{{ n.summary }}</p></div></div>
  {% endfor %}
  </div>
</div></section>

<section class="section"><div class="wrap"><div class="grid-2">
  <div><span class="eyebrow" style="color:var(--acc2);font-weight:700">{{ i18n.about_title }}</span>
    <h2 style="font-size:28px;color:var(--ink);margin:12px 0">{{ co.short }} · {{ i18n.about_cert }}</h2>
    <p style="color:var(--muted);line-height:1.9">{{ co["intro"] }}</p>
    <div class="grid-2" style="margin-top:22px">
      {% for f in i18n.about_f %}<div class="feat"><p>{{ f }}</p></div>{% endfor %}
    </div>
  </div>
  <div class="aside-card"><div class="ac-h">{{ i18n.contact }}</div><div class="ac-b">
    <p>{{ i18n.contact_intro }}</p>
    <div class="aside-tel">{{ co.tel }}</div>
    <p>{{ i18n.mobile }}：{{ co.mobile }}<br>{{ i18n.whatsapp }}：{{ co.whatsapp }}<br>{{ i18n.email }}：{{ co.email }}<br>{{ i18n.address }}：{{ co.addr }}</p>
    <a class="btn btn-pri" href="{{ base }}/contact.html">{{ i18n.inquiry }}</a>
  </div></div>
</div></section>"""

TPL["products"] = """
<section class="banner"><div class="wrap">
  <div class="crumb"><a href="{{ base }}/">{{ i18n.home }}</a><span>/</span>{{ i18n.products }}</div>
  <h1>{{ i18n.products_title }}</h1><p class="b-sub">{{ i18n.footer_about }}</p>
</div></section>
<section class="section"><div class="wrap">
  <div class="sec-head"><div class="sec-head">
  <div class="news-row" style="border:0;gap:8px">
    <a class="btn btn-line btn-sm" href="{{ base }}/products.html#cat-all">{{ i18n.all }} ({{ products|length }})</a>
    {% for k,cn,en in cats %}<a class="btn btn-line btn-sm" href="{{ base }}/products.html#cat-{{ k }}">{{ cn if is_zh else en }} ({{ counts[k] }})</a>{% endfor %}
  </div></div></div>
  {% for k,cn,en in cats %}
  <div id="cat-{{ k }}" style="scroll-margin-top:90px">
    <h2 style="font-size:22px;color:var(--ink);margin:28px 0 18px">{{ cn if is_zh else en }}</h2>
    <div class="grid-4">
    {% for p in by_cat[k] %}
      <a class="prod-card" href="{{ base }}/{{ p.url }}">
        <div class="pc-media">{% if p.images %}<img src="/images/{{ p.images[0] }}" alt="{{ p.title }}" loading="lazy">{% endif %}</div>
        <div class="pc-body"><div class="pc-title">{{ p.title }}</div>
        <div class="pc-foot"><span>{{ cat_name(p.cat) }}</span><span class="go">→</span></div></div>
      </a>
    {% endfor %}
    </div>
  </div>
  {% endfor %}
</div></section>"""

TPL["product"] = """
<section class="banner"><div class="wrap bp">
  <div>
    <div class="crumb"><a href="{{ base }}/">{{ i18n.home }}</a><span>/</span><a href="{{ base }}/products.html">{{ i18n.products }}</a><span>/</span>{{ p.title }}</div>
    <h1>{{ p.title }}</h1>
    <div class="b-meta"><span>{{ i18n.product_cat }}</span><b>{{ cat_name(p.cat) }}</b></div>
  </div>
  {% if p.images %}<div class="b-img"><img src="/images/{{ p.images[0] }}" alt="{{ p.title }}"></div>{% endif %}
</div></section>
<section class="layout"><div class="prose">
  {% if p.summary %}<p class="lead">{{ p.summary }}</p>{% endif %}
  {% if body_html and is_zh %}<div class="prose">{{ body_html|safe }}</div>{% endif %}
  {% if is_zh == False and p.body %}<p>{{ i18n.contact_intro }}</p>{% endif %}
  <div class="keybox"><div class="kb-h">{{ i18n.inquiry }}</div>
    <p>{{ i18n.contact_intro }}</p></div>
</div>
<aside class="aside"><div class="aside-card"><div class="ac-h">{{ i18n.contact }}</div><div class="ac-b">
  <div class="aside-tel">{{ co.tel }}</div>
  <p>{{ i18n.mobile }}：{{ co.mobile }}<br>{{ i18n.whatsapp }}：{{ co.whatsapp }}<br>{{ i18n.email }}：{{ co.email }}</p>
  <a class="btn btn-pri" href="{{ base }}/contact.html">{{ i18n.inquiry }}</a>
</div></div>
<div class="aside-card"><div class="ac-h">{{ i18n.related }}</div><div class="aside-list">
  {% for r in related %}<a href="{{ base }}/{{ r.url }}"><span>{{ r.title }}</span></a>{% endfor %}
</div></div></aside></section>"""

TPL["news"] = """
<section class="banner"><div class="wrap">
  <div class="crumb"><a href="{{ base }}/">{{ i18n.home }}</a><span>/</span>{{ i18n.news }}</div>
  <h1>{{ i18n.news_title }}</h1><p class="b-sub">{{ i18n.news_exc }}</p>
</div></section>
<section class="section"><div class="wrap"><div class="news-list">
  {% for n in news %}
  <div class="news-row"><time>{{ n.date }}</time><div>
    <h3><a href="{{ base }}/{{ n.url }}">{{ n.title }}</a></h3>
    <p>{{ n.summary }}</p></div></div>
  {% endfor %}
</div>
{% if pages>1 %}<div class="pager">
  {% for pg in range(1,pages+1) %}<a href="{{ base }}/news{% if pg>1 %}-{{ pg }}{% endif %}.html" {% if pg==page %}class="cur"{% endif %}>{{ pg }}</a>{% endfor %}
</div>{% endif %}
</div></section>"""

TPL["article"] = """
<section class="banner"><div class="wrap">
  <div class="crumb"><a href="{{ base }}/">{{ i18n.home }}</a><span>/</span><a href="{{ base }}/news.html">{{ i18n.news }}</a><span>/</span>{{ n.title }}</div>
  <h1>{{ n.title }}</h1><div class="b-meta"><span>{{ i18n.last_mod }}</span><b>{{ n.date }}</b></div>
</div></section>
<section class="layout"><div class="prose">
  {% if n.summary %}<p class="lead">{{ n.summary }}</p>{% endif %}
  {% if body_html and is_zh %}<div class="prose">{{ body_html|safe }}</div>{% endif %}
  {% if is_zh == False and n.body %}<p>{{ i18n.contact_intro }}</p>{% endif %}
</div>
<aside class="aside"><div class="aside-card"><div class="ac-h">{{ i18n.contact }}</div><div class="ac-b">
  <div class="aside-tel">{{ co.tel }}</div>
  <p>{{ i18n.mobile }}：{{ co.mobile }}<br>{{ i18n.whatsapp }}：{{ co.whatsapp }}<br>{{ i18n.email }}：{{ co.email }}</p>
  <a class="btn btn-pri" href="{{ base }}/contact.html">{{ i18n.inquiry }}</a>
</div></div></aside></section>"""

TPL["about"] = """
<section class="banner"><div class="wrap">
  <div class="crumb"><a href="{{ base }}/">{{ i18n.home }}</a><span>/</span>{{ i18n.about }}</div>
  <h1>{{ i18n.about_title }}</h1></div></section>
<section class="layout full"><div class="prose">
  <p class="lead">{{ co["intro"] }}</p>
  <h2>{{ i18n.about_cert }}</h2>
  <ul>{% for f in i18n.about_f %}<li>{{ f }}</li>{% endfor %}</ul>
  <div class="keybox"><div class="kb-h">{{ i18n.contact }}</div>
    <p>{{ co.addr }}<br>{{ i18n.phone }}：{{ co.tel }}　{{ i18n.mobile }}：{{ co.mobile }}<br>{{ i18n.whatsapp }}：{{ co.whatsapp }}　{{ i18n.email }}：{{ co.email }}</p></div>
</div></section>"""

TPL["contact"] = """
<section class="banner"><div class="wrap">
  <div class="crumb"><a href="{{ base }}/">{{ i18n.home }}</a><span>/</span>{{ i18n.contact }}</div>
  <h1>{{ i18n.contact_title }}</h1><p class="b-sub">{{ i18n.contact_intro }}</p></div></section>
<section class="layout full"><div class="grid-2">
  <div class="prose">
    <div class="table-wrap">
    <table class="spec-table">
      <tr><th>{{ i18n.company }}</th><td>{{ co["name"] }}</td></tr>
      <tr><th>{{ i18n.address }}</th><td>{{ co.addr }}</td></tr>
      <tr><th>{{ i18n.phone }}</th><td><a href="tel:{{ co.tel }}">{{ co.tel }}</a></td></tr>
      <tr><th>{{ i18n.mobile }}</th><td>{{ co.mobile }}</td></tr>
      <tr><th>{{ i18n.whatsapp }}</th><td>{{ co.whatsapp }}</td></tr>
      <tr><th>{{ i18n.email }}</th><td><a href="mailto:{{ co.email }}">{{ co.email }}</a></td></tr>
      <tr><th>WeChat</th><td>{{ co.mobile }}</td></tr>
    </table>
    </div>
  </div>
  <div class="aside-card"><div class="ac-h">WeChat</div><div class="ac-b">
    <div class="qr" style="margin:0 auto 10px;width:170px"><img src="/assets/wechat-qr.jpg" alt="WeChat QR"></div>
    <p style="text-align:center">{{ i18n.scan }}<br>{{ co.mobile }}</p>
  </div></div>
</div></section>"""

# ---------------- 数据装配 ----------------
def attach(rows, kind):
    for r in rows:
        r["url"] = f"{kind}-{r['id']}.html"
        r["title_zh"] = r["title"]
        r["summary_zh"] = r["summary"]
        r["en_title"] = en_title(r["title"])
        r["en_summary"] = en_summary(r["summary"])
    return rows

PRODUCTS = attach(PRODUCTS, "productshow")
NEWS = attach(NEWS, "newshow")
by_cat = {k: [p for p in PRODUCTS if p["cat"] == k] for k, _, _ in CATS}
counts = {k: len(v) for k, v in by_cat.items()}

def cat_name(k, lang="zh"):
    return CAT_CN[k] if lang == "zh" else CAT_EN[k]

env = Environment(loader=BaseLoader(), autoescape=select_autoescape(["html"]))
env.filters["cat_name"] = lambda k: k

def render(tpl, **ctx):
    t = env.from_string(TPL[tpl])
    return t.render(**ctx)

def jsonld_org(lang):
    co = COMPANY[lang]
    org = {
        "@context": "https://schema.org", "@type": "Organization",
        "name": co["name"], "alternateName": "Nenghua Power", "url": HOST + ("/en/" if lang == "en" else "/"),
        "telephone": co["tel"], "email": co["email"],
        "address": {"@type": "PostalAddress", "streetAddress": co["addr"],
                    "addressLocality": "Jinan", "addressRegion": "Shandong", "addressCountry": "CN"},
        "logo": HOST + "/assets/logo.svg",
    }
    return json.dumps(org, ensure_ascii=False)

KW_EN = {
    "通信电源,逆变器,UPS,直流变换器": "communication power,inverter,UPS,DC-DC converter",
    "电源产品": "power products", "技术资讯": "technical news",
    "公司介绍": "about us", "联系方式": "contact",
}


def page_ctx(lang, nav, title, desc, keywords, body, **extra):
    co = COMPANY[lang]
    if lang == "en":
        keywords = KW_EN.get(keywords, keywords)
    base = "/en" if lang == "en" else ""
    hz = HOST + ("/" if lang == "zh" else "/en/")
    he = HOST + ("/en/" if lang == "zh" else "/")
    alt_url = he if lang == "zh" else hz
    alt_label = "EN" if lang == "zh" else "中文"
    canonical = HOST + (base + extra.pop("path", "/"))
    ctx = dict(lang=("zh-CN" if lang == "zh" else "en"), is_zh=(lang == "zh"), co=co, i18n=I18N[lang],
               cats=CATS, base=base, nav=nav, title=title, desc=desc, keywords=keywords,
               canonical=canonical, hz=hz, he=he, alt_url=alt_url, alt_label=alt_label,
               body=body, jsonld=[jsonld_org(lang)], counts=counts, by_cat=by_cat,
               products=PRODUCTS, news=NEWS, cat_name=lambda k: cat_name(k, lang), **extra)
    return ctx

def write(path, htmltext):
    rel = path.lstrip("/")
    fp = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf-8").write(htmltext)

def body_for(r, lang):
    if lang == "zh":
        body = r.get("body", "")
        # 去掉图片/表格上写死的宽高属性，避免手机端撑破版面
        body = re.sub(r'\s+width="[^"]*"', "", body)
        body = re.sub(r'\s+height="[^"]*"', "", body)
        # 正文表格包裹横向滚动容器，避免手机端撑破版面
        body = re.sub(r"(<table\b.*?</table>)", r'<div class="table-wrap">\1</div>', body, flags=re.S | re.I)
        return body
    # 英文镜像：正文以摘要为主，避免混入中文段落
    return ""

# ---------- 生成中文 + 英文 ----------
def emit(lang, nav, tpl, title, desc, keywords, path, **bodyvars):
    base = "/en" if lang == "en" else ""
    ctx = page_ctx(lang, nav, title, desc, keywords, "", path=path)
    body = render(tpl, **{**ctx, **bodyvars})
    ctx["body"] = body
    htmltext = render("base", **ctx)
    write(f"{base}{path}" if path != "/" else f"{base}/index.html", htmltext)

def gen():
    for lang in ("zh", "en"):
        co = COMPANY[lang]
        I = I18N[lang]
        for r in PRODUCTS + NEWS:
            if lang == "zh":
                r["title"], r["summary"] = r["title_zh"], r["summary_zh"]
            else:
                r["title"], r["summary"] = r["en_title"], r["en_summary"]
        global by_cat, counts
        by_cat = {k: [p for p in PRODUCTS if p["cat"] == k] for k, _, _ in CATS}
        counts = {k: len(v) for k, v in by_cat.items()}
        # 首页
        featured = next((p["images"][0] for p in PRODUCTS if p.get("images")), None)
        emit(lang, "home", "home", f'{co["hero"]} - {co["name"]}', I["footer_about"],
             "通信电源,逆变器,UPS,直流变换器", "/", featured_img=featured)
        # 产品列表
        emit(lang, "products", "products", f'{I["products_title"]} - {co["name"]}', I["footer_about"],
             "电源产品", "/products.html")
        # 产品详情
        for p in PRODUCTS:
            related = [r for r in PRODUCTS if r["cat"] == p["cat"] and r["id"] != p["id"]][:6]
            pt = p["title"] if lang == "zh" else p["en_title"]
            ps = p["summary"] if lang == "zh" else p["en_summary"]
            emit(lang, "products", "product", f"{pt} - {co['name']}", ps, pt, "/" + p["url"],
                 p=p, related=related, body_html=body_for(p, lang))
        # 新闻分页（每页 12）
        per = 12
        pages = max(1, (len(NEWS) + per - 1) // per)
        for pg in range(1, pages + 1):
            chunk = NEWS[(pg - 1) * per: pg * per]
            name = "news.html" if pg == 1 else f"news-{pg}.html"
            emit(lang, "news", "news", f'{I["news_title"]} - {co["name"]}', I["footer_about"],
                 "技术资讯", "/" + name, news=chunk, pages=pages, page=pg)
        # 文章详情
        for n in NEWS:
            nt = n["title"] if lang == "zh" else n["en_title"]
            ns = n["summary"] if lang == "zh" else n["en_summary"]
            emit(lang, "news", "article", f"{nt} - {co['name']}", ns, nt, "/" + n["url"],
                 n=n, body_html=body_for(n, lang))
        # 关于 / 联系
        emit(lang, "about", "about", f'{I["about_title"]} - {co["name"]}', co["intro"], "公司介绍", "/about.html")
        emit(lang, "contact", "contact", f'{I["contact_title"]} - {co["name"]}', I["contact_intro"],
             "联系方式", "/contact.html")

gen()
print("site generated at", OUT)
