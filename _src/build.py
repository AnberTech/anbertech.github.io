#!/usr/bin/env python3
"""AnberTech ana sitesini üretir: 33 dilde vitrin sayfası, sitemap.xml ve llms.txt.

Kullanım (depo kökünden):  python3 _src/build.py

- Sayfa metinleri: _src/i18n/<dil>.json (yalnızca dosyası olan diller üretilir; kaynak en.json)
- Uygulama sitelerinin dil listesi, rehber adresleri ve adları kardeş depolardan okunur:
  ../TurnuVolt, ../NotHesaplayici, ../Kuafix, ../PinkOrBlue, ../WeddingInvite (_src/i18n/*.json), ../NamazTogether (_src/dil/*.json). Bu depolar aynı klasörde olmalı.
  Bir dil o uygulamanın sitesinde yoksa en yakın akraba dile (NEAR), o da yoksa İngilizce sayfasına bağlanılır.
- Stil ve kod: assets/style.css, assets/app.js
.nojekyll olduğu için _src de yayınlanır; içinde gizli bilgi bulunmaz.
"""
import datetime
import subprocess
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '_src')
SIBLINGS = os.path.dirname(ROOT)
SITE = 'https://anbertech.app/'   # kendi alan adı (16.12.2026)
ORG = SITE + '#org'
EMAIL = 'destek.anbertech@gmail.com'

# kod, yön, yerel ad, og:locale (TurnuVolt ile aynı 33 dil)
LANGS = [
    ('tr', 'ltr', 'Türkçe', 'tr_TR'), ('en', 'ltr', 'English', 'en_US'), ('ar', 'rtl', 'العربية', 'ar_AR'),
    ('cs', 'ltr', 'Čeština', 'cs_CZ'), ('da', 'ltr', 'Dansk', 'da_DK'), ('de', 'ltr', 'Deutsch', 'de_DE'),
    ('el', 'ltr', 'Ελληνικά', 'el_GR'), ('es', 'ltr', 'Español', 'es_ES'), ('es-MX', 'ltr', 'Español (México)', 'es_MX'),
    ('fa', 'rtl', 'فارسی', 'fa_IR'), ('fi', 'ltr', 'Suomi', 'fi_FI'), ('fr', 'ltr', 'Français', 'fr_FR'),
    ('he', 'rtl', 'עברית', 'he_IL'), ('hi', 'ltr', 'हिन्दी', 'hi_IN'), ('hu', 'ltr', 'Magyar', 'hu_HU'),
    ('id', 'ltr', 'Bahasa Indonesia', 'id_ID'), ('it', 'ltr', 'Italiano', 'it_IT'), ('ja', 'ltr', '日本語', 'ja_JP'),
    ('ko', 'ltr', '한국어', 'ko_KR'), ('ms', 'ltr', 'Bahasa Melayu', 'ms_MY'), ('nb', 'ltr', 'Norsk bokmål', 'nb_NO'),
    ('nl', 'ltr', 'Nederlands', 'nl_NL'), ('pl', 'ltr', 'Polski', 'pl_PL'), ('pt-BR', 'ltr', 'Português (Brasil)', 'pt_BR'),
    ('pt-PT', 'ltr', 'Português (Portugal)', 'pt_PT'), ('ro', 'ltr', 'Română', 'ro_RO'), ('ru', 'ltr', 'Русский', 'ru_RU'),
    ('sv', 'ltr', 'Svenska', 'sv_SE'), ('th', 'ltr', 'ไทย', 'th_TH'), ('uk', 'ltr', 'Українська', 'uk_UA'),
    ('vi', 'ltr', 'Tiếng Việt', 'vi_VN'), ('zh-Hans', 'ltr', '简体中文', 'zh_CN'), ('zh-Hant', 'ltr', '繁體中文', 'zh_TW'),
]
LANG = {l[0]: l for l in LANGS}
RASTER_FLAGS = {'es', 'es-mx'}
# Sitesinde olmayan dil için en yakın akraba dil (o da yoksa en)
NEAR = {'es-MX': 'es', 'pt-BR': 'pt', 'pt-PT': 'pt', 'zh-Hant': 'zh-Hans'}

