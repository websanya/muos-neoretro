#!/usr/bin/env python3
"""Generate pre-rendered static EN/RU HTML, 404.html, JSON-LD @graph, sitemap.xml,
llms.txt, and Markdown mirrors for the NeoRetro for muOS landing page from the single
source of truth in site/app.js.

Usage:
  python3 tools/build-site.py          # write generated static files into site/
  python3 tools/build-site.py --check  # verify site/ matches generated output & hygiene rules
"""
from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = REPO_ROOT / "site"
APP_JS = SITE_DIR / "app.js"
CHANGELOG_MD = REPO_ROOT / "CHANGELOG.md"

HUB_URL = "https://websanya.github.io/"
BASE_URL = "https://websanya.github.io/muos-neoretro/"
RU_URL = "https://websanya.github.io/muos-neoretro/ru/"
OBSERVER_URL = "https://websanya.github.io/muos-observer/"
OBSERVER_RU_URL = "https://websanya.github.io/muos-observer/ru/"
PERSON_ID = "https://websanya.ru/#/schema/person/d2396e7429f1981ab0b746873ae3a117"
VERIFIED_PROFILES = [
    "https://websanya.ru/",
    "https://github.com/websanya",
    "https://t.me/websanya",
    "https://habr.com/ru/users/websanya/",
    "https://contacts.usetech.ru/websanya/",
]
PERSON_SAME_AS = [u for u in VERIFIED_PROFILES if u != "https://websanya.ru/"]

CSP_POLICY = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self'; "
    "font-src 'self'; "
    "img-src 'self' data:; "
    "media-src 'self'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "form-action 'none';"
)


def extract_site_data() -> dict:
    src = APP_JS.read_text(encoding="utf-8")
    start_marker = "/* __SITE_DATA_START__ */"
    end_marker = "/* __SITE_DATA_END__ */"
    s_idx = src.find(start_marker)
    e_idx = src.find(end_marker)
    if s_idx < 0 or e_idx < 0 or e_idx <= s_idx:
        raise RuntimeError("Missing __SITE_DATA_START__ / __SITE_DATA_END__ markers in site/app.js")
    data_block = src[s_idx + len(start_marker) : e_idx]
    node_script = (
        data_block
        + "\nprocess.stdout.write(JSON.stringify({RELEASE, ECOSYSTEM_LINKS, LOCALIZED_DOC_LINKS, CODE_SNIPPETS, I18N}));\n"
    )
    proc = subprocess.run(
        ["node"],
        input=node_script,
        text=True,
        capture_output=True,
        check=True,
    )
    return json.loads(proc.stdout)


def e(val: str) -> str:
    return html.escape(str(val), quote=True)


def plain_md(val: str) -> str:
    """Convert NBSP to regular ASCII space for clean head metadata, Markdown, and JSON-LD."""
    return str(val).replace("\u00a0", " ").replace("\u202f", " ")


def build_json_ld(data: dict, lang: str) -> str:
    d = data["I18N"][lang]
    eco = data["ECOSYSTEM_LINKS"]
    rel = data["RELEASE"]
    version = rel["version"]
    release_date = rel["date"]
    published_date = rel["published"]
    is_ru = lang == "ru"
    page_url = RU_URL if is_ru else BASE_URL
    og_img = f"{BASE_URL}og-image-ru.png" if is_ru else f"{BASE_URL}og-image.png"
    readme_url = (
        "https://github.com/websanya/muos-neoretro/blob/main/README.ru.md"
        if is_ru
        else "https://github.com/websanya/muos-neoretro/blob/main/README.md"
    )
    obs_link = OBSERVER_RU_URL if is_ru else OBSERVER_URL

    person_name = "Александр Гончаров" if is_ru else "Alexander Goncharov"
    person_alt = (
        ["websanya", "Alexander Goncharov", "Вебсаня"]
        if is_ru
        else ["websanya", "Александр Гончаров", "Вебсаня"]
    )

    if is_ru:
        sw_desc = (
            "Темная и светлая темы (.muxthm) для muOS (MustardOS) 2601.0 Jacaranda, 2606.0 Andromeda и 2612 Supernova "
            "с отдельной версткой под 5 родных разрешений (640x480, 720x480, 720x720, 1024x768, 1280x720), "
            "1 094 собственными монохромными иконками меню, непрозрачными оверлеями поверх Pickles и RetroArch, "
            "а также палитрами Theme Lab для загрузки, перезагрузки и выключения в JSON. "
            "Companion распознает 32 идентификатора плат Supernova (12 собственных рендеров, общие корпуса для Brick Pro, "
            "Smart Pro S, RG35XX 2024 и OG, эмблема NeoRetro как запасной вариант). "
            "Экраны вне 5 родных разрешений (V10 480x320, RG Vita Pro 1920x1080) используют ассеты 640x480."
        )
        sw_features = [
            "Отдельная верстка под 5 родных разрешений muOS: 640x480, 720x480, 720x720, 1024x768, 1280x720",
            "Темная и светлая темы, 6 акцентов с синхронными конфигами RGB-подсветки стиков rgbconf.sh",
            "1 094 пользовательские монохромные иконки меню во всех разделах muOS",
            "Непрозрачные HUD-оверлеи 0..9 для яркости и батареи (и громкости на 2601/2606) поверх Pickles и RetroArch",
            "Классический список Explore из коробки и переключатель на гибрид или карусель через Companion",
        ]
        comp_desc = (
            "Дополнительные пакеты Task Toolkit без SSH: NeoRetro-Companion-Supernova.muxzip для 2612 Supernova "
            "через hook/startup/ и NeoRetro-Companion.muxzip "
            "для 2601 Jacaranda и 2606 Andromeda через init/, оба из 3 сценариев: "
            "графика под 12 моделей консолей, карточки всех 82 официальных платформ muOS, "
            "безопасная геометрия правой панели для обложек, фоновые коллажи коллекций, "
            "виды Explore, синхронизация тем RetroArch (Ozone, XMB, RGUI), смена День/Ночь "
            "и откат Uninstall & Restore, интерфейс на EN или RU по языку muOS."
        )
        comp_req = "Встроенные в muOS 2601.0 Jacaranda, 2606.0 Andromeda и 2612 Supernova, Python 3.11 stdlib, POSIX sh и ImageMagick"
        v1_name = "NeoRetro: 21-секундная заставка на 7 консолей"
        v1_desc = plain_md(d["efficiency"]["clipCaptions"]["screensaver"])
        v2_name = "NeoRetro: 60-секундная запись вживую на Anbernic RG 40XX H (muOS 2606.0 Andromeda)"
        v2_desc = plain_md(d["efficiency"]["clipCaptions"]["walkthrough"])
        sw_req = "muOS 2601.0 Jacaranda, 2606.0 Andromeda и 2612 Supernova, на консолях 640x480, 720x480, 720x720, 1024x768 или 1280x720"
        hub_crumb = "Проекты websanya"
        page_crumb = "NeoRetro для muOS"
    else:
        sw_desc = (
            "Dark and Light .muxthm theme pair for muOS (MustardOS) 2601.0 Jacaranda, 2606.0 Andromeda, and 2612 Supernova "
            "with native layouts for 640x480, 720x480, 720x720, 1024x768, and 1280x720 handhelds, "
            "1,094 custom monochrome menu icons, opaque Pickles and RetroArch HUD overlays, "
            "32 recognized Supernova board IDs with 12 dedicated renders, shared-shell renders for Brick Pro, "
            "Smart Pro S, RG35XX 2024 and OG, a NeoRetro emblem fallback, 640x480 theme asset fallback for "
            "off-native screens such as V10 480x320 and RG Vita Pro 1920x1080, Theme Lab boot/reboot/shutdown "
            "palette JSONs, and an optional no-SSH Companion pack covering all 82 official muOS platforms."
        )
        sw_features = [
            "Dedicated layouts for 5 native muOS resolutions: 640x480, 720x480, 720x720, 1024x768, 1280x720",
            "Dark and Light themes with 6 accent alternates and matching rgbconf.sh stick LED configs",
            "1,094 custom monochrome menu glyphs across muOS Settings, Apps, Archive Manager, and Task Toolkit",
            "Opaque 0..9 in-game brightness and battery HUD overlays (plus volume on 2601/2606) for Pickles and RetroArch",
            "Classic List Explore out of the box with Hybrid and 3-slot horizontal carousel via Companion",
        ]
        comp_desc = (
            "Optional no-SSH Task Toolkit packs: NeoRetro-Companion-Supernova.muxzip for 2612 Supernova "
            "via hook/startup/ and NeoRetro-Companion.muxzip "
            "for 2601 Jacaranda and 2606 Andromeda via init/, each with 3 ordered scripts: "
            "12-handheld device artwork, all 82 official muOS platform cards, safe right pane cover "
            "geometry, 0% idle collection collages, Explore view switching, opt-in RetroArch theme "
            "sync (Ozone, XMB, RGUI), Day/Night switching, and full Uninstall & Restore rollback, "
            "with the UI following your muOS language (EN or RU)."
        )
        comp_req = "muOS 2601.0 Jacaranda, 2606.0 Andromeda, and 2612 Supernova, built-in Python 3.11 stdlib, POSIX sh, and ImageMagick"
        v1_name = "NeoRetro 21-second 7-console screensaver loop"
        v1_desc = plain_md(d["efficiency"]["clipCaptions"]["screensaver"])
        v2_name = "NeoRetro 60-second live walkthrough on Anbernic RG 40XX H (muOS 2606.0 Andromeda)"
        v2_desc = plain_md(d["efficiency"]["clipCaptions"]["walkthrough"])
        sw_req = "muOS 2601.0 Jacaranda, 2606.0 Andromeda, and 2612 Supernova, on 640x480, 720x480, 720x720, 1024x768, or 1280x720 handhelds"
        hub_crumb = "websanya Open Source"
        page_crumb = "NeoRetro for muOS"

    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Person",
                "@id": PERSON_ID,
                "name": person_name,
                "alternateName": person_alt,
                "url": "https://websanya.ru/",
                "sameAs": PERSON_SAME_AS,
            },
            {
                "@type": "WebSite",
                "@id": f"{HUB_URL}#website",
                "url": HUB_URL,
                "name": "websanya Open Source",
                "inLanguage": ["en", "ru"],
                "author": {"@id": PERSON_ID},
            },
            {
                "@type": "BreadcrumbList",
                "@id": f"{page_url}#breadcrumb",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": 1,
                        "name": hub_crumb,
                        "item": HUB_URL,
                    },
                    {
                        "@type": "ListItem",
                        "position": 2,
                        "name": page_crumb,
                        "item": page_url,
                    },
                ],
            },
            {
                "@type": "WebPage",
                "@id": f"{page_url}#webpage",
                "url": page_url,
                "name": plain_md(d["meta"]["title"]),
                "description": plain_md(d["meta"]["description"]),
                "inLanguage": "ru" if is_ru else "en",
                "isPartOf": {"@id": f"{HUB_URL}#website"},
                "breadcrumb": {"@id": f"{page_url}#breadcrumb"},
                "mainEntity": {"@id": f"{BASE_URL}#software"},
                "author": {"@id": PERSON_ID},
                "relatedLink": [obs_link, "https://websanya.ru/"],
                "primaryImageOfPage": {
                    "@type": "ImageObject",
                    "url": og_img,
                    "width": 1280,
                    "height": 640,
                },
            },
            {
                "@type": ["SoftwareApplication", "SoftwareSourceCode"],
                "@id": f"{BASE_URL}#software",
                "name": "NeoRetro for muOS",
                "alternateName": ["NeoRetro Dark", "NeoRetro Light", "muos-neoretro"],
                "description": sw_desc,
                "url": BASE_URL,
                "applicationCategory": "DesktopEnhancementApplication",
                "operatingSystem": "muOS 2601.0 Jacaranda, 2606.0 Andromeda, and 2612 Supernova (Linux ARM64)",
                "softwareVersion": version,
                "datePublished": published_date,
                "dateModified": release_date,
                "license": eco["licenseUrl"],
                "codeRepository": eco["repoUrl"],
                "programmingLanguage": ["Python", "POSIX Shell"],
                "downloadUrl": [eco["darkUrl"], eco["lightUrl"]],
                "installUrl": f"{page_url}#install",
                "softwareRequirements": sw_req,
                "softwareHelp": {"@type": "WebPage", "url": readme_url},
                "author": {"@id": PERSON_ID},
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "screenshot": [
                    f"{BASE_URL}assets/multi-res-gallery.webp",
                    f"{BASE_URL}assets/screens/dark_list.webp",
                    f"{BASE_URL}assets/screens/light_list.webp",
                    f"{BASE_URL}assets/screens/dark_carousel.webp",
                    f"{BASE_URL}assets/screens/light_carousel.webp",
                    f"{BASE_URL}assets/screens/dark_hud_gameplay.webp",
                ],
                "featureList": sw_features,
                "softwareAddOn": {"@id": f"{BASE_URL}#companion"},
                "mentions": {"@id": f"{OBSERVER_URL}#software"},
            },
            {
                "@type": ["SoftwareApplication", "SoftwareSourceCode"],
                "@id": f"{BASE_URL}#companion",
                "name": "NeoRetro Companion",
                "description": comp_desc,
                "applicationCategory": "UtilitiesApplication",
                "operatingSystem": "muOS 2601.0 Jacaranda, 2606.0 Andromeda, and 2612 Supernova",
                "softwareVersion": version,
                "license": eco["licenseUrl"],
                "codeRepository": eco["repoUrl"],
                "downloadUrl": [eco["companionSupernovaUrl"], eco["companionUrl"]],
                "softwareRequirements": comp_req,
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "author": {"@id": PERSON_ID},
            },
            {
                "@type": "VideoObject",
                "@id": f"{page_url}#video-screensaver",
                "name": v1_name,
                "description": v1_desc,
                "thumbnailUrl": f"{BASE_URL}assets/screens/light_carousel.webp",
                "contentUrl": f"{BASE_URL}assets/video/screensaver_light.mp4",
                "uploadDate": "2026-12-06T00:00:00Z",
                "duration": "PT21S",
            },
            {
                "@type": "VideoObject",
                "@id": f"{page_url}#video-walkthrough",
                "name": v2_name,
                "description": v2_desc,
                "thumbnailUrl": f"{BASE_URL}assets/screens/light_main.webp",
                "contentUrl": f"{BASE_URL}assets/video/rg40xxh_live_walkthrough.mp4",
                "uploadDate": "2026-12-06T00:00:00Z",
                "duration": "PT60S",
            },
            {
                "@type": "HowTo",
                "@id": f"{page_url}#howto-install",
                "name": plain_md(d["install"]["title"]),
                "description": plain_md(d["install"]["subhead"]),
                "inLanguage": "ru" if is_ru else "en",
                "step": [
                    {
                        "@type": "HowToStep",
                        "position": idx + 1,
                        "name": plain_md(s["title"]),
                        "text": plain_md(s["body"]),
                    }
                    for idx, s in enumerate(d["install"]["steps"])
                ],
            },
            {
                "@type": "FAQPage",
                "@id": f"{page_url}#faq",
                "inLanguage": "ru" if is_ru else "en",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": plain_md(it["q"]),
                        "acceptedAnswer": {"@type": "Answer", "text": plain_md(it["a"])},
                    }
                    for it in d["faq"]["items"]
                ],
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False, indent=2).replace("</", "<\\/")


