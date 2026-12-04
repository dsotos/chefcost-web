#!/usr/bin/env python3
"""Genera la web de ChefCost en 6 idiomas a partir de src/page.template.html y src/i18n.py.

Uso: python3 build.py
Salida: index.html (español), en/, fr/, de/, it/, pt/, sitemap.xml, robots.txt
y el paquete de despliegue deploy/chefcost-web.zip para Hostinger.
"""
import html
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'src'))
from i18n import LANGS, T  # noqa: E402

BASE = 'https://escandallo.aetherixai.com/'
PLAY = 'https://play.google.com/store/apps/details?id=com.chefcost.pro'
X_DEFAULT = 'en'


def url(lang):
    return BASE + T[lang]['path']


def e(s):
    return html.escape(s, quote=True)


def render(lang):
    d = T[lang]
    tpl = open(os.path.join(ROOT, 'src', 'page.template.html'), encoding='utf-8').read()
    # referrer con UTM: Play Console atribuye la instalacion a la web y al idioma de la pagina
    play = PLAY + '&hl=' + d['hl'] + '&referrer=utm_source%3Dweb_escandallo%26utm_medium%3Dweb%26utm_campaign%3Dweb_' + lang
    hreflang = '\n'.join(
        f'<link rel="alternate" hreflang="{T[l]["hl"] if l == "pt" else l}" href="{url(l)}">' for l in LANGS
    ) + f'\n<link rel="alternate" hreflang="x-default" href="{url(X_DEFAULT)}">'
    lang_links = ''.join(
        f'<a href="{"/" + T[l]["path"]}" hreflang="{l}" lang="{l}"' + (' aria-current="page"' if l == lang else '') + f'>{T[l]["label"]}</a>'
        for l in LANGS
    )
    cfg = dict(units=d['units'], sample=d['sample'], dec=d['dec'], tho=d['tho'],
               suffix=d['suffix'], tight=d['tight'], t=d['t'])
    rep = {
        'lang': 'pt-PT' if lang == 'pt' else lang,
        'title': e(d['title']),
        'description': e(d['description']),
        'og_description': e(d['og_description']),
        'og_locale': d['og_locale'],
        'canonical': url(lang),
        'hreflang': hreflang,
        'home': '/' + d['path'],
        'lang_nav': e(d['lang_nav']),
        'lang_links': lang_links,
        'play': e(play),
        'download_short': e(d['download_short']),
        'h1': e(d['h1']),
        'hero_p': e(d['hero_p']),
        'download_long': e(d['download_long']),
        'tags': ''.join(f'<span class="tag">{e(t)}</span>' for t in d['tags']),
        'calc_anchor': d['calc_anchor'],
        'calc_h2': e(d['calc_h2']),
        'calc_lead': e(d['calc_lead']),
        'l_recipe': e(d['l_recipe']),
        'l_portions': e(d['l_portions']),
        'l_currency': e(d['l_currency']),
        'sample_name': e(d['sample_name']),
        'currency_options': ''.join(f'<option value="{e(v)}">{e(lbl)}</option>' for v, lbl in d['currencies']),
        'steps': d['steps'],  # lleva <b>, se escribe tal cual
        'add_ing': e(d['add_ing']),
        'l_waste': e(d['l_waste']),
        'l_fc': e(d['l_fc']),
        'params_note': e(d['params_note']),
        'r_total': e(d['r_total']),
        'r_portion': e(d['r_portion']),
        'r_price': e(d['r_price']),
        'formula_note': e(d['formula_note']),
        'cta_text': e(d['cta_text']),
        'cta_btn': e(d['cta_btn']),
        'feat_h2': e(d['feat_h2']),
        'feat_lead': e(d['feat_lead']),
        'features': '\n'.join(
            f'   <div class="card"><span class="ico">{i}</span><h3>{e(h)}</h3><p>{e(p)}</p></div>' for i, h, p in d['features']),
        'price_h2': e(d['price_h2']),
        'price_lead': e(d['price_lead']),
        'free_h3': e(d['free_h3']),
        'free_list': ''.join(f'<li>{e(x)}</li>' for x in d['free_list']),
        'pro_h3': e(d['pro_h3']),
        'pro_list': ''.join(f'<li>{e(x)}</li>' for x in d['pro_list']),
        'faq_h2': e(d['faq_h2']),
        'faq': '\n'.join(f'  <details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in d['faq']),
        'footer_by': e(d['footer_by']),
        'privacy': e(d['privacy']),
        'terms': e(d['terms']),
        'cfg_json': json.dumps(cfg, ensure_ascii=False).replace('</', '<\\/'),
    }
    out = tpl
    for k, v in rep.items():
        out = out.replace('{{' + k + '}}', str(v))
    if '{{' in out:
        raise SystemExit(f'{lang}: placeholder sin rellenar cerca de: ' + out[out.index('{{'):out.index('{{') + 40])
    return out


def main():
    files = []
    for lang in LANGS:
        rel = T[lang]['path'] + 'index.html'
        path = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(render(lang))
        files.append(rel)

    # sitemap con las alternativas de idioma
    alts = ''.join(
        f'\n    <xhtml:link rel="alternate" hreflang="{T[l]["hl"] if l == "pt" else l}" href="{url(l)}"/>' for l in LANGS
    ) + f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{url(X_DEFAULT)}"/>'
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
    for l in LANGS:
        sm += f'\n  <url>\n    <loc>{url(l)}</loc>{alts}\n  </url>'
    sm += '\n</urlset>\n'
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
    open(os.path.join(ROOT, 'robots.txt'), 'w', encoding='utf-8').write(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
    files += ['sitemap.xml', 'robots.txt']

    os.makedirs(os.path.join(ROOT, 'deploy'), exist_ok=True)
    with zipfile.ZipFile(os.path.join(ROOT, 'deploy', 'chefcost-web.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for rel in files:
            z.write(os.path.join(ROOT, rel), rel)
    print('Generado:', ', '.join(files), '+ deploy/chefcost-web.zip')


if __name__ == '__main__':
    main()