APPS = {
    'kfx': {'name': 'Kuafix', 'repo': 'Kuafix', 'url': 'https://kuafix.anbertech.app/', 'icon': 'kuafix.png', 'cls': 'ico-kuafix', 'a': '#22d3ee', 'a2': '#34d399',
            'ios': 'https://apps.apple.com/app/id6746421487', 'ios_tr': 'https://apps.apple.com/tr/app/kuafix/id6746421487?l=tr',
            'play': 'https://play.google.com/store/apps/details?id=com.anbertech.kuafix', 'guides': ('book', 'fin', 'ai'),
            'category': 'BusinessApplication'},
    'tv': {'name': 'TurnuVolt', 'repo': 'TurnuVolt', 'url': 'https://turnuvolt.anbertech.app/', 'icon': 'turnuvolt.png', 'cls': 'ico-turnuvolt', 'a': '#fbbf24', 'a2': '#f59e0b',
           'ios': 'https://apps.apple.com/app/id6745177155', 'ios_tr': 'https://apps.apple.com/tr/app/turnuvolt/id6745177155?l=tr',
           'play': 'https://play.google.com/store/apps/details?id=com.anbertech.turnuvolt', 'guides': ('fx', 'table', 'bracket'), 'category': 'SportsApplication'},
    'nh': {'name': 'Not Hesaplayıcı', 'repo': 'NotHesaplayici', 'url': 'https://nothesaplayici.anbertech.app/', 'icon': 'nothesaplayici.png', 'cls': 'ico-nothesaplayici',
           'a': '#60a5fa', 'a2': '#818cf8', 'ios': 'https://apps.apple.com/app/id6745179531',
           'ios_tr': 'https://apps.apple.com/tr/app/not-hesaplay%C4%B1c%C4%B1/id6745179531?l=tr',
           'play': 'https://play.google.com/store/apps/details?id=com.anbertech.nothesaplayici', 'guides': ('fin', 'avg', 'gpa'), 'category': 'EducationalApplication'},
    'nf': {'name': 'Resmî Liste Yapıcı', 'repo': 'NobetFormal', 'url': 'https://formalnobet.anbertech.app/', 'icon': 'nobetformal.png', 'cls': 'ico-nobet',
           'a': '#f472b6', 'a2': '#fb7185', 'ios': None, 'play': None, 'guides': ('liste', 'adil', 'mesai'), 'category': 'BusinessApplication'},
    'pob': {'name': 'PinkOrBlue', 'repo': 'PinkOrBlue', 'url': 'https://pinkorblue.anbertech.app/', 'icon': 'pinkorblue.png', 'cls': 'ico-pob',
            'a': '#FF8FB8', 'a2': '#7EC8FF', 'ios': None, 'play': None, 'guides': ('party', 'vote', 'far'), 'category': 'LifestyleApplication', 'web': True},
    'is': {'name': 'WeddingInvite', 'repo': 'WeddingInvite', 'url': 'https://wedding.anbertech.app/', 'icon': 'weddinginvite.png', 'cls': 'ico-is',
           'a': '#b9a77a', 'a2': '#a8a9ad', 'ios': None, 'play': None, 'guides': ('make', 'engage', 'rsvp'), 'category': 'LifestyleApplication'},
    # Sence ('soon'): App Store'da (16.12.2026), Google Play "Yakında". Kart sitenin o dildeki sayfasına gider;
    # Sitesi olmayan dillerde akraba dil (NEAR), o da yoksa İngilizce. JSON-LD'ye girmez.
    'sc': {'name': 'Sence', 'repo': 'Sence', 'url': 'https://sence.anbertech.app/', 'icon': 'sence.png', 'cls': 'ico-sence', 'a': '#22d3ee', 'a2': '#a78bfa',
           'ios': 'https://apps.apple.com/app/id6834803151', 'play': None, 'category': 'SocialNetworkingApplication', 'soon': True,
           # Kartın üç satırı Sence sayfasının bölümlerine gider; metinler Sence sitesinin o dildeki kendi başlıkları
           'guides': (('sekiller', {'tr': 'Üç şekilde sor',
                                   'en': 'Three ways to ask',
                                   'de': 'Drei Arten zu fragen',
                                   'fr': 'Trois façons de demander',
                                   'it': 'Tre modi per chiedere',
                                   'nl': 'Drie manieren om iets te vragen',
                                   'pl': 'Trzy sposoby na pytanie',
                                   'es': 'Tres formas de preguntar',
                                   'pt': 'Três jeitos de perguntar',
                                   'ru': 'Три способа спросить',
                                   'ar': 'ثلاث طرق للسؤال',
                                   'ja': '3つの質問形式',
                                   'ko': '질문하는 세 가지 방법',
                                   'zh-Hans': '三种提问方式',
                                   'hi': 'पूछने के तीन तरीके',
                                   'id': 'Tiga cara bertanya'}),
                      ('nasil', {'tr': 'Nasıl çalışır?',
                                'en': 'How it works',
                                'de': 'So funktioniert’s',
                                'fr': 'Comment ça marche',
                                'it': 'Come funziona',
                                'nl': 'Zo werkt het',
                                'pl': 'Jak to działa',
                                'es': 'Cómo funciona',
                                'pt': 'Como funciona',
                                'ru': 'Как это работает',
                                'ar': 'كيف يعمل',
                                'ja': '使い方',
                                'ko': '사용 방법',
                                'zh-Hans': '使用方法',
                                'hi': 'कैसे काम करता है',
                                'id': 'Cara kerja'}),
                      ('guven', {'tr': 'Rahatça sor',
                                'en': 'Ask freely',
                                'de': 'Frag ganz entspannt',
                                'fr': 'Demande librement',
                                'it': 'Chiedi pure',
                                'nl': 'Vraag maar raak',
                                'pl': 'Pytaj bez skrępowania',
                                'es': 'Pregunta con tranquilidad',
                                'pt': 'Pergunte à vontade',
                                'ru': 'Спрашивай свободно',
                                'ar': 'اسأل بحرية',
                                'ja': '気軽に聞いてみよう',
                                'ko': '마음 편히 물어보세요',
                                'zh-Hans': '放心问吧',
                                'hi': 'खुलकर पूछो',
                                'id': 'Bebas bertanya'})),
           'tag': {'tr': 'Kararsız mısın? Herkes oylasın',
                   'en': 'Ask it. The crowd votes.',
                   'de': 'Unschlüssig? Wir nicht.',
                   'fr': 'Tu hésites ? On décide',
                   'it': 'Dubbi? Decidiamo noi',
                   'nl': 'Twijfel je? Wij kiezen',
                   'pl': 'Dylemat? My wybieramy',
                   'es': '¿Dudas? La gente decide',
                   'pt': 'A gente decide por você',
                   'ru': 'Сомневаешься? Мы решим',
                   'ar': 'محتار؟ القرار علينا',
                   'ja': '迷ったら、みんなにおまかせ',
                   'ko': '고민되나요? 우리가 정해줄게요',
                   'zh-Hans': '别纠结，大家帮你定',
                   'hi': 'उलझन में? हम तय करेंगे',
                   'id': 'Bingung? Kami pilihkan'}},
    # NamazTogether: web uygulaması, bu sitedeki 33 dilin hepsinde; kart ve rehber metinleri ../NamazTogether/_src/dil/<dil>.json
    'nt': {'name': 'NamazTogether', 'repo': 'NamazTogether', 'url': 'https://namaz.anbertech.app/', 'icon': 'namaztogether.png', 'cls': 'ico-nt',
           'a': '#7c5cf0', 'a2': '#57c3d0', 'ios': None, 'play': None, 'category': 'LifestyleApplication'},
    # Nöbet Çözücü: hesaplı, davet kodlu Türkçe web uygulaması (Render). Yalnız Türkçe ana sayfada görünür; metinleri burada.
    'nc': {'name': 'Nöbet Çözücü', 'repo': None, 'url': 'https://nobet.anbertech.app/', 'icon': 'nobetcozucu.png', 'cls': 'ico-nc',
           'a': '#f5b943', 'a2': '#00c7c7', 'ios': None, 'play': None, 'category': 'BusinessApplication',
           'tag': {'tr': 'Sağlık ekipleri için nöbet listesi'}, 'open': 'Siteyi aç',
           'txt': 'Doktorlar, hemşireler ve tüm sağlık çalışanları için aylık nöbet listesi hazırlar: izinleri, istekleri ve dinlenme '
                  'kurallarını hesaba katar, ekip aynı liste üzerinde birlikte çalışır; Excel, Word ve PDF olarak indirilir. Davet koduyla kayıt olunur.'},
}
ORDER = ('kfx', 'sc', 'nh', 'tv', 'pob', 'nt', 'nc', 'nf', 'is')
# Tek dilli (Türkçe) web sayfaları: kart doğrudan sayfayı açar, destek/gizlilik bağlantısı yok
TR_ONLY = ('nf',)
# PinkOrBlue bu dillerde gösterilmez (doğum öncesi cinsiyet açıklaması Hindistan ve Çin'de yasal olarak kısıtlı)
HIDE = {'pob': {'hi', 'zh-Hans', 'zh-Hant'}, 'nc': set(LANG) - {'tr'}}
POB_DOCS = {'tr': ('destek/', 'gizlilik/')}
STR_KEYS = ['title', 'meta_desc', 'h1_a', 'h1_b', 'lead', 'aria_theme', 'aria_lang', 'soon', 'support', 'privacy',
            'kfx_tag', 'kfx_txt', 'kfx_plat', 'tv_tag', 'tv_txt', 'tv_plat', 'nh_tag', 'nh_txt', 'nh_plat',
            'nf_tag', 'nf_txt', 'nf_plat', 'nf_open', 'nf_g_liste', 'nf_g_adil', 'nf_g_mesai', 'pob_tag', 'pob_txt', 'pob_plat', 'pob_open', 'is_tag', 'is_txt', 'is_plat', 'is_open', 'about_h2', 'about_p', 'faq_h2', 'rights']