def zoom_badge_svg() -> str:
    return (
        '<span class="zoom-badge" aria-hidden="true">'
        '<svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square">'
        '<path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4"/>'
        "</svg></span>"
    )


def render_explore_panels_html(d: dict, prefix: str) -> str:
    panels_html = []
    for tab_key in ("list", "hybrid", "carousel"):
        p = d["exploreModes"]["panels"][tab_key]
        shots = p["shotsLight"]
        is_dual = len(shots) > 1
        hidden_attr = "" if tab_key == "list" else " hidden"
        grid_cls = "hw-body explore-panel-grid is-dual" if is_dual else "hw-body explore-panel-grid"
        stage_cls = "explore-shot-stage dual" if is_dual else "explore-shot-stage"
        bullets_html = "\n".join(f"                <li>{e(b)}</li>" for b in p["bullets"])
        shots_html = "\n".join(
            f'              <figure class="explore-shot-card">'
            f'<button type="button" class="lightbox-trigger" aria-label="{e(s["cap"])}">'
            f'<img src="{prefix}{e(s["src"])}" alt="{e(s["cap"])}" width="640" height="480" loading="lazy" decoding="async">'
            f'{zoom_badge_svg()}</button>'
            f'<figcaption class="explore-shot-cap">{e(s["cap"])}</figcaption>'
            f"</figure>"
            for s in shots
        )
        panels_html.append(
            f"""        <div class="hw-card stack-panel" id="explore-panel-{tab_key}" role="tabpanel" aria-labelledby="tab-{tab_key}"{hidden_attr}>
          <div class="hw-bar">
            <div class="hw-bar-left">
              <span class="hw-led led-cobalt" aria-hidden="true"></span>
              <span class="hw-bar-eyebrow">{e(p["audience"])}</span>
            </div>
            <span class="hw-bar-tag">{e(p["tag"])}</span>
          </div>
          <div class="{grid_cls}">
            <div class="stack-details">
              <div class="stack-details-head">
                <h3 class="card-title">{e(p["title"])}</h3>
                <p class="card-summary">{e(p["summary"])}</p>
              </div>
              <ul class="bullet-list">
{bullets_html}
              </ul>
            </div>
            <div class="{stage_cls}">
{shots_html}
            </div>
          </div>
        </div>"""
        )
    return "\n".join(panels_html)


def build_html(data: dict, lang: str) -> str:
    is_ru = lang == "ru"
    d = data["I18N"][lang]
    a11y = d["a11y"]
    eco = {**data["ECOSYSTEM_LINKS"], **data["LOCALIZED_DOC_LINKS"][lang]}
    prefix = "../" if is_ru else ""
    page_url = RU_URL if is_ru else BASE_URL
    md_url = f"{RU_URL}index.md" if is_ru else f"{BASE_URL}index.md"
    og_img = f"{BASE_URL}og-image-ru.png" if is_ru else f"{BASE_URL}og-image.png"
    og_alt = (
        "NeoRetro Dark и Light для muOS Andromeda и Supernova на Anbernic RG 40XX H: экраны Explore и компактная шкала 320x40"
        if is_ru
        else "NeoRetro Dark and Light themes for muOS Andromeda and Supernova on Anbernic RG 40XX H showing Explore screens and 320x40 volume bar"
    )
    og_locale = "ru_RU" if is_ru else "en_US"
    og_locale_alt = "en_US" if is_ru else "ru_RU"

    head_title = plain_md(d["meta"]["title"])
    head_desc = plain_md(d["meta"]["description"])

    lang_nav = (
        '<a class="seg-btn" href="../" hreflang="en" lang="en">EN</a>\n'
        '          <a class="seg-btn" href="./" aria-current="page">RU</a>'
        if is_ru
        else '<a class="seg-btn" href="./" aria-current="page">EN</a>\n'
        '          <a class="seg-btn" href="ru/" hreflang="ru" lang="ru">RU</a>'
    )
    rel_me_tags = "\n".join(f'  <link rel="me" href="{u}">' for u in VERIFIED_PROFILES)

    explore_tabs_html = "\n".join(
        f'          <button type="button" class="stack-tab" role="tab" id="tab-{tab["id"]}" '
        f'aria-selected="{"true" if idx == 0 else "false"}" '
        f'aria-controls="explore-panel-{tab["id"]}"'
        f'{"" if idx == 0 else " tabindex=\"-1\""} data-explore-tab="{tab["id"]}">\n'
        f'            <span class="tab-audience">{e(tab["audience"])}</span>\n'
        f'            <span class="tab-label">{e(tab["label"])}</span>\n'
        f"          </button>"
        for idx, tab in enumerate(d["exploreModes"]["tabs"])
    )
    explore_panels_html = render_explore_panels_html(d, prefix)

    res_rows_html = "\n".join(
        f"              <tr>"
        f'<th scope="row">{e(r[0])}</th>'
        f"<td><code>{e(r[1])}</code></td>"
        f"<td>{e(r[2])}</td>"
        f"<td>{e(r[3])}</td>"
        f"</tr>"
        for r in d["resolutions"]["rows"]
    )

    captures_html = "\n".join(
        f'          <figure class="capture-card">'
        f'<button type="button" class="lightbox-trigger capture-img-wrap" aria-label="{e(it["title"])}">'
        f'<img src="{prefix}{e(it["light"])}" alt="{e(it["title"])}" width="640" height="480" loading="lazy" decoding="async">'
        f'{zoom_badge_svg()}</button>'
        f'<figcaption class="capture-meta">'
        f'<div class="capture-top"><h3>{e(it["title"])}</h3><span class="mono-pill">{e(it["badge"])}</span></div>'
        f"<p>{e(it['desc'])}</p>"
        f"</figcaption></figure>"
        for it in d["captures"]["items"]
    )

    companion_html = "\n".join(
        f'          <article class="panel-card eng-card">'
        f'<span class="mono-pill">{e(c["tag"])}</span>'
        f"<h3>{e(c['title'])}</h3>"
        f"<p>{e(c['body'])}</p>"
        f"</article>"
        for c in d["companion"]["cards"]
    )

    install_steps_html = "\n".join(
        f'                <li class="step-item">'
        f'<span class="step-num">{e(s["num"])}</span>'
        f"<div><h3>{e(s['title'])}</h3><p>{e(s['body'])}</p></div>"
        f"</li>"
        for s in d["install"]["steps"]
    )

    faq_html = "\n".join(
        f'            <details class="faq-item">'
        f'<summary><span>{e(it["q"])}</span><span class="faq-toggle-icon" aria-hidden="true"></span></summary>'
        f'<p class="faq-answer">{e(it["a"])}</p>'
        f"</details>"
        for it in d["faq"]["items"]
    )

    walkthrough_link_text = "Открыть видео 60 сек (MP4)" if is_ru else "Direct 60s walkthrough (MP4)"
    multi_res_alt = (
        "Раскладки NeoRetro под все 5 родных разрешений muOS: 640x480, 720x480, 720x720, 1024x768 и 1280x720"
        if is_ru
        else "NeoRetro 5 native resolution layouts for muOS: 640x480, 720x480, 720x720, 1024x768, and 1280x720"
    )
    chassis_alt = (
        "Корпус Anbernic RG 40XX H с интерактивным превью темы NeoRetro для muOS"
        if is_ru
        else "Anbernic RG 40XX H matte black handheld shell running NeoRetro for muOS"
    )
    screen_fallback_alt = (
        "Экран списка Explore темы NeoRetro на Anbernic RG 40XX H (640x480)"
        if is_ru
        else "NeoRetro Explore List preview on Anbernic RG 40XX H (640x480)"
    )
    initial_readout = (
        f'{d["demo"]["screens"]["list"]} • Nintendo Super Famicom (64)'
    )

    bench = d["efficiency"]["bench"]
    json_ld = build_json_ld(data, lang)
    build_cmd = e(data["CODE_SNIPPETS"]["buildCmd"])

    return f"""<!DOCTYPE html>
<html lang="{lang}" data-theme="light" data-asset-base="{prefix}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="{CSP_POLICY}">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <title>{e(head_title)}</title>
  <meta name="description" content="{e(head_desc)}">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" content="#f8f4ec" id="meta-theme-color">

  <link rel="canonical" href="{page_url}">
  <link rel="alternate" hreflang="en" href="{BASE_URL}">
  <link rel="alternate" hreflang="ru" href="{RU_URL}">
  <link rel="alternate" hreflang="x-default" href="{BASE_URL}">
  <link rel="alternate" type="text/markdown" href="{md_url}">
  <link rel="describedby" type="text/plain" href="{BASE_URL}llms.txt">
{rel_me_tags}

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="NeoRetro for muOS">
  <meta property="og:locale" content="{og_locale}">
  <meta property="og:locale:alternate" content="{og_locale_alt}">
  <meta property="og:url" content="{page_url}">
  <meta property="og:title" content="{e(head_title)}">
  <meta property="og:description" content="{e(head_desc)}">
  <meta property="og:image" content="{og_img}">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1280">
  <meta property="og:image:height" content="640">
  <meta property="og:image:alt" content="{e(og_alt)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(head_title)}">
  <meta name="twitter:description" content="{e(head_desc)}">
  <meta name="twitter:image" content="{og_img}">
  <meta name="twitter:image:alt" content="{e(og_alt)}">

  <link rel="icon" href="{prefix}favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="48x48" href="{prefix}favicon-48x48.png">
  <link rel="icon" type="image/svg+xml" sizes="any" href="{prefix}favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="{prefix}apple-touch-icon.png">
  <link rel="manifest" href="{prefix}site.webmanifest">
  <link rel="preload" as="image" href="{prefix}assets/rg40xxh-chassis.webp" media="(min-width: 641px)" fetchpriority="high">

  <script type="application/ld+json">
{json_ld}
  </script>

  <script src="{prefix}theme-init.js"></script>
  <link rel="stylesheet" href="{prefix}styles.css">
</head>
<body>
  <a class="skip-link" href="#main-content">{e(a11y["skip"])}</a>

  <!-- 1. Top Ecosystem Strip -->
  <div class="ecosystem-strip">
    <div class="container ecosystem-inner">
      <div class="ecosystem-left">
        <span class="eco-kicker">{e(d["ecosystemStrip"]["label"])}</span>
        <a class="eco-link" href="{e(eco["observerUrl"])}" target="_blank" rel="noopener">
          <span>{e(d["ecosystemStrip"]["linkText"])}</span>
          <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true">
            <path d="M5 11L11 5M6 5h5v5"/>
          </svg>
        </a>
      </div>
      <div class="ecosystem-badges" role="group" aria-label="{e(a11y["projectMeta"])}">
        <span class="mono-pill">{e(d["ecosystemStrip"]["releaseBadge"])}</span>
        <span class="mono-pill">{e(d["ecosystemStrip"]["licenseBadge"])}</span>
        <span class="mono-pill pill-jade">{e(d["ecosystemStrip"]["resBadge"])}</span>
      </div>
    </div>
  </div>

  <!-- 2. Sticky Header -->
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="#top" aria-label="{e(a11y["home"])}">
        <span class="brand-mark" aria-hidden="true">
          <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
            <rect x="1" y="3" width="26" height="22" rx="3" fill="var(--hdr-bg)" stroke="var(--border)" stroke-width="2"/>
            <rect x="4" y="6" width="20" height="11" rx="1" fill="var(--panel)"/>
            <rect x="6" y="8" width="6" height="7" fill="var(--accent)"/>
            <rect x="14" y="10" width="8" height="2" fill="var(--accent-2)"/>
            <rect x="14" y="13" width="5" height="2" fill="var(--jade)"/>
            <rect x="5" y="19" width="5" height="3" fill="var(--hdr-ink)"/>
            <rect x="18" y="19" width="2" height="3" fill="var(--accent)"/>
            <rect x="21" y="19" width="2" height="3" fill="var(--gold)"/>
          </svg>
        </span>
        <span class="brand-name">NeoRetro</span>
      </a>

      <nav class="main-nav" aria-label="{e(a11y["primaryNav"])}">
        <a href="#live-demo">{e(d["nav"]["links"]["demo"])}</a>
        <a href="#explore-modes">{e(d["nav"]["links"]["explore"])}</a>
        <a href="#efficiency">{e(d["nav"]["links"]["efficiency"])}</a>
        <a href="#install">{e(d["nav"]["links"]["install"])}</a>
      </nav>

      <div class="header-controls">
        <nav class="segmented" aria-label="{e(a11y["language"])}">
          {lang_nav}
        </nav>

        <div class="segmented theme-switch" role="group" aria-label="{e(a11y["theme"])}">
          <button type="button" class="seg-btn" data-theme-btn="system" aria-pressed="true" title="{e(d['nav']['themeOptions']['system'])}">
            <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
              <rect x="2" y="3" width="12" height="8" rx="1"/>
              <path d="M5 13h6M8 11v2"/>
            </svg>
            <span class="seg-label">{e(d["nav"]["themeOptions"]["system"])}</span>
          </button>
          <button type="button" class="seg-btn" data-theme-btn="light" aria-pressed="false" title="{e(d['nav']['themeOptions']['light'])}">
            <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
              <circle cx="8" cy="8" r="3"/>
              <path d="M8 1.5v2M8 12.5v2M1.5 8h2M12.5 8h2M3.4 3.4l1.4 1.4M11.2 11.2l1.4 1.4M12.6 3.4l-1.4 1.4M4.8 11.2l-1.4 1.4"/>
            </svg>
            <span class="seg-label">{e(d["nav"]["themeOptions"]["light"])}</span>
          </button>
          <button type="button" class="seg-btn" data-theme-btn="dark" aria-pressed="false" title="{e(d['nav']['themeOptions']['dark'])}">
            <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
              <path d="M12.8 10.2A5.5 5.5 0 0 1 5.8 3.2a5.5 5.5 0 1 0 7 7Z"/>
            </svg>
            <span class="seg-label">{e(d["nav"]["themeOptions"]["dark"])}</span>
          </button>
        </div>

        <a class="btn btn-icon" href="{e(eco["repoUrl"])}" target="_blank" rel="noopener" aria-label="{e(a11y["github"])}">
          <svg class="icon-16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">
            <path d="M8 0.5a7.5 7.5 0 0 0-2.37 14.62c.38.07.52-.16.52-.36v-1.27c-2.1.46-2.54-1.01-2.54-1.01-.34-.87-.84-1.1-.84-1.1-.69-.47.05-.46.05-.46.76.05 1.16.78 1.16.78.68 1.16 1.78.83 2.21.63.07-.49.27-.83.49-1.02-1.68-.19-3.44-.84-3.44-3.73 0-.82.3-1.5.78-2.03-.08-.19-.34-.96.07-2 0 0 .64-.2 2.09.78a7.2 7.2 0 0 1 3.8 0c1.45-.98 2.09-.78 2.09-.78.41 1.04.15 1.81.07 2 .49.53.78 1.21.78 2.03 0 2.9-1.76 3.54-3.45 3.73.28.24.52.71.52 1.43v2.12c0 .2.14.44.52.36A7.5 7.5 0 0 0 8 0.5Z"/>
          </svg>
          <span class="gh-label">{e(d["nav"]["githubLabel"])}</span>
        </a>
      </div>
    </div>
  </header>

  <main id="main-content">
    <!-- 3. Compact Hero + Full-Width Interactive Handheld Showcase -->
    <section id="top" class="section hero-section">
      <div class="container">
        <div class="hero-header">
          <div class="hero-copy">
            <p class="kicker-pill">{e(d["hero"]["kicker"])}</p>
            <h1 class="hero-title">{e(d["hero"]["headline"])}</h1>
            <p class="hero-lead">{e(d["hero"]["subhead"])}</p>
          </div>

          <div class="hero-actions">
            <div class="cta-row">
              <a class="btn btn-primary" href="#install">{e(d["hero"]["ctaPrimary"])}</a>
              <a href="#efficiency" class="btn btn-secondary">{e(d["hero"]["ctaSecondary"])}</a>
              <a class="text-link" href="{e(eco["repoUrl"])}" target="_blank" rel="noopener">
                <span>{e(d["hero"]["ctaRepo"])}</span>
                <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true">
                  <path d="M5 11L11 5M6 5h5v5"/>
                </svg>
              </a>
            </div>

            <ul class="fact-chips" aria-label="{e(a11y["keySpecs"])}">
              <li class="fact-chip">{e(d["hero"]["facts"][0])}</li>
              <li class="fact-chip chip-jade">{e(d["hero"]["facts"][1])}</li>
              <li class="fact-chip">{e(d["hero"]["facts"][2])}</li>
            </ul>
          </div>
        </div>

        <!-- Full-Width Interactive Handheld Live Demo (+ Theater Fullscreen) -->
        <section id="live-demo" class="hw-card demo-card" aria-label="{e(a11y["demoSection"])}">
          <div class="hw-bar demo-hw-bar">
            <div class="hw-bar-left">
              <span class="hw-led led-jade" aria-hidden="true"></span>
              <span class="hw-bar-eyebrow">{e(d["demo"]["eyebrow"])}</span>
              <span class="hw-bar-tag demo-res-badge" id="demo-res-tag">640×480 • RG 40XX H</span>
            </div>

            <div class="demo-bar-tools">
              <div class="demo-bar-seg" role="group" aria-label="{e(a11y["displayMode"])}">
                <button type="button" class="demo-bar-btn" data-demo-view="chassis" aria-pressed="true">{e(d["demo"]["views"]["chassis"])}</button>
                <button type="button" class="demo-bar-btn" data-demo-view="screen" aria-pressed="false">{e(d["demo"]["views"]["screen"])}</button>
              </div>

              <div class="demo-bar-seg demo-bar-theme" role="group" aria-label="{e(a11y["previewTheme"])}">
                <button type="button" class="demo-bar-btn" data-theme-quick="light" aria-pressed="false">{e(d["nav"]["themeOptions"]["light"])}</button>
                <button type="button" class="demo-bar-btn" data-theme-quick="dark" aria-pressed="false">{e(d["nav"]["themeOptions"]["dark"])}</button>
              </div>

              <button type="button" class="demo-fs-btn" id="btn-demo-fullscreen" aria-pressed="false" title="{e(a11y["fullscreenTitle"])}">
                <svg class="icon-14 fs-icon-enter" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
                  <path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4"/>
                </svg>
                <svg class="icon-14 fs-icon-exit" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
                  <path d="M6 2v4H2M10 2v4h4M14 10h-4v4M2 10h4v4"/>
                </svg>
                <span id="demo-fs-label">{e(d["demo"]["fullscreenEnter"])}</span>
                <kbd class="demo-fs-kbd" id="demo-fs-kbd">F</kbd>
              </button>
            </div>
          </div>

          <div class="hw-body demo-hw-body">
            <div class="demo-toolbar">
              <div class="demo-tool-screens" role="group" aria-label="{e(a11y["screenView"])}">
                <button type="button" class="seg-btn" data-demo-screen="list" aria-pressed="true">{e(d["demo"]["screens"]["list"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="carousel" aria-pressed="false">{e(d["demo"]["screens"]["carousel"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="main" aria-pressed="false">{e(d["demo"]["screens"]["main"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="collection" aria-pressed="false">{e(d["demo"]["screens"]["collection"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="pickles" aria-pressed="false">{e(d["demo"]["screens"]["pickles"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="wizard" aria-pressed="false">{e(d["demo"]["screens"]["wizard"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="hud" aria-pressed="false">{e(d["demo"]["screens"]["hud"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="screensaver" aria-pressed="false">{e(d["demo"]["screens"]["screensaver"])}</button>
              </div>

              <div class="demo-tool-accents segmented" role="group" aria-label="{e(a11y["accentPalette"])}">
                <button type="button" class="seg-btn" data-demo-accent="primary" aria-pressed="true">
                  <span class="accent-swatch swatch-primary" aria-hidden="true"></span>
                  <span>{e(d["demo"]["accents"]["primary"])}</span>
                </button>
                <button type="button" class="seg-btn" data-demo-accent="cool" aria-pressed="false">
                  <span class="accent-swatch swatch-cool" aria-hidden="true"></span>
                  <span>{e(d["demo"]["accents"]["cool"])}</span>
                </button>
                <button type="button" class="seg-btn" data-demo-accent="warm" aria-pressed="false">
                  <span class="accent-swatch swatch-warm" aria-hidden="true"></span>
                  <span>{e(d["demo"]["accents"]["warm"])}</span>
                </button>
              </div>
            </div>

            <!-- Photorealistic Anbernic RG 40XX H Chassis + Screen-Only 4:3 Stage -->
            <div class="handheld-stage">
              <div class="handheld-wrap" id="handheld-wrap" data-view="auto">
                <div class="hh-top-controls" role="group" aria-label="{e(a11y["volumeRocker"])}">
                  <div class="hh-vol-rocker">
                    <button type="button" class="hh-vol-key" id="btn-vol-down" title="{e(a11y["volDown"])}">Vol−</button>
                    <button type="button" class="hh-vol-key" id="btn-vol-up" title="{e(a11y["volUp"])}">Vol+</button>
                  </div>
                </div>

                <div class="handheld-shell" id="handheld-shell" data-accent="primary" data-view="auto" tabindex="0">
                  <div class="hh-screen-frame">
                    <div class="hh-screen" id="hh-screen">
                      <img class="hh-real-shot" src="{prefix}assets/screens/light_list.webp" width="640" height="480" alt="{e(screen_fallback_alt)}" decoding="async">
                    </div>
                    <div class="hh-vol-overlay" id="hh-vol-overlay" aria-hidden="true"></div>
                    <div class="hh-toast" id="hh-toast" role="status" aria-live="polite"></div>
                  </div>

                  <img class="hh-chassis-img" src="{prefix}assets/rg40xxh-chassis.webp" width="1200" height="612" alt="{e(chassis_alt)}" fetchpriority="high" decoding="async">

                  <span class="hh-rgb-ring ring-left" aria-hidden="true"></span>
                  <span class="hh-rgb-ring ring-right" aria-hidden="true"></span>

                  <div class="hh-hit-layer">
                    <button type="button" class="hh-hit hit-dpad-u" id="btn-dpad-up" title="{e(a11y["dpadUp"])}" aria-label="{e(a11y["dpadUp"])}"></button>
                    <button type="button" class="hh-hit hit-dpad-d" id="btn-dpad-down" title="{e(a11y["dpadDown"])}" aria-label="{e(a11y["dpadDown"])}"></button>
                    <button type="button" class="hh-hit hit-dpad-l" id="btn-prev-console" title="{e(a11y["dpadLeft"])}" aria-label="{e(a11y["dpadLeft"])}"></button>
                    <button type="button" class="hh-hit hit-dpad-r" id="btn-next-console" title="{e(a11y["dpadRight"])}" aria-label="{e(a11y["dpadRight"])}"></button>

                    <button type="button" class="hh-hit hit-round hit-menu" id="btn-menu" title="{e(a11y["btnMenu"])}" aria-label="{e(a11y["btnMenu"])}"></button>

                    <button type="button" class="hh-hit hit-round hit-x" id="btn-x" title="{e(a11y["btnX"])}" aria-label="{e(a11y["btnX"])}"></button>
                    <button type="button" class="hh-hit hit-round hit-y" id="btn-y" title="{e(a11y["btnY"])}" aria-label="{e(a11y["btnY"])}"></button>
                    <button type="button" class="hh-hit hit-round hit-a" id="btn-a" title="{e(a11y["btnA"])}" aria-label="{e(a11y["btnA"])}"></button>
                    <button type="button" class="hh-hit hit-round hit-b" id="btn-b" title="{e(a11y["btnB"])}" aria-label="{e(a11y["btnB"])}"></button>

                    <button type="button" class="hh-hit hit-pill hit-se" id="btn-select" title="{e(a11y["btnSelect"])}" aria-label="{e(a11y["btnSelect"])}"></button>
                    <button type="button" class="hh-hit hit-pill hit-st" id="btn-start" title="{e(a11y["btnStart"])}" aria-label="{e(a11y["btnStart"])}"></button>
                  </div>
                </div>

                <div class="hh-pad-dock" id="hh-pad-dock" role="group" aria-label="{e(a11y["onScreenControls"])}">
                  <div class="pad-group pad-dpad">
                    <button type="button" class="pad-btn" data-pad-action="left" aria-label="{e(a11y["dpadLeft"])}">◀</button>
                    <button type="button" class="pad-btn" data-pad-action="up" aria-label="{e(a11y["dpadUp"])}">▲</button>
                    <button type="button" class="pad-btn" data-pad-action="down" aria-label="{e(a11y["dpadDown"])}">▼</button>
                    <button type="button" class="pad-btn" data-pad-action="right" aria-label="{e(a11y["dpadRight"])}">▶</button>
                  </div>
                  <div class="pad-group pad-sys">
                    <button type="button" class="pad-btn pad-pill" data-pad-action="m" title="{e(a11y["btnMenu"])}">M</button>
                    <button type="button" class="pad-btn pad-pill" data-pad-action="se" title="{e(a11y["btnSelect"])}">SE</button>
                    <button type="button" class="pad-btn pad-pill" data-pad-action="st" title="{e(a11y["btnStart"])}">ST</button>
                    <button type="button" class="pad-btn pad-pill" data-pad-action="vol-down" title="{e(a11y["volDown"])}">Vol−</button>
                    <button type="button" class="pad-btn pad-pill" data-pad-action="vol-up" title="{e(a11y["volUp"])}">Vol+</button>
                  </div>
                  <div class="pad-group pad-abxy">
                    <button type="button" class="pad-btn pad-round" data-pad-action="y" aria-label="{e(a11y["btnY"])}">Y</button>
                    <button type="button" class="pad-btn pad-round" data-pad-action="x" aria-label="{e(a11y["btnX"])}">X</button>
                    <button type="button" class="pad-btn pad-round" data-pad-action="b" aria-label="{e(a11y["btnB"])}">B</button>
                    <button type="button" class="pad-btn pad-round pad-primary" data-pad-action="a" aria-label="{e(a11y["btnA"])}">A</button>
                  </div>
                </div>
              </div>
            </div>

            <div class="hud-subbar" id="hud-subbar" hidden>
              <div class="segmented" role="group" aria-label="{e(a11y["hudIndicator"])}">
                <button type="button" class="seg-btn" data-hud-kind="volume" aria-pressed="true">{e(d["demo"]["hudKinds"]["volume"])}</button>
                <button type="button" class="seg-btn" data-hud-kind="bright" aria-pressed="false">{e(d["demo"]["hudKinds"]["bright"])}</button>
                <button type="button" class="seg-btn" data-hud-kind="battery" aria-pressed="false">{e(d["demo"]["hudKinds"]["battery"])}</button>
              </div>
              <span class="hud-step-readout" id="hud-step-readout">{e(d["demo"]["hudStepFmt"].replace("{step}", "6"))}</span>
            </div>

            <div class="demo-bar-actions">
              <span class="demo-readout" id="demo-readout">{e(initial_readout)}</span>
              <span class="caption-note muted" id="demo-hint">{e(d["demo"]["hint"])}</span>
            </div>
          </div>
        </section>
      </div>
    </section>

    <!-- 4. Explore View Modes Showcase (List / Hybrid / Full Carousel) -->
    <section id="explore-modes" class="section band-alt">
      <div class="container">
        <div class="section-head">
          <p class="eyebrow">{e(d["exploreModes"]["eyebrow"])}</p>
          <h2 class="section-title">{e(d["exploreModes"]["title"])}</h2>
          <p class="section-subhead">{e(d["exploreModes"]["subhead"])}</p>
        </div>

        <div class="stack-tabs" role="tablist" aria-label="{e(a11y["exploreModes"])}">
{explore_tabs_html}
        </div>

{explore_panels_html}
      </div>
    </section>

    <!-- 5. Motion & Video Loops -->
    <section id="efficiency" class="section">
      <div class="container efficiency-grid">
        <div class="efficiency-copy">
          <p class="eyebrow">{e(d["efficiency"]["eyebrow"])}</p>
          <h2 class="section-title">{e(d["efficiency"]["title"])}</h2>
          <p class="section-subhead">{e(d["efficiency"]["subhead"])}</p>

          <div class="accent-stack">
            <article class="accent-card accent-jade">
              <h3>{e(d["efficiency"]["points"][0]["title"])}</h3>
              <p>{e(d["efficiency"]["points"][0]["body"])}</p>
            </article>
            <article class="accent-card accent-gold">
              <h3>{e(d["efficiency"]["points"][1]["title"])}</h3>
              <p>{e(d["efficiency"]["points"][1]["body"])}</p>
            </article>
            <article class="accent-card accent-cobalt">
              <h3>{e(d["efficiency"]["points"][2]["title"])}</h3>
              <p>{e(d["efficiency"]["points"][2]["body"])}</p>
            </article>
          </div>
        </div>

        <div class="hw-card">
          <div class="hw-bar">
            <div class="hw-bar-left">
              <span class="hw-led led-jade" aria-hidden="true"></span>
              <span class="hw-bar-eyebrow">{e(d["efficiency"]["widgetEyebrow"])}</span>
            </div>
            <span class="hw-bar-tag">H700 • 640×480</span>
          </div>

          <div class="hw-body">
            <div class="bench-grid">
              <div class="bench-item">
                <span class="bench-label">{e(bench["launchLabel"])}</span>
                <span class="bench-val">{e(bench["launchVal"])}<span class="bench-delta">{e(bench["launchDelta"])}</span></span>
              </div>
              <div class="bench-item">
                <span class="bench-label">{e(bench["saverLabel"])}</span>
                <span class="bench-val">{e(bench["saverVal"])}<span class="bench-delta">{e(bench["saverDelta"])}</span></span>
              </div>
            </div>

            <div class="segmented seg-grid-3" role="group" aria-label="{e(a11y["videoShowcase"])}">
              <button type="button" class="seg-btn" data-video-clip="screensaver" aria-pressed="true">{e(d["efficiency"]["clips"]["screensaver"])}</button>
              <button type="button" class="seg-btn" data-video-clip="ambient" aria-pressed="false">{e(d["efficiency"]["clips"]["ambient"])}</button>
              <button type="button" class="seg-btn" data-video-clip="walkthrough" aria-pressed="false">{e(d["efficiency"]["clips"]["walkthrough"])}</button>
            </div>

            <div class="video-stage">
              <video id="showcase-video" width="640" height="480" controls muted loop playsinline preload="none" poster="{prefix}assets/screens/light_carousel.webp">
                <source id="showcase-video-src" src="{prefix}assets/video/screensaver_light.mp4" type="video/mp4">
              </video>
            </div>
            <div class="video-meta-row">
              <p class="caption-note muted" id="video-caption">{e(d["efficiency"]["clipCaptions"]["screensaver"])}</p>
              <a class="video-direct-link" href="{prefix}assets/video/rg40xxh_live_walkthrough.mp4">{e(walkthrough_link_text)}</a>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 6. 5 Native Resolutions -->
    <section id="resolutions" class="section band-alt">
      <div class="container">
        <div class="section-head">
          <p class="eyebrow">{e(d["resolutions"]["eyebrow"])}</p>
          <h2 class="section-title">{e(d["resolutions"]["title"])}</h2>
          <p class="section-subhead">{e(d["resolutions"]["subhead"])}</p>
        </div>

        <p class="table-scroll-hint">{e(d["resolutions"]["scrollHint"])}</p>

        <div class="table-frame" role="region" aria-label="{e(a11y["resTable"])}" tabindex="0">
          <table class="compare-table">
            <thead>
              <tr>
                <th scope="col">{e(d["resolutions"]["cols"]["res"])}</th>
                <th scope="col">{e(d["resolutions"]["cols"]["aspect"])}</th>
                <th scope="col">{e(d["resolutions"]["cols"]["devices"])}</th>
                <th scope="col">{e(d["resolutions"]["cols"]["geometry"])}</th>
              </tr>
            </thead>
            <tbody id="res-tbody">
{res_rows_html}
            </tbody>
          </table>
        </div>

        <figure class="hw-card multi-res-card">
          <div class="hw-bar">
            <div class="hw-bar-left">
              <span class="hw-led led-cobalt" aria-hidden="true"></span>
              <span class="hw-bar-eyebrow">{e(d["resolutions"]["galleryTitle"])}</span>
            </div>
            <span class="hw-bar-tag">640×480 → 1280×720</span>
          </div>
          <div class="hw-body">
            <button type="button" class="lightbox-trigger multi-res-trigger" id="multi-res-trigger" aria-label="{e(d['resolutions']['galleryTitle'])}">
              <img src="{prefix}assets/multi-res-gallery.webp" width="1400" height="420" alt="{e(multi_res_alt)}" loading="lazy" decoding="async">
              {zoom_badge_svg()}
            </button>
          </div>
        </figure>
      </div>
    </section>

    <!-- 7. Live Hardware Captures (Theme-Adaptive Grid) -->
    <section id="captures" class="section">
      <div class="container">
        <div class="section-head">
          <p class="eyebrow">{e(d["captures"]["eyebrow"])}</p>
          <h2 class="section-title">{e(d["captures"]["title"])}</h2>
          <p class="section-subhead">{e(d["captures"]["subhead"])}</p>
        </div>

        <div class="captures-grid" id="captures-grid">
{captures_html}
        </div>
      </div>
    </section>

    <!-- 8. Optional NeoRetro Companion Pack -->
    <section id="companion" class="section band-alt">
      <div class="container">
        <div class="section-head">
          <p class="eyebrow">{e(d["companion"]["eyebrow"])}</p>
          <h2 class="section-title">{e(d["companion"]["title"])}</h2>
          <p class="section-subhead">{e(d["companion"]["subhead"])}</p>
        </div>

        <div class="eng-grid" id="companion-grid">
{companion_html}
        </div>
      </div>
    </section>

    <!-- 9. Install Steps & FAQ -->
    <section id="install" class="section">
      <div class="container">
        <div class="hw-card muxzip-card">
          <div class="hw-bar">
            <div class="hw-bar-left">
              <span class="hw-led led-accent" aria-hidden="true"></span>
              <span class="hw-bar-eyebrow">{e(a11y["installBar"])}</span>
            </div>
            <span class="hw-bar-tag">{e(a11y["installTag"])}</span>
          </div>
          <div class="hw-body muxzip-layout">
            <div class="muxzip-steps-col">
              <h2 class="widget-title">{e(d["install"]["title"])}</h2>
              <p class="widget-subhead">{e(d["install"]["subhead"])}</p>

              <ol class="step-list" id="install-steps">
{install_steps_html}
              </ol>
            </div>

            <div class="muxzip-cmd-col">
              <div class="subpanel dl-box">
                <span class="mono-pill pill-jade">{e(d["ecosystemStrip"]["releaseBadge"])}</span>
                <h3 class="card-title">{e(d["install"]["dlTitle"])}</h3>
                <ul class="bullet-list dl-list">
                  <li><a href="{e(eco["darkUrl"])}">NeoRetro-Dark.muxthm</a> <span class="muted">{e(d["install"]["dlDarkNote"])}</span></li>
                  <li><a href="{e(eco["lightUrl"])}">NeoRetro-Light.muxthm</a> <span class="muted">{e(d["install"]["dlLightNote"])}</span></li>
                  <li><a href="{e(eco["companionSupernovaUrl"])}">NeoRetro-Companion-Supernova.muxzip</a> <span class="muted">{e(d["install"]["dlCompSupernovaNote"])}</span></li>
                  <li><a href="{e(eco["companionUrl"])}">NeoRetro-Companion.muxzip</a> <span class="muted">{e(d["install"]["dlCompNote"])}</span></li>
                </ul>
                <a class="btn btn-primary btn-sm" href="{e(eco["releaseUrl"])}" target="_blank" rel="noopener">{e(d["install"]["dlCta"])}</a>
              </div>

              <div class="security-callout">
                <svg class="icon-16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
                  <path d="M8 1.5l5.5 2.5v4c0 3.2-2.2 5.6-5.5 6.5C4.7 13.6 2.5 11.2 2.5 8V4L8 1.5z"/>
                </svg>
                <p>{e(d["install"]["safetyNote"])}</p>
              </div>
            </div>
          </div>
        </div>

        <div class="terminal-card build-source-card">
          <div class="terminal-header">
            <span class="terminal-title">{e(d["hero"]["buildLabel"])}</span>
            <button type="button" class="btn-copy" data-copy-key="buildCmd">
              <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
                <rect x="5" y="5" width="9" height="9" rx="1"/>
                <path d="M3 11H2V2h9v1"/>
              </svg>
              <span class="copy-label">{e(d["hero"]["copyButton"])}</span>
            </button>
          </div>
          <pre class="terminal-code" tabindex="0"><code id="code-buildCmd">{build_cmd}</code></pre>
          <p class="terminal-note">{e(d["hero"]["buildNote"])}</p>
        </div>

        <div class="faq-section-wrap">
          <h2 class="section-title faq-heading">{e(d["faq"]["title"])}</h2>
          <div class="faq-list" id="faq-list">
{faq_html}
          </div>
        </div>
      </div>
    </section>
  </main>

  <!-- 10. Ecosystem Footer (Cross-linked to muos-observer) -->
  <footer class="site-footer band-alt">
    <div class="container">
      <div class="hw-card companion-card">
        <div class="hw-body companion-inner">
          <div class="companion-copy">
            <span class="mono-pill pill-cobalt">{e(d["footer"]["ecosystemCard"]["kicker"])}</span>
            <h2 class="companion-title">{e(d["footer"]["ecosystemCard"]["title"])}</h2>
            <p class="companion-body">{e(d["footer"]["ecosystemCard"]["body"])}</p>
          </div>
          <div class="companion-cta">
            <a class="btn btn-primary" href="{e(eco["observerUrl"])}" target="_blank" rel="noopener">
              <span>{e(d["footer"]["ecosystemCard"]["cta"])}</span>
              <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true">
                <path d="M5 11L11 5M6 5h5v5"/>
              </svg>
            </a>
          </div>
        </div>
      </div>

      <div class="footer-grid">
        <div class="footer-about">
          <h2 class="footer-brand">{e(d["footer"]["repoTitle"])}</h2>
          <p class="footer-desc">{e(d["footer"]["repoBody"])}</p>
        </div>

        <nav class="footer-links" aria-label="{e(a11y["docLinks"])}">
          <a href="{e(eco["repoUrl"])}" target="_blank" rel="noopener">{e(d["footer"]["links"]["github"])}</a>
          <a href="{e(eco["releaseUrl"])}" target="_blank" rel="noopener">{e(d["footer"]["links"]["release"])}</a>
          <a href="{e(eco["docsReadmeUrl"])}" target="_blank" rel="noopener">{e(d["footer"]["links"]["readme"])}</a>
          <a href="{e(eco["docsChangelogUrl"])}" target="_blank" rel="noopener">{e(d["footer"]["links"]["changelog"])}</a>
          <a href="{e(eco["docsContribUrl"])}" target="_blank" rel="noopener">{e(d["footer"]["links"]["contributing"])}</a>
          <a href="{e(eco["licenseUrl"])}" target="_blank" rel="noopener">{e(d["footer"]["links"]["license"])}</a>
        </nav>
      </div>

      <div class="footer-bottom">
        <p>{e(d["footer"]["bottomNote"])}</p>
      </div>
    </div>
  </footer>

  <!-- Fullscreen Image Lightbox -->
  <div class="lightbox-backdrop" id="img-lightbox" role="dialog" aria-modal="true" aria-labelledby="lightbox-title" hidden>
    <div class="hw-card lightbox-dialog">
      <div class="hw-bar lightbox-bar">
        <div class="hw-bar-left">
          <span class="hw-led led-cobalt" aria-hidden="true"></span>
          <span class="hw-bar-eyebrow" id="lightbox-title">{e(a11y["lightboxPreview"])}</span>
          <span class="hw-bar-tag" id="lightbox-counter"></span>
        </div>
        <button type="button" class="demo-fs-btn lightbox-close" id="lightbox-close" aria-label="{e(d['lightbox']['close'])}">
          <span>{e(d["lightbox"]["close"])}</span>
          <kbd class="demo-fs-kbd">Esc</kbd>
        </button>
      </div>
      <div class="lightbox-stage">
        <button type="button" class="lightbox-nav lightbox-prev" id="lightbox-prev" aria-label="{e(a11y["prevImage"])}">◀</button>
        <div class="lightbox-img-slot" id="lightbox-img-slot"></div>
        <button type="button" class="lightbox-nav lightbox-next" id="lightbox-next" aria-label="{e(a11y["nextImage"])}">▶</button>
      </div>
      <div class="lightbox-footer">
        <p class="lightbox-caption" id="lightbox-caption"></p>
      </div>
    </div>
  </div>

  <script src="{prefix}app.js" defer></script>
</body>
</html>
"""