FAQ_LEN = 5


def e(s):
    return html.escape(str(s), quote=True)


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def load_json(path):
    def no_dupes(pairs):
        keys = [k for k, _ in pairs]
        dup = {k for k in keys if keys.count(k) > 1}
        if dup:
            sys.exit(f'{os.path.relpath(path, ROOT)}: aynı anahtar iki kez var: {sorted(dup)}')
        return dict(pairs)
    return json.loads(read(path), object_pairs_hook=no_dupes)


def check_lang(code, t):
    errs = [f'eksik/boş: {k}' for k in STR_KEYS if not isinstance(t.get(k), str) or not t[k].strip()]
    unknown = set(t) - set(STR_KEYS) - {'faq', '_note'}
    if unknown:
        errs.append(f'bilinmeyen anahtar: {sorted(unknown)}')
    faq = t.get('faq')
    if not (isinstance(faq, list) and len(faq) == FAQ_LEN and all(isinstance(x, list) and len(x) == 2 and all(isinstance(y, str) and y.strip() for y in x) for x in faq)):
        errs.append(f'faq: {FAQ_LEN} adet [soru, cevap] çifti olmalı')
    if '<' in json.dumps(t, ensure_ascii=False):
        errs.append('HTML olamaz')
    if errs:
        sys.exit(f'i18n/{code}.json hatalı:\n  ' + '\n  '.join(errs))


# ---------------------------------------------------------------- kardeş siteler

def sub_langs(repo):
    d = os.path.join(SIBLINGS, repo, '_src', 'i18n')
    if not os.path.isdir(d):
        sys.exit(f'{repo} deposu bulunamadı: {d}')
    return {f[:-5]: load_json(os.path.join(d, f)) for f in os.listdir(d) if f.endswith('.json') and not f.startswith('_')}


def sub_guides(repo):
    """Rehber metinleri ayrı dosyada tutan siteler (WeddingInvite, NobetFormal): _src/guides/<dil>.json; yoksa boş"""
    d = os.path.join(SIBLINGS, repo, '_src', 'guides')
    if not os.path.isdir(d):
        return {}
    return {f[:-5]: load_json(os.path.join(d, f)) for f in os.listdir(d) if f.endswith('.json') and not f.startswith('_')}


def sub_code(code, avail):
    if code in avail:
        return code
    if NEAR.get(code) in avail:
        return NEAR[code]
    return 'en'


def sub_dir(c):
    return '' if c == 'tr' else c.lower() + '/'


def app_links(key, code, S, t=None):
    """(sitedeki dil, ana sayfa, destek, gizlilik, [(rehber adı, adres)]). t: ana sitenin o dildeki metinleri (Nöbet kapsül adları için)"""
    a = APPS[key]
    base = a['url']
    if a.get('soon'):   # yayında olmayan uygulama (Sence): 16 dilde sitesi var
        c = sub_code(code, a['tag'])
        home = base + ('' if c == 'tr' else c + '/')   # Sence klasörleri büyük harfli (zh-Hans/)
        return c, home, None, None, [(n[c], f'{home}#{x}') for x, n in a['guides']]
    if key == 'nc':
        return 'tr', base, None, None, [('Giriş yap', base + 'giris'), ('Davet koduyla kayıt ol', base + 'giris#kayit'), ('Davet kodu iste', base + 'giris#kod')]
    if key == 'nt':
        c = sub_code(code, S['nt'])
        home = base + sub_dir(c)
        return c, home, None, None, [(r['ad'], f"{home}{r['slug']}/") for r in S['nt'][c]['rehber']]
    if key in TR_ONLY:   # yalnız Türkçe site: kapsül yazısı ana sayfanın dilinde, adres Türkçe rehber
        G = S.get('nf_g', {}).get('tr')
        guides = [((t or {}).get(f'nf_g_{x}') or G.get(f'{x}_name', ''), base + (G['adil_slug'] + '/#ek-mesai' if x == 'mesai' else G[f'{x}_slug'] + '/')) for x in a['guides']] if G else []
        return 'tr', base, None, None, guides
    avail = S[key]
    if key == 'pob':   # web uygulaması: dil klasörü + oda kurma sayfası; destek/gizlilik klasör adresli
        c = sub_code(code, avail)
        home = base + sub_dir(c)
        sup, prv = POB_DOCS.get(c, ('support/', 'privacy/'))
        G = S.get('pob_g', {}).get(c)   # rehberler _src/guides/<dil>.json
        return c, home, home + sup, home + prv, [(G[f'{g}_name'], home + G[f'{g}_slug'] + '/') for g in a['guides']] if G else []
    c = sub_code(code, avail)
    t = avail[c]
    home = base + sub_dir(c)
    if key == 'is':   # web davetiyesi: destek/gizlilik sayfası yok; rehberler _src/guides/<dil>.json
        G = S.get('is_g', {}).get(c)
        return c, home, None, None, [(G[f'{g}_name'], home + G[f'{g}_slug'] + '/') for g in a['guides']] if G else []
    G = S.get(key + '_g', {}).get(c, {})   # ek rehberler _src/guides/<dil>.json (TurnuVolt); fikstür aracı gibi araçlar i18n'de
    guides = [(src[f'{g}_name'], home + src[f'{g}_slug'] + '/') for g in a['guides'] for src in [t if f'{g}_slug' in t else G] if f'{g}_slug' in src]
    return c, home, home + 'support.html', home + 'privacy.html', guides