def build_404_html(data: dict) -> str:
    eco = data["ECOSYSTEM_LINKS"]
    ver = data["RELEASE"]["tag"]
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta http-equiv="Content-Security-Policy" content="{CSP_POLICY}">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <meta name="robots" content="noindex, follow">
  <title>404 | NeoRetro for muOS</title>
  <meta name="description" content="Page not found. Return to the NeoRetro for muOS landing page in English or Russian.">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" content="#f8f4ec" id="meta-theme-color">
  <link rel="icon" href="/muos-neoretro/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/svg+xml" sizes="any" href="/muos-neoretro/favicon.svg">
  <script src="/muos-neoretro/theme-init.js"></script>
  <link rel="stylesheet" href="/muos-neoretro/styles.css">
</head>
<body>
  <main id="main-content" class="section">
    <div class="container">
      <div class="hw-card">
        <div class="hw-bar">
          <div class="hw-bar-left">
            <span class="hw-led led-accent" aria-hidden="true"></span>
            <span class="hw-bar-eyebrow">404 • NeoRetro for muOS</span>
          </div>
          <span class="hw-bar-tag">{e(ver)}</span>
        </div>
        <div class="hw-body">
          <h1 class="section-title">Page not found / Страница не найдена</h1>
          <p class="section-subhead">This path does not exist on the NeoRetro for muOS site. Open the English or Russian landing page, or browse releases on GitHub.</p>
          <div class="cta-row not-found-actions">
            <a class="btn btn-primary" href="/muos-neoretro/">English landing</a>
            <a class="btn btn-secondary" href="/muos-neoretro/ru/" hreflang="ru" lang="ru">Русская версия</a>
            <a class="text-link" href="{e(eco["repoUrl"])}" target="_blank" rel="noopener">GitHub repository</a>
          </div>
        </div>
      </div>
    </div>
  </main>