# ---------------------------------------------------------------- sayfa

def flag(code, base):
    c = code.lower()
    return f'<img src="{base}assets/img/flags/{c}.{"png" if c in RASTER_FLAGS else "svg"}" alt="" width="20" height="14" decoding="async">'


def lang_menu(code, built, t, base):
    links = ''.join(f'<a href="{base}{sub_dir(c) or "./"}" hreflang="{c}" lang="{c}"{" aria-current=\"page\"" if c == code else ""}>'
                    f'{flag(c, base)}<span dir="{LANG[c][1]}">{e(LANG[c][2])}</span></a>' for c in built)
    return (f'<details class="lang-menu"><summary class="pill" aria-label="{e(t["aria_lang"])} / Language">{flag(code, base)}'
            f'<span>{e(code.split("-")[0].upper())}</span></summary><nav class="lm-list" aria-label="{e(t["aria_lang"])} / Language">{links}</nav></details>')


def home_url(code):
    return SITE + sub_dir(code)


def card(key, i, code, t, S, base):
    a = APPS[key]
    sc, home, sup, prv, guides = app_links(key, code, S, t)
    name = a['name']
    if key == 'nh':
        name = S['nh'][sc]['brand']
    stores = ''
    hl = '' if sc == code else f' hreflang="{sc}"'
    if a.get('soon'):   # App Store bağlantılı, Google Play "Yakında"
        stores = (f'<a data-goatcounter-click="hub/{code.lower()}/appstore-{key}" class="st" href="{e(a["ios"])}" target="_blank" rel="noopener" aria-label="App Store">'
                  f'<svg class="ic" aria-hidden="true"><use href="#i-apple"/></svg>App Store</a>'
                  f'<span class="st off"><svg class="ic" aria-hidden="true"><use href="#i-play"/></svg>{e(t["soon"])}</span>')
    elif a['ios']:
        ios = a['ios_tr'] if code == 'tr' else a['ios']
        stores = (f'<a data-goatcounter-click="hub/{code.lower()}/appstore-{key}" class="st" href="{e(ios)}" target="_blank" rel="noopener" aria-label="App Store">'
                  f'<svg class="ic" aria-hidden="true"><use href="#i-apple"/></svg>App Store</a>')
        if a['play']:
            play = a['play'] + ('' if code == 'tr' else f'&hl={sc}')
            stores += (f'<a data-goatcounter-click="hub/{code.lower()}/googleplay-{key}" class="st" href="{e(play)}" target="_blank" rel="noopener" aria-label="Google Play">'
                       f'<svg class="ic" aria-hidden="true"><use href="#i-play"/></svg>Google Play</a>')
        else:
            stores += f'<span class="st off"><svg class="ic" aria-hidden="true"><use href="#i-play"/></svg>{e(t["soon"])}</span>'
    else:   # web sitesi: "aç" düğmesi (PinkOrBlue'da parti odası sayfası), kapsüller ayrıca görünür
        target = home + S['pob'][sc]['fx_slug'] + '/' if key == 'pob' else home
        stores = (f'<a data-goatcounter-click="hub/{code.lower()}/open-{key}" class="st" href="{e(target)}"{hl}>'
                  f'<svg class="ic" aria-hidden="true"><use href="#i-arrow"/></svg>{e(S["nt"][sc]["kart"]["open"] if key == "nt" else a.get("open") or t[key + "_open"])}</a>')
    gl_lang = f' lang="{sc}"' if a.get('soon') and sc == 'en' != code else ''
    gl = ''.join(f'<a data-goatcounter-click="hub/{code.lower()}/guide-{key}" href="{e(h)}"{hl}{gl_lang}>{e(n)}</a>' for n, h in guides)
    gl = f'<div class="guides">{gl}</div>' if gl else ''
    tag = S['nt'][sc]['kart']['tag'] if key == 'nt' else a['tag'].get(code, a['tag'][sc]) if 'tag' in a else t[key + '_tag']
    # Sade kart: ikon, ad, tek satır, rehber kapsülleri, mağaza/aç düğmesi. Uzun açıklama (*_txt) yalnız JSON-LD'de,
    # platform/fiyat (*_plat) ve destek/gizlilik bağlantıları uygulamanın kendi sitesinde.
    return f'''<article class="card" style="--a:{a["a"]};--a2:{a["a2"]};--i:{i}">
  <a class="cover" href="{e(home)}"{hl} aria-label="{e(name)}"></a>
  <div class="head"><span class="ico {a["cls"]}"><img src="{base}assets/img/{a["icon"]}" alt="" width="64" height="64"></span>
    <div class="ttl"><h2>{e(name)}</h2><p class="tag"{"" if "tag" not in a or code in a["tag"] else f' lang="{sc}"'}>{e(tag)}</p></div><svg class="ic go" aria-hidden="true"><use href="#i-arrow"/></svg></div>
  {gl}<div class="stores">{stores}</div>
</article>'''