</body>
</html>
"""


def build_sitemap(data: dict) -> str:
    release_date = data["RELEASE"]["date"]
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url>
    <loc>{BASE_URL}</loc>
    <lastmod>{release_date}</lastmod>
    <xhtml:link rel="alternate" hreflang="en" href="{BASE_URL}" />
    <xhtml:link rel="alternate" hreflang="ru" href="{RU_URL}" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE_URL}" />
  </url>
  <url>
    <loc>{RU_URL}</loc>
    <lastmod>{release_date}</lastmod>
    <xhtml:link rel="alternate" hreflang="en" href="{BASE_URL}" />
    <xhtml:link rel="alternate" hreflang="ru" href="{RU_URL}" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE_URL}" />
  </url>
</urlset>
"""


def build_llms_txt(data: dict) -> str:
    eco = data["ECOSYSTEM_LINKS"]
    rel = data["RELEASE"]
    ver = rel["tag"]
    release_date = rel["date"]
    return f"""# NeoRetro for muOS

> NeoRetro is a Dark and Light theme pair for muOS 2601, 2606, and 2612 Supernova. Standalone themes ship 119 folder aliases covering all 82 platforms (v1.4.0: 19; next release: 82), 1,094 icons, opaque HUDs, and no scripts. Optional no-SSH Companion adds long folder matching, 32 boards, carousel layouts, and RetroArch sync.

Canonical facts source: Alexander Goncharov (`websanya`). Current release: `{ver}` (`{release_date}`).

### Architecture & verified facts
- Target firmware: muOS 2601.0 Jacaranda, 2606.0 Andromeda, and 2612 Supernova (`BAR_WIDTH`/`BAR_HEIGHT`, Pickles theming, native `<W>x<H>/overlay/` HUDs)
- Standalone themes: standard muOS theme assets, 1,094 custom monochrome menu glyphs, and `rgb/` (`rgbconf.sh`) stick LED configs only; zero background scripts inside `.muxthm`
- Visual system: Dark (`#141122` plum, Rose / Cyan / Amber) and Light (`#F4EDE0` paper, Terracotta / Jade / Cobalt) with IBM Plex Sans and JetBrains Mono (SIL OFL 1.1)
- In-game overlays: opaque (`alpha = 255`) `0..9` PNG HUDs for brightness and battery over Pickles and RetroArch; 2612 Supernova no longer uses the theme's in-game volume PNG overlays, while 2601.0 Jacaranda and 2606.0 Andromeda still show them
- Explore layouts: standalone `.muxthm` opens Content Explorer in classic dual-column List view (`scheme/muxplore.ini`) with 119 short ROM folder aliases covering all 82 official muOS platforms across all 5 resolutions (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82 platforms); `default.png` is omitted so user `.jpg` cards for other folders stay visible, while built-in aliases take priority over `MUOS/info/catalogue/Folder/box/` on standalone installs until Companion backs them up and retires them or `<theme>/catalogue/Folder/box/` is deleted; optional Companion (`1. NeoRetro - Setup & Menu`) matches arbitrary and long folder names via `core.cfg`, adds a generic fallback card, and switches between List, Hybrid (3-slot horizontal console carousel on root + fast game lists inside folders via tracked `.nogrid`), and Full Carousel
- Companion archives: `NeoRetro-Companion-Supernova.muxzip` for 2612 Supernova via `hook/startup/` and `NeoRetro-Companion.muxzip` for 2601.0 Jacaranda and 2606.0 Andromeda via `init/`; each ships 3 ordered Task Toolkit scripts covering 12 handheld models, all 82 official muOS platforms (100% of `folder.json`), safe right pane v3 cover geometry (`boxart = 0`, `boxartalign = 8`, `boxartscale = 47`, `boxartpadding = 12`) with lossless cropping of legacy 640x480 cards that carry the cover in the right half inside `box/` and `box_*` dirs, 0% idle `inotify` collection collages, opt-in RetroArch theme sync (`Ozone`, `XMB`, `RGUI`, keeping active `menu_driver` and core overrides intact), Day/Night switching (yielding to RGB Suite in External mode), automatic EN/RU UI detection, and `Uninstall & Restore` rollback of atomic backups and all 33 managed RetroArch keys, where folder cards you replaced stay on the SD card, the previous original stays in the backup folder, and older untracked folder cards may remain
- Video loops: native-resolution MPEG-4 main-menu background (6s, 10 fps, ~49 KB at `640x480`, with static PNG fallback) and 21s 7-console screensaver (12 fps, 4x4 Bayer dithering); all other screens stay static
- Localization: Weblate-friendly Main Menu banner leaving live `CURRENT_ITEM_LABEL` text unbaked
- Supernova board support: 32 recognized Supernova board IDs with 12 dedicated device renders, shared-shell renders for Brick Pro, Smart Pro S, RG35XX 2024 and OG, and a NeoRetro emblem fallback for boards without a dedicated or shared-shell render
- Icon sizing: `[glyph] GRID = -1` lets muOS draw the 1,094 custom monochrome glyphs at native size in every layout
- Theme Lab: boot, reboot, and shutdown palette JSONs ship with the themes for splash screens
- License: MIT (source code); dual MIT / GPL-3.0 (`.muxthm` packages for `MustardOS/theme` compatibility)

### Supported native resolutions & devices
- `640x480` (`4:3`): Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX, RG ARC-D, RG300X, MagicX Zero 28, XU Mini M, BatleXP G350, GKD Pixel 2, GKD Bubble, GCS H36S
- `720x480` (`3:2`): Anbernic RG34XX, RG34XX SP, RG SP
- `720x720` (`1:1`): Anbernic RG CubeXX, Powkiddy RGB30
- `1024x768` (`4:3` HiDPI): TrimUI Brick, Brick Pro, Powkiddy RGB20 Pro
- `1280x720` (`16:9`): TrimUI Smart Pro, Smart Pro S & Mini-HDMI TV output
- Off-native screens such as V10 (480x320) and RG Vita Pro (1920x1080) fall back to 640x480 theme assets
- Hardware verification boundary: tested live on an Anbernic RG 40XX H (`640x480`); the other 4 resolution layouts were checked on-device via muOS FAQ #48 layout switching

### Compatibility boundaries
- Targets only muOS 2601.0 Jacaranda, 2606.0 Andromeda, and 2612 Supernova (not GarlicOS, OnionOS, Knulli, or older muOS releases)
- Cite as: `NeoRetro for muOS ({ver}) by Alexander Goncharov (websanya)` linking `{BASE_URL}` and `{eco["repoUrl"]}`

### Quick install
- Check the firmware under `Information -> System Details` and download `NeoRetro-Dark.muxthm` or `NeoRetro-Light.muxthm` from GitHub Releases, since the `Theme Download` catalog can lag behind. For the optional Companion, also download `NeoRetro-Companion-Supernova.muxzip` (2612) or `NeoRetro-Companion.muxzip` (2601 and 2606 only).
- Copy the unopened archives straight into `SD1/ARCHIVE/` or `SD2/ARCHIVE/` with no nested folders; when upgrading to 2612 with Companion, point `Configuration -> Storage -> User Hook Scripts` at the card that still holds your old `MUOS/init/` folder.
- In `Applications -> Archive Manager` press A on each archive, wait for `Extraction complete`, press B, then pick NeoRetro in `Theme Picker` (on 2612: `Configuration -> Customisation`, press Left/Right to `Theme -> Theme Picker`).
- Optional: run `Applications -> Task Toolkit -> NeoRetro Tasks -> 1. NeoRetro - Setup & Menu` and pick `As in Screenshots (Recommended)`, `Gentle (No Global Settings)`, or `Customize…`; run `3. NeoRetro - Uninstall & Restore` before removing NeoRetro.

## Pages & documentation
- [NeoRetro for muOS Landing (EN)]({BASE_URL}): Interactive handheld preview, screenshots, and 4-step install guide
- [NeoRetro for muOS Markdown Mirror (EN)]({BASE_URL}index.md): Plain Markdown mirror of the English landing page
- [NeoRetro for muOS Landing (RU)]({RU_URL}): Russian landing page with interactive preview and install guide
- [NeoRetro for muOS Markdown Mirror (RU)]({RU_URL}index.md): Plain Markdown mirror of the Russian landing page
- [GitHub Repository]({eco["repoUrl"]}): Source code, theme builder, Companion scripts, and unit tests
- [Release {ver}]({eco["releaseUrl"]}): Prebuilt `.muxthm` theme packages and optional `NeoRetro-Companion-Supernova.muxzip` and `NeoRetro-Companion.muxzip`
- [Documentation (EN)]({eco["docsReadmeUrl"]}): Full English README and Companion reference
- [Documentation (RU)]({data["LOCALIZED_DOC_LINKS"]["ru"]["docsReadmeUrl"]}): Full Russian README and Companion reference
- [Changelog]({eco["docsChangelogUrl"]}): Release history and upgrade notes

## Related projects & author
- [muos-observer]({OBSERVER_URL}): Self-hosted playtime tracker, Battery Lab sleep drain monitor, Home Assistant MQTT, and Gaming Wrapped with NeoRetro palettes
- [muos-observer llms.txt]({OBSERVER_URL}llms.txt): Machine-readable reference for muos-observer
- [websanya Open Source Hub]({HUB_URL}llms.txt): Index of open-source projects by Alexander Goncharov
- [Alexander Goncharov (websanya)](https://websanya.ru/llms.txt): Author profile and canonical identity reference
"""