def jsonld(code, t, S):
    graph = [{'@type': 'Organization', '@id': ORG, 'name': 'AnberTech', 'url': SITE, 'email': EMAIL, 'sameAs': ['https://apps.apple.com/developer/id1811127694', 'https://play.google.com/store/apps/dev?id=8544528764901482268', 'https://github.com/AnberTech', 'https://alternativeto.net/user/anbertech/'],
              'logo': SITE + 'assets/img/icon-512.png', 'description': t['lead'],
              'owns': [{'@id': APPS[k]['url'] + '#app'} for k in ORDER if code not in HIDE.get(k, ()) and not APPS[k].get('soon')]}]
    for k in ORDER:
        if code in HIDE.get(k, ()) or APPS[k].get('soon'):
            continue
        a = APPS[k]
        sc, home, *_ = app_links(k, code, S)
        name = S['nh'][sc]['brand'] if k == 'nh' else a['name']
        node = {'@type': 'WebApplication' if not a['ios'] else 'MobileApplication', '@id': a['url'] + '#app', 'name': name,
                'url': home, 'description': S['nt'][sc]['sayfa']['desc'] if k == 'nt' else a.get('txt') or t[k + '_txt'], 'applicationCategory': a['category'],
                'author': {'@id': ORG}, 'publisher': {'@id': ORG}}
        if k == 'nc':   # davet kodlu; fiyat bilgisi yazılmaz
            node.update({'operatingSystem': 'Any (web browser)', 'inLanguage': 'tr'})
        elif k in TR_ONLY:
            node.update({'alternateName': 'Formal Nöbet Çözücü', 'operatingSystem': 'Any (web browser)', 'inLanguage': 'tr', 'isAccessibleForFree': True,
                         'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'TRY'}})
        elif not a['ios']:
            node.update({'operatingSystem': 'Any (web browser)', 'inLanguage': sorted(S[k]), 'isAccessibleForFree': True,
                         'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}})
        else:
            node['operatingSystem'] = 'iOS, iPadOS' + (', Android' if a['play'] else '')
            node['downloadUrl'] = [x for x in (a['ios'], a['play']) if x]
        if k == 'nh':
            node['alternateName'] = 'Grade Calculator' if name != 'Grade Calculator' else 'Not Hesaplayıcı'
        graph.append(node)
    url = home_url(code)
    graph.append({'@type': 'WebSite', '@id': SITE + '#website', 'name': 'AnberTech', 'url': SITE, 'publisher': {'@id': ORG}})
    graph.append({'@type': 'FAQPage', '@id': url + '#faq', 'inLanguage': code, 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']]})
    return ('<script type="application/ld+json">' +
            json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') +
            '</script>')


def build(code, T, built, S, symbols):
    t = T[code]
    base = '' if code == 'tr' else '../'
    url = home_url(code)
    alts = ''.join(f'<link rel="alternate" hreflang="{c}" href="{home_url(c)}">\n' for c in built)
    shown = [k for k in ORDER if code not in HIDE.get(k, ())]
    cards = '\n'.join(card(k, i, code, t, S, base) for i, k in enumerate(shown))
    faq = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in t['faq'])
    page = f'''<!doctype html>
<html lang="{code}" dir="{LANG[code][1]}" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["meta_desc"])}">
<link rel="canonical" href="{url}">
{alts}<link rel="alternate" hreflang="x-default" href="{home_url("en")}">
<link rel="icon" type="image/png" href="{base}assets/img/favicon.png">
<link rel="apple-touch-icon" href="{base}assets/img/apple-touch-icon.png">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e("Günlük işler için sade uygulamalar." if code == "tr" else t["h1_a"] + " " + t["h1_b"])}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{LANG[code][3]}">
<meta property="og:image" content="{SITE}assets/img/og.jpg?v=1">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#08090d">
<link rel="stylesheet" href="{base}assets/style.css?v=9">
<script>try{{var s=localStorage.getItem('ab_theme');var d=s||(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');document.documentElement.setAttribute('data-theme',d)}}catch(e){{}}</script>
<script data-goatcounter="https://anbertech.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
{jsonld(code, t, S)}
</head>
<body>
{symbols}
<div class="aurora" aria-hidden="true"><i></i><i></i><i></i></div>
<div class="wrap">
<header>
<a class="brand" href="./"><img class="logo logo-d" src="{base}assets/img/logo-mark.png" alt="" width="34" height="31"><img class="logo logo-l" src="{base}assets/img/logo-mark-ink.png" alt="" width="34" height="31"><span>Anber<span style="color: #D4AF37;">Tech</span></span></a>
  <div class="tools">{lang_menu(code, built, t, base)}
  <button class="pill sq" id="theme" type="button" aria-label="{e(t["aria_theme"])}"><span class="sun">☀</span><span class="moon">☾</span></button></div>
</header>
<main>
  <section class="hero">
    <h1>{e(t["h1_a"])} <span class="grad">{e(t["h1_b"])}</span></h1>
    <p class="sub">{e(t["lead"])}</p>
  </section>
  <section class="grid">
{cards}
  </section>
  <section class="about"><h2>{e(t["about_h2"])}</h2><p>{e(t["about_p"])}</p></section>
  <section class="faq"><h2>{e(t["faq_h2"])}</h2>{faq}</section>
</main>
<footer>
  <a class="mail" href="mailto:{EMAIL}">{EMAIL}</a>
  <span>© 2026 AnberTech · {e(t["rights"])}</span>
</footer>
</div>
<script src="{base}assets/app.js?v=2"></script>
</body>
</html>
'''
    write(os.path.join(ROOT, sub_dir(code), 'index.html'), page)


def lastmod(rel):
    """Sayfanın gerçek son değişiklik tarihi (derleme tarihi değil): commit'lenmemiş değişiklik varsa bugün, yoksa son commit günü."""
    p = os.path.join(ROOT, rel)
    try:
        if not subprocess.run(['git', 'status', '--porcelain', '--', p], cwd=ROOT, capture_output=True, text=True).stdout.strip():
            d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', p], cwd=ROOT, capture_output=True, text=True).stdout.strip()
            if d:
                return d
    except OSError:
        pass
    return datetime.date.today().isoformat()


def lastmod_url(u, kok):
    k = u[len(kok):]
    return lastmod(k + 'index.html' if not k or k.endswith('/') else k)


def build_sitemap(built):
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for c in built:
        out.append(f'  <url><loc>{home_url(c)}</loc><lastmod>{lastmod_url(home_url(c), SITE)}</lastmod><priority>1.0</priority>')
        out += [f'    <xhtml:link rel="alternate" hreflang="{c2}" href="{home_url(c2)}" />' for c2 in built]
        out.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{home_url("en")}" />')
        out.append('  </url>')
    out.append('</urlset>')
    write(os.path.join(ROOT, 'sitemap.xml'), '\n'.join(out) + '\n')


def build_llms(S):
    _, kh, *_ , kg = app_links('kfx', 'en', S)
    _, th, *_ , tg = app_links('tv', 'en', S)
    _, nhh, *_ , ng = app_links('nh', 'en', S)
    lines = [
        '# AnberTech',
        '',
        '> AnberTech is an independent app developer from Turkey. It makes simple mobile apps and free web tools, each for one everyday job: '
        'hair salon appointments (Kuafix), tournaments and fixtures (TurnuVolt), grade and GPA calculation (Not Hesaplayıcı / Grade Calculator) '
        'on-call rosters for doctors (Resmî Liste Yapıcı), live online gender reveal parties (PinkOrBlue), online wedding invitations (WeddingInvite) and shared daily prayer tracking (NamazTogether).',
        '',
        '## Apps',
        '',
        f'- [Kuafix](https://kuafix.anbertech.app/): hair salon and barber booking app for Turkey (one app for hairdressers and customers): booking calendar, '
        'payment and income tracking, busy-hour statistics, online booking and AI hairstyle try-on. iPhone, iPad and Android. The app is in Turkish. '
        'Free to download and free for customers; hairdresser panel needs Hairdresser Premium (399 TL/month) after a 1-month free trial. '
        f'Guides: {", ".join(h for _, h in kg)}. Details: https://kuafix.anbertech.app/llms.txt',
        f'- [TurnuVolt](https://turnuvolt.anbertech.app/): tournament and league organizer for any game, from football to chess and esports: league and knockout fixtures, '
        'scores, standings, podium. iPhone, iPad and Android, 33 languages, one-time purchase. '
        f'Free web fixture generator: {tg[0][1]}. Details: https://turnuvolt.anbertech.app/llms.txt',
        f'- [Not Hesaplayıcı / Grade Calculator](https://nothesaplayici.anbertech.app/): course average, the final exam grade needed to pass, and GPA (GANO) tracking. '
        'Free, ad-free, offline, no account. iPhone, iPad and Android, 17 languages. '
        f'Free web calculators: {", ".join(h for _, h in ng)}. Details: https://nothesaplayici.anbertech.app/llms.txt',
        f'- [Resmî Liste Yapıcı](https://formalnobet.anbertech.app/): free in-browser tool that builds balanced monthly on-call (nöbet) schedules for hospital doctors '
        f'around overtime targets, leave and holidays. Turkish. Details: https://formalnobet.anbertech.app/llms.txt',
        '- [Nöbet Çözücü](https://nobet.anbertech.app/): web app that prepares monthly duty rosters (nöbet listesi) for doctors, nurses and all '
        'healthcare staff: leave, requests and rest rules, teamwork on the same roster, Excel, Word and PDF export. Turkish. Sign-up needs an invite code '
        f'(request one at {EMAIL}). Separate from Resmî Liste Yapıcı, which needs no account.',
        '',
        f'- [PinkOrBlue](https://pinkorblue.anbertech.app/): free online gender reveal party in the browser. Parents share one link; family and friends (around 30 people) '
        'vote boy or girl, add guesses, inflate one balloon together by tapping and see the result on every screen in the same second; message wall, '
        'mini game and Instagram story card. No app or account, room data deleted 7 days after the party, 15 languages. '
        f'Create a room: https://pinkorblue.anbertech.app/en/virtual-gender-reveal/ (Turkish: https://pinkorblue.anbertech.app/cinsiyet-partisi/). Details: https://pinkorblue.anbertech.app/llms.txt',
        f'- [WeddingInvite](https://wedding.anbertech.app/): online wedding and engagement invitation in the browser: opening animation, '
        'music, countdown, directions, weather, add-to-calendar and RSVP in one link. No app or account. '
        f'Live demo in {len(S["is"])} languages (Elif & Ege, sample data); English: https://wedding.anbertech.app/en/. Details: https://wedding.anbertech.app/llms.txt',
        f'- [NamazTogether](https://namaz.anbertech.app/): free web page for tracking the five daily prayers (namaz) with family and friends. One person sets up a group and '
        'shares one link; everyone marks prayers as prayed or made up (kaza) and sees the group day view, monthly calendar and summary. '
        f'No app, account or password. {len(S["nt"])} languages. Details: https://namaz.anbertech.app/llms.txt',
        f'- [Sence](https://sence.anbertech.app/en/): on the App Store (iPhone and iPad), coming soon to Google Play. Ask a question under a nickname and the crowd votes: '
        'Yes/No, Pick (2–4 options) or Rate (0–10); votes stay private, only the numbers are shown. 16 languages, 18+. '
        f'Details: https://sence.anbertech.app/llms.txt',
        '',
        '## Contact',
        '',
        f'- {EMAIL}',
        '',
    ]
    write(os.path.join(ROOT, 'llms.txt'), '\n'.join(lines))


def main():
    T = {}
    for code, *_ in LANGS:
        p = os.path.join(SRC, 'i18n', f'{code}.json')
        if os.path.exists(p):
            T[code] = load_json(p)
            check_lang(code, T[code])
    built = [c for c, *_ in LANGS if c in T]
    if not {'tr', 'en'} <= set(built):
        sys.exit('i18n/tr.json ve i18n/en.json gerekli')
    S = {'kfx': sub_langs('Kuafix'), 'tv': sub_langs('TurnuVolt'), 'nh': sub_langs('NotHesaplayici'), 'pob': sub_langs('PinkOrBlue'),
         'is': sub_langs('WeddingInvite'), 'is_g': sub_guides('WeddingInvite'), 'nf_g': sub_guides('NobetFormal'), 'pob_g': sub_guides('PinkOrBlue'), 'tv_g': sub_guides('TurnuVolt')}
    nt_dil = os.path.join(SIBLINGS, 'NamazTogether', '_src', 'dil')
    S['nt'] = {f[:-5]: load_json(os.path.join(nt_dil, f)) for f in os.listdir(nt_dil) if f.endswith('.json')}
    symbols = read(os.path.join(SRC, 'symbols.svg')).strip()
    for c in built:
        build(c, T, built, S, symbols)
    build_sitemap(built)
    build_llms(S)
    print('üretildi:', ', '.join(built))


if __name__ == '__main__':
    main()