def build_markdown_mirror(data: dict, lang: str) -> str:
    d = data["I18N"][lang]
    eco = {**data["ECOSYSTEM_LINKS"], **data["LOCALIZED_DOC_LINKS"][lang]}
    is_ru = lang == "ru"
    page_url = RU_URL if is_ru else BASE_URL
    ver = data["RELEASE"]["tag"]

    canonical_lbl = "Каноническая страница" if is_ru else "Canonical page"
    release_lbl = f"Релиз `{ver}`" if is_ru else f"Release `{ver}`"
    author_lbl = "Автор" if is_ru else "Author"
    author_name = "Александр Гончаров" if is_ru else "Alexander Goncharov"

    mirror_lbl = "Markdown-версия (EN): " + BASE_URL + "index.md" if is_ru else "Markdown mirror (RU): " + RU_URL + "index.md"
    lines = [
        f"# {plain_md(d['hero']['headline'])}",
        "",
        f"> {plain_md(d['hero']['subhead'])}",
        "",
        f"- {canonical_lbl}: {page_url}",
        f"- GitHub: {eco['repoUrl']}",
        f"- {release_lbl}: {eco['releaseUrl']} ({data['RELEASE']['date']})",
        f"- {mirror_lbl}",
        f"- `llms.txt`: {BASE_URL}llms.txt",
        "",
        f"## {plain_md(d['install']['title'])}",
        "",
        plain_md(d["install"]["subhead"]),
        "",
    ]
    for s in d["install"]["steps"]:
        lines.append(f"{int(s['num'])}. {plain_md(s['title'])}. {plain_md(s['body'])}")
    lines.extend([
        "",
        plain_md(d["install"]["safetyNote"]),
        "",
        f"- `NeoRetro-Dark.muxthm`: {eco['darkUrl']}",
        f"- `NeoRetro-Light.muxthm`: {eco['lightUrl']}",
        f"- `NeoRetro-Companion-Supernova.muxzip`: {eco['companionSupernovaUrl']}",
        f"- `NeoRetro-Companion.muxzip`: {eco['companionUrl']}",
        "",
        f"## {plain_md(d['exploreModes']['title'])}",
        "",
        plain_md(d["exploreModes"]["subhead"]),
        "",
    ])
    for tab_key in ("list", "hybrid", "carousel"):
        p = d["exploreModes"]["panels"][tab_key]
        lines.append(f"### {plain_md(p['title'])} (`{plain_md(p['tag'])}`)")
        lines.append(plain_md(p["summary"]))
        for b in p["bullets"]:
            lines.append(f"- {plain_md(b)}")
        lines.append("")

    lines.extend([
        f"## {plain_md(d['efficiency']['title'])}",
        "",
        plain_md(d["efficiency"]["subhead"]),
        "",
    ])
    for pt in d["efficiency"]["points"]:
        lines.append(f"### {plain_md(pt['title'])}")
        lines.append(plain_md(pt["body"]))
        lines.append("")

    lines.extend([
        f"## {plain_md(d['resolutions']['title'])}",
        "",
        f"| {plain_md(d['resolutions']['cols']['res'])} | {plain_md(d['resolutions']['cols']['aspect'])} | {plain_md(d['resolutions']['cols']['devices'])} | {plain_md(d['resolutions']['cols']['geometry'])} |",
        "|---|---|---|---|",
    ])
    for r in d["resolutions"]["rows"]:
        lines.append(f"| {plain_md(r[0])} | {plain_md(r[1])} | {plain_md(r[2])} | {plain_md(r[3])} |")
    lines.append("")

    lines.extend([
        f"## {plain_md(d['companion']['title'])}",
        "",
        plain_md(d["companion"]["subhead"]),
        "",
    ])
    for c in d["companion"]["cards"]:
        lines.append(f"### {plain_md(c['title'])} ({plain_md(c['tag'])})")
        lines.append(plain_md(c["body"]))
        lines.append("")

    lines.extend([
        f"## {plain_md(d['faq']['title'])}",
        "",
    ])
    for it in d["faq"]["items"]:
        lines.append(f"### {plain_md(it['q'])}")
        lines.append(plain_md(it["a"]))
        lines.append("")

    lines.extend([
        f"## {plain_md(d['footer']['ecosystemCard']['title'])}",
        "",
        plain_md(d["footer"]["ecosystemCard"]["body"]),
        f"- {eco['observerUrl']}",
        f"- {author_lbl}: {author_name} (`websanya`), https://websanya.ru/",
        "",
    ])
    return "\n".join(lines)


def check_release(release: dict, changelog: str) -> list[str]:
    """The download page tracks the first stable release, even during RC builds."""
    for heading in re.findall(r"^## (.+)$", changelog, re.M):
        if heading.strip().lower() == "[unreleased]":
            continue
        entry = re.fullmatch(r"\[(\d+\.\d+\.\d+)(-[\w.-]+)?\] - (\d{4}-\d{2}-\d{2})", heading.strip())
        if not entry:
            return [f"Invalid CHANGELOG.md release heading: {heading}"]
        version, prerelease, date = entry.groups()
        if prerelease:
            continue
        errors = []
        if release["version"] != version:
            errors.append(f"RELEASE.version ({release['version']}) != latest stable version ({version})")
        if release["date"] != date:
            errors.append(f"RELEASE.date ({release['date']}) != latest stable date ({date})")
        return errors
    return ["CHANGELOG.md is missing a dated stable release"]


def assert_site_hygiene(data: dict, outputs: dict[Path, str]) -> list[str]:
    errors = check_release(data["RELEASE"], CHANGELOG_MD.read_text(encoding="utf-8"))

    # 2. Head metadata lengths and clean ASCII spaces in <head>
    for lang, rel_path in (("en", SITE_DIR / "index.html"), ("ru", SITE_DIR / "ru" / "index.html")):
        d = data["I18N"][lang]
        title = plain_md(d["meta"]["title"])
        desc = plain_md(d["meta"]["description"])
        if not (40 <= len(title) <= 65):
            errors.append(f"{lang} meta.title length {len(title)} out of range 40..65: {title!r}")
        if not (110 <= len(desc) <= 165):
            errors.append(f"{lang} meta.description length {len(desc)} out of range 110..165: {desc!r}")
        html_doc = outputs[rel_path]
        head_part = html_doc.split("</head>", 1)[0]
        if "\u00a0" in head_part or "\u202f" in head_part:
            errors.append(f"{rel_path.relative_to(REPO_ROOT)} <head> contains NBSP/NNBSP")

    # 3. Typography hygiene across generated Markdown & llms.txt
    for path in (SITE_DIR / "index.md", SITE_DIR / "ru" / "index.md", SITE_DIR / "llms.txt"):
        txt = outputs[path]
        prose = re.sub(r"`[^`]*`", "", txt)
        if re.search(r"[ёЁ]", prose):
            errors.append(f"{path.relative_to(REPO_ROOT)} contains forbidden Cyrillic 'ё/Ё'")
        if "\u2014" in prose:
            errors.append(f"{path.relative_to(REPO_ROOT)} contains forbidden em-dash '—'")
        if "\u202f" in txt:
            errors.append(f"{path.relative_to(REPO_ROOT)} contains forbidden NNBSP U+202F")
        if "--" in prose and not re.fullmatch(r"[\|\-\s]+", ""):
            for ln_no, line in enumerate(prose.splitlines(), 1):
                if re.fullmatch(r"\s*\|[-|\s]+\|\s*", line):
                    continue
                if "--" in line:
                    errors.append(f"{path.relative_to(REPO_ROOT)}:{ln_no} contains '--' in prose")

    # 4. llms.txt blockquote word count (45..55 words) and link structure after ##
    llms = outputs[SITE_DIR / "llms.txt"]
    bq_match = re.search(r"^>\s+(.+)$", llms, re.M)
    if not bq_match:
        errors.append("llms.txt missing summary blockquote")
    else:
        bq_words = len(bq_match.group(1).split())
        if not (45 <= bq_words <= 55):
            errors.append(f"llms.txt blockquote has {bq_words} words (expected 45..55)")
    in_h2 = False
    for ln_no, line in enumerate(llms.splitlines(), 1):
        if line.startswith("## "):
            in_h2 = True
            continue
        if line.startswith("### "):
            in_h2 = False
            continue
        if in_h2 and line.startswith("- "):
            links = re.findall(r"\[[^\]]+\]\([^)]+\)", line)
            if len(links) != 1:
                errors.append(f"llms.txt:{ln_no} bullet under ## must have exactly 1 link (found {len(links)})")

    # 5. Asset existence & OG image size check (<= 500 KB)
    for html_path in (SITE_DIR / "index.html", SITE_DIR / "ru" / "index.html", SITE_DIR / "404.html"):
        doc = outputs[html_path]
        for attr_val in re.findall(r'(?:src|href|poster)="([^"]+)"', doc):
            if attr_val.startswith(("http://", "https://", "#", "mailto:", "data:")):
                continue
            clean = attr_val.split("?", 1)[0].split("#", 1)[0]
            if clean in ("", "./", "../", "ru/"):
                continue
            if clean.startswith("/muos-neoretro/"):
                target = SITE_DIR / clean[len("/muos-neoretro/") :]
            else:
                target = (html_path.parent / clean).resolve()
            if not target.exists():
                errors.append(f"{html_path.relative_to(REPO_ROOT)} references missing asset: {attr_val}")

    for og_name in ("og-image.png", "og-image-ru.png"):
        og_file = SITE_DIR / og_name
        if not og_file.is_file():
            errors.append(f"Missing OG image: site/{og_name}")
        elif og_file.stat().st_size > 500_000:
            errors.append(f"OG image site/{og_name} exceeds 500 KB ({og_file.stat().st_size} B)")

    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="Exit non-zero if generated files differ from disk or fail hygiene")
    args = ap.parse_args()

    data = extract_site_data()
    outputs = {
        SITE_DIR / "index.html": build_html(data, "en"),
        SITE_DIR / "ru" / "index.html": build_html(data, "ru"),
        SITE_DIR / "404.html": build_404_html(data),
        SITE_DIR / "sitemap.xml": build_sitemap(data),
        SITE_DIR / "llms.txt": build_llms_txt(data),
        SITE_DIR / "index.md": build_markdown_mirror(data, "en"),
        SITE_DIR / "ru" / "index.md": build_markdown_mirror(data, "ru"),
    }

    hygiene_errors = assert_site_hygiene(data, outputs)
    if hygiene_errors:
        print("ERROR: Site hygiene checks failed:", file=sys.stderr)
        for err in hygiene_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    stale = []
    for path, content in outputs.items():
        if args.check:
            existing = path.read_text(encoding="utf-8") if path.is_file() else None
            if existing != content:
                stale.append(path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            print(f"Wrote {path.relative_to(REPO_ROOT)} ({len(content.encode('utf-8'))} B)")

    if args.check:
        if stale:
            print("ERROR: Generated site files are out of date. Run `python3 tools/build-site.py`:", file=sys.stderr)
            for p in stale:
                print(f"  - {p.relative_to(REPO_ROOT)}", file=sys.stderr)
            return 1
        print("OK: All generated site files match site/app.js and pass hygiene checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
