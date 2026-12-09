#!/usr/bin/env python3
"""Generate pre-rendered static EN/RU HTML, JSON-LD @graph, sitemap.xml, llms.txt, and Markdown mirrors
for the NeoRetro for muOS landing page from the single source of truth in site/app.js.

Usage:
  python3 tools/build-site.py          # write generated static files into site/
  python3 tools/build-site.py --check  # verify site/ matches generated output (for CI)
"""
from __future__ import annotations

import argparse
import html
import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = REPO_ROOT / "site"
APP_JS = SITE_DIR / "app.js"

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
RELEASE_DATE = "2026-12-09"
PUBLISHED_DATE = "2026-12-04"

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
        + "\nprocess.stdout.write(JSON.stringify({ECOSYSTEM_LINKS, LOCALIZED_DOC_LINKS, CODE_SNIPPETS, I18N}));\n"
    )
    raw = subprocess.check_output(["node", "-e", node_script], text=True)
    return json.loads(raw)


def e(val: str) -> str:
    return html.escape(str(val), quote=True)


def plain_md(val: str) -> str:
    """Convert NBSP to regular ASCII space for clean Markdown/JSON-LD text."""
    return str(val).replace("\u00a0", " ").replace("\u202f", " ")


def build_json_ld(data: dict, lang: str) -> str:
    d = data["I18N"][lang]
    eco = data["ECOSYSTEM_LINKS"]
    version = d["ecosystemStrip"]["releaseBadge"].lstrip("v")
    is_ru = lang == "ru"
    page_url = RU_URL if is_ru else BASE_URL
    og_img = f"{BASE_URL}og-image-ru.png" if is_ru else f"{BASE_URL}og-image.png"
    readme_url = (
        "https://github.com/websanya/muos-neoretro/blob/main/README.ru.md"
        if is_ru
        else "https://github.com/websanya/muos-neoretro/blob/main/README.md"
    )
    obs_link = OBSERVER_RU_URL if is_ru else OBSERVER_URL

    if is_ru:
        sw_desc = (
            "Темная и светлая темы (.muxthm) для muOS (MustardOS) 2606.0 Andromeda+ "
            "с отдельной версткой под 5 родных разрешений (640x480, 720x480, 720x720, 1024x768, 1280x720), "
            "горизонтальной каруселью Explore на 3 карточки, непрозрачными оверлеями поверх Pickles и RetroArch "
            "и дополнительным пакетом Companion без SSH."
        )
        sw_features = [
            "Отдельная верстка под 5 родных разрешений muOS: 640x480, 720x480, 720x720, 1024x768, 1280x720",
            "Темная и светлая темы, 6 акцентов с синхронными конфигами RGB-подсветки стиков rgbconf.sh",
            "Непрозрачные HUD-оверлеи 0..9 (alpha=255) для громкости, яркости и батареи поверх Pickles и RetroArch",
            "Три режима Explore: классический список, гибрид (карусель консолей + списки игр) и полная карусель",
            "Видеоциклы MPEG-4 ASP в родном разрешении со снижением нагрузки video_decode на H700 на 85% (33.8% -> 5.0%)",
        ]
        comp_desc = (
            "Дополнительный пакет NeoRetro-Companion.muxzip для Task Toolkit без SSH: "
            "графика под 12 моделей консолей, 33 карточки систем через core.cfg, служба коллажей на inotify, "
            "переключатель режимов Explore, синхронизация тем RetroArch (Ozone, XMB, RGUI), "
            "расписание День/Ночь и полный откат Uninstall & Restore."
        )
        v1_name = "NeoRetro: 21-секундная заставка на 7 консолей"
        v1_desc = plain_md(d["efficiency"]["clipCaptions"]["screensaver"])
        v2_name = "NeoRetro: 60-секундная запись вживую на Anbernic RG 40XX H"
        v2_desc = plain_md(d["efficiency"]["clipCaptions"]["walkthrough"])
        sw_req = "muOS 2606.0 Andromeda или новее на консолях 640x480, 720x480, 720x720, 1024x768 или 1280x720"
    else:
        sw_desc = (
            "Dark and Light .muxthm theme pair for muOS (MustardOS) 2606.0 Andromeda+ "
            "with native layouts for 640x480, 720x480, 720x720, 1024x768, and 1280x720 handhelds, "
            "a 3-slot horizontal Explore carousel, opaque Pickles and RetroArch HUD overlays, "
            "and an optional no-SSH Python/POSIX Companion pack."
        )
        sw_features = [
            "Dedicated layouts for 5 native muOS resolutions: 640x480, 720x480, 720x720, 1024x768, 1280x720",
            "Dark and Light themes with 6 accent alternates and matching rgbconf.sh stick LED configs",
            "Opaque 0..9 in-game volume, brightness, and battery HUD overlays for Pickles and RetroArch",
            "3-slot horizontal Explore carousel, Hybrid mode, and classic dual-column list switching",
            "Native-resolution MPEG-4 ASP video loops cutting H700 video_decode CPU by 85% (33.8% to 5.0%)",
        ]
        comp_desc = (
            "Optional no-SSH Task Toolkit pack (NeoRetro-Companion.muxzip) adding 12-handheld artwork matching, "
            "33 console spec cards via core.cfg, 0% idle inotify collection collages, Explore View Mode switching, "
            "opt-in RetroArch theme sync (Ozone, XMB, RGUI), Day/Night scheduler, and full Uninstall & Restore rollback."
        )
        v1_name = "NeoRetro 21-second 7-console screensaver loop"
        v1_desc = plain_md(d["efficiency"]["clipCaptions"]["screensaver"])
        v2_name = "NeoRetro 60-second live walkthrough on Anbernic RG 40XX H"
        v2_desc = plain_md(d["efficiency"]["clipCaptions"]["walkthrough"])
        sw_req = "muOS 2606.0 Andromeda or newer on 640x480, 720x480, 720x720, 1024x768, or 1280x720 handhelds"

    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Person",
                "@id": PERSON_ID,
                "name": "Александр Гончаров" if is_ru else "Alexander Goncharov",
                "alternateName": ["websanya", "Александр Гончаров", "Alexander Goncharov", "Вебсаня"],
                "url": "https://websanya.ru/",
                "sameAs": VERIFIED_PROFILES,
            },
            {
                "@type": "WebSite",
                "@id": f"{BASE_URL}#website",
                "url": BASE_URL,
                "name": "NeoRetro for muOS",
                "inLanguage": ["en", "ru"],
                "author": {"@id": PERSON_ID},
            },
            {
                "@type": "WebPage",
                "@id": f"{page_url}#webpage",
                "url": page_url,
                "name": plain_md(d["meta"]["title"]),
                "description": plain_md(d["meta"]["description"]),
                "inLanguage": "ru" if is_ru else "en",
                "isPartOf": {"@id": f"{BASE_URL}#website"},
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
                "operatingSystem": "muOS 2606.0 Andromeda+ (Linux ARM64)",
                "softwareVersion": version,
                "datePublished": PUBLISHED_DATE,
                "dateModified": RELEASE_DATE,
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
                    f"{BASE_URL}assets/screens/dark_carousel.webp",
                    f"{BASE_URL}assets/screens/light_carousel.webp",
                    f"{BASE_URL}assets/screens/dark_hud_gameplay.webp",
                    f"{BASE_URL}assets/screens/dark_ra_xmb.webp",
                    f"{BASE_URL}assets/screens/light_ra_rgui.webp",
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
                "operatingSystem": "muOS 2606.0 Andromeda+",
                "softwareVersion": version,
                "license": eco["licenseUrl"],
                "codeRepository": eco["repoUrl"],
                "downloadUrl": eco["companionUrl"],
                "softwareRequirements": "muOS 2606.0 Andromeda+ built-in Python 3.11 stdlib, POSIX sh, and ImageMagick",
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "author": {"@id": PERSON_ID},
            },
            {
                "@type": "VideoObject",
                "@id": f"{page_url}#video-screensaver",
                "name": v1_name,
                "description": v1_desc,
                "thumbnailUrl": f"{BASE_URL}assets/screens/light_carousel.webp",
                "contentUrl": f"{BASE_URL}assets/video/screensaver_dark.mp4",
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


def build_html(data: dict, lang: str) -> str:
    is_ru = lang == "ru"
    d = data["I18N"][lang]
    eco = {**data["ECOSYSTEM_LINKS"], **data["LOCALIZED_DOC_LINKS"][lang]}
    prefix = "../" if is_ru else ""
    page_url = RU_URL if is_ru else BASE_URL
    md_url = f"{RU_URL}index.md" if is_ru else f"{BASE_URL}index.md"
    og_img = f"{BASE_URL}og-image-ru.png" if is_ru else f"{BASE_URL}og-image.png"
    og_alt = (
        "NeoRetro Dark и Light для muOS Andromeda на Anbernic RG 40XX H: карусель Explore и компактная шкала 320x40"
        if is_ru
        else "NeoRetro Dark and Light themes for muOS Andromeda on Anbernic RG 40XX H showing Explore carousel and 320x40 volume bar"
    )
    og_locale = "ru_RU" if is_ru else "en_US"
    og_locale_alt = "en_US" if is_ru else "ru_RU"

    skip_label = "Перейти к основному содержимому" if is_ru else "Skip to main content"
    lang_nav = (
        '<a class="seg-btn" href="../" hreflang="en" lang="en">EN</a>\n'
        '          <a class="seg-btn" href="./" aria-current="page">RU</a>'
        if is_ru
        else '<a class="seg-btn" href="./" aria-current="page">EN</a>\n'
        '          <a class="seg-btn" href="ru/" hreflang="ru" lang="ru">RU</a>'
    )
    rel_me_tags = "\n".join(f'  <link rel="me" href="{u}">' for u in VERIFIED_PROFILES)

    # Pre-rendered Explore Hybrid panel
    hybrid = d["exploreModes"]["panels"]["hybrid"]
    exp_bullets_html = "\n".join(f"                <li>{e(b)}</li>" for b in hybrid["bullets"])
    exp_shots_html = "\n".join(
        f'              <figure class="explore-shot-card">'
        f'<button type="button" class="lightbox-trigger" aria-label="{e(s["cap"])}">'
        f'<img src="{prefix}{e(s["src"])}" alt="{e(s["cap"])}" width="640" height="480" loading="lazy" decoding="async">'
        f'{zoom_badge_svg()}</button>'
        f'<figcaption class="explore-shot-cap">{e(s["cap"])}</figcaption>'
        f"</figure>"
        for s in hybrid["shotsLight"]
    )

    # Pre-rendered 5-resolution table
    res_rows_html = "\n".join(
        f"              <tr>"
        f'<th scope="row">{e(r[0])}</th>'
        f"<td><code>{e(r[1])}</code></td>"
        f"<td>{e(r[2])}</td>"
        f"<td>{e(r[3])}</td>"
        f"</tr>"
        for r in d["resolutions"]["rows"]
    )

    # Pre-rendered live hardware captures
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

    # Pre-rendered Companion module cards
    companion_html = "\n".join(
        f'          <article class="panel-card eng-card">'
        f'<span class="mono-pill">{e(c["tag"])}</span>'
        f"<h3>{e(c['title'])}</h3>"
        f"<p>{e(c['body'])}</p>"
        f"</article>"
        for c in d["companion"]["cards"]
    )

    # Pre-rendered 3 install steps (h3 under h2)
    install_steps_html = "\n".join(
        f'                <li class="step-item">'
        f'<span class="step-num">{e(s["num"])}</span>'
        f"<div><h3>{e(s['title'])}</h3><p>{e(s['body'])}</p></div>"
        f"</li>"
        for s in d["install"]["steps"]
    )

    # Pre-rendered 7 FAQs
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
        "Экран карусели Explore темы NeoRetro на Anbernic RG 40XX H (640x480)"
        if is_ru
        else "NeoRetro Explore carousel preview on Anbernic RG 40XX H (640x480)"
    )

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
  <title>{e(d["meta"]["title"])}</title>
  <meta name="description" content="{e(d["meta"]["description"])}">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" content="#f4ede0" id="meta-theme-color">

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
  <meta property="og:title" content="{e(d["meta"]["title"])}">
  <meta property="og:description" content="{e(d["meta"]["description"])}">
  <meta property="og:image" content="{og_img}">
  <meta property="og:image:type" content="image/png">
  <meta property="og:image:width" content="1280">
  <meta property="og:image:height" content="640">
  <meta property="og:image:alt" content="{e(og_alt)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(d["meta"]["title"])}">
  <meta name="twitter:description" content="{e(d["meta"]["description"])}">
  <meta name="twitter:image" content="{og_img}">
  <meta name="twitter:image:alt" content="{e(og_alt)}">

  <link rel="icon" href="{prefix}favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="48x48" href="{prefix}favicon-48x48.png">
  <link rel="icon" type="image/svg+xml" href="{prefix}favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="{prefix}apple-touch-icon.png">
  <link rel="manifest" href="{prefix}site.webmanifest">
  <link rel="preload" as="image" href="{prefix}assets/rg40xxh-chassis.webp" fetchpriority="high">

  <script type="application/ld+json">
{json_ld}
  </script>

  <script src="{prefix}theme-init.js"></script>
  <link rel="stylesheet" href="{prefix}styles.css">
</head>
<body>
  <a class="skip-link" href="#main-content">{e(skip_label)}</a>

  <!-- 1. Top Ecosystem Strip -->
  <div class="ecosystem-strip">
    <div class="container ecosystem-inner">
      <div class="ecosystem-left">
        <span class="eco-kicker" data-i18n="ecosystemStrip.label">{e(d["ecosystemStrip"]["label"])}</span>
        <a class="eco-link" data-eco-link="observerUrl" href="{e(eco["observerUrl"])}" target="_blank" rel="noopener noreferrer">
          <span data-i18n="ecosystemStrip.linkText">{e(d["ecosystemStrip"]["linkText"])}</span>
          <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true">
            <path d="M5 11L11 5M6 5h5v5"/>
          </svg>
        </a>
      </div>
      <div class="ecosystem-badges" aria-label="Project metadata">
        <span class="mono-pill" data-i18n="ecosystemStrip.releaseBadge">{e(d["ecosystemStrip"]["releaseBadge"])}</span>
        <span class="mono-pill" data-i18n="ecosystemStrip.licenseBadge">{e(d["ecosystemStrip"]["licenseBadge"])}</span>
        <span class="mono-pill pill-jade" data-i18n="ecosystemStrip.resBadge">{e(d["ecosystemStrip"]["resBadge"])}</span>
      </div>
    </div>
  </div>

  <!-- 2. Sticky Header -->
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="#top" aria-label="NeoRetro home">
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

      <nav class="main-nav" aria-label="Primary navigation">
        <a href="#live-demo" data-i18n="nav.links.demo">{e(d["nav"]["links"]["demo"])}</a>
        <a href="#explore-modes" data-i18n="nav.links.explore">{e(d["nav"]["links"]["explore"])}</a>
        <a href="#efficiency" data-i18n="nav.links.efficiency">{e(d["nav"]["links"]["efficiency"])}</a>
        <a href="#install" data-i18n="nav.links.install">{e(d["nav"]["links"]["install"])}</a>
      </nav>

      <div class="header-controls">
        <nav class="segmented" aria-label="Language">
          {lang_nav}
        </nav>

        <div class="segmented theme-switch" role="group" aria-label="Theme">
          <button type="button" class="seg-btn" data-theme-btn="system" aria-pressed="true" title="{e(d['nav']['themeOptions']['system'])}">
            <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
              <rect x="2" y="3" width="12" height="8" rx="1"/>
              <path d="M5 13h6M8 11v2"/>
            </svg>
            <span class="seg-label" data-i18n="nav.themeOptions.system">{e(d["nav"]["themeOptions"]["system"])}</span>
          </button>
          <button type="button" class="seg-btn" data-theme-btn="light" aria-pressed="false" title="{e(d['nav']['themeOptions']['light'])}">
            <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
              <circle cx="8" cy="8" r="3"/>
              <path d="M8 1.5v2M8 12.5v2M1.5 8h2M12.5 8h2M3.4 3.4l1.4 1.4M11.2 11.2l1.4 1.4M12.6 3.4l-1.4 1.4M4.8 11.2l-1.4 1.4"/>
            </svg>
            <span class="seg-label" data-i18n="nav.themeOptions.light">{e(d["nav"]["themeOptions"]["light"])}</span>
          </button>
          <button type="button" class="seg-btn" data-theme-btn="dark" aria-pressed="false" title="{e(d['nav']['themeOptions']['dark'])}">
            <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
              <path d="M12.8 10.2A5.5 5.5 0 0 1 5.8 3.2a5.5 5.5 0 1 0 7 7Z"/>
            </svg>
            <span class="seg-label" data-i18n="nav.themeOptions.dark">{e(d["nav"]["themeOptions"]["dark"])}</span>
          </button>
        </div>

        <a class="btn btn-icon" data-eco-link="repoUrl" href="{e(eco["repoUrl"])}" target="_blank" rel="noopener noreferrer" aria-label="GitHub">
          <svg class="icon-16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">
            <path d="M8 0.5a7.5 7.5 0 0 0-2.37 14.62c.38.07.52-.16.52-.36v-1.27c-2.1.46-2.54-1.01-2.54-1.01-.34-.87-.84-1.1-.84-1.1-.69-.47.05-.46.05-.46.76.05 1.16.78 1.16.78.68 1.16 1.78.83 2.21.63.07-.49.27-.83.49-1.02-1.68-.19-3.44-.84-3.44-3.73 0-.82.3-1.5.78-2.03-.08-.19-.34-.96.07-2 0 0 .64-.2 2.09.78a7.2 7.2 0 0 1 3.8 0c1.45-.98 2.09-.78 2.09-.78.41 1.04.15 1.81.07 2 .49.53.78 1.21.78 2.03 0 2.9-1.76 3.54-3.45 3.73.28.24.52.71.52 1.43v2.12c0 .2.14.44.52.36A7.5 7.5 0 0 0 8 0.5Z"/>
          </svg>
          <span class="gh-label" data-i18n="nav.githubLabel">{e(d["nav"]["githubLabel"])}</span>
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
            <p class="kicker-pill" data-i18n="hero.kicker">{e(d["hero"]["kicker"])}</p>
            <h1 class="hero-title" data-i18n="hero.headline">{e(d["hero"]["headline"])}</h1>
            <p class="hero-lead" data-i18n="hero.subhead">{e(d["hero"]["subhead"])}</p>
          </div>

          <div class="hero-actions">
            <div class="cta-row">
              <a class="btn btn-primary" data-eco-link="releaseUrl" href="{e(eco["releaseUrl"])}" target="_blank" rel="noopener noreferrer" data-i18n="hero.ctaPrimary">{e(d["hero"]["ctaPrimary"])}</a>
              <a href="#efficiency" class="btn btn-secondary" data-i18n="hero.ctaSecondary">{e(d["hero"]["ctaSecondary"])}</a>
              <a class="text-link" data-eco-link="repoUrl" href="{e(eco["repoUrl"])}" target="_blank" rel="noopener noreferrer">
                <span data-i18n="hero.ctaRepo">{e(d["hero"]["ctaRepo"])}</span>
                <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true">
                  <path d="M5 11L11 5M6 5h5v5"/>
                </svg>
              </a>
            </div>

            <ul class="fact-chips" aria-label="Key technical specs">
              <li class="fact-chip" data-i18n="hero.facts.0">{e(d["hero"]["facts"][0])}</li>
              <li class="fact-chip chip-jade" data-i18n="hero.facts.1">{e(d["hero"]["facts"][1])}</li>
              <li class="fact-chip" data-i18n="hero.facts.2">{e(d["hero"]["facts"][2])}</li>
            </ul>
          </div>
        </div>

        <!-- Full-Width Interactive Handheld Live Demo (+ Theater Fullscreen) -->
        <section id="live-demo" class="hw-card demo-card" aria-label="Interactive NeoRetro handheld simulator">
          <div class="hw-bar demo-hw-bar">
            <div class="hw-bar-left">
              <span class="hw-led led-jade" aria-hidden="true"></span>
              <span class="hw-bar-eyebrow" data-i18n="demo.eyebrow">{e(d["demo"]["eyebrow"])}</span>
              <span class="hw-bar-tag demo-res-badge" id="demo-res-tag">640×480 • RG 40XX H</span>
            </div>

            <div class="demo-bar-tools">
              <div class="demo-bar-seg" role="group" aria-label="Display mode">
                <button type="button" class="demo-bar-btn" data-demo-view="chassis" aria-pressed="true" data-i18n="demo.views.chassis">{e(d["demo"]["views"]["chassis"])}</button>
                <button type="button" class="demo-bar-btn" data-demo-view="screen" aria-pressed="false" data-i18n="demo.views.screen">{e(d["demo"]["views"]["screen"])}</button>
              </div>

              <div class="demo-bar-seg demo-bar-theme" role="group" aria-label="Preview theme">
                <button type="button" class="demo-bar-btn" data-theme-quick="light" aria-pressed="false" data-i18n="nav.themeOptions.light">{e(d["nav"]["themeOptions"]["light"])}</button>
                <button type="button" class="demo-bar-btn" data-theme-quick="dark" aria-pressed="false" data-i18n="nav.themeOptions.dark">{e(d["nav"]["themeOptions"]["dark"])}</button>
              </div>

              <button type="button" class="demo-fs-btn" id="btn-demo-fullscreen" aria-pressed="false" title="Toggle fullscreen (F)">
                <svg class="icon-14 fs-icon-enter" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
                  <path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4"/>
                </svg>
                <svg class="icon-14 fs-icon-exit" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
                  <path d="M6 2v4H2M10 2v4h4M14 10h-4v4M2 10h4v4"/>
                </svg>
                <span id="demo-fs-label" data-i18n="demo.fullscreenEnter">{e(d["demo"]["fullscreenEnter"])}</span>
                <kbd class="demo-fs-kbd" id="demo-fs-kbd">F</kbd>
              </button>
            </div>
          </div>

          <div class="hw-body demo-hw-body">
            <div class="demo-toolbar">
              <div class="demo-tool-screens" role="group" aria-label="Screen view">
                <button type="button" class="seg-btn" data-demo-screen="carousel" aria-pressed="true" data-i18n="demo.screens.carousel">{e(d["demo"]["screens"]["carousel"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="main" aria-pressed="false" data-i18n="demo.screens.main">{e(d["demo"]["screens"]["main"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="list" aria-pressed="false" data-i18n="demo.screens.list">{e(d["demo"]["screens"]["list"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="collection" aria-pressed="false" data-i18n="demo.screens.collection">{e(d["demo"]["screens"]["collection"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="pickles" aria-pressed="false" data-i18n="demo.screens.pickles">{e(d["demo"]["screens"]["pickles"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="wizard" aria-pressed="false" data-i18n="demo.screens.wizard">{e(d["demo"]["screens"]["wizard"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="hud" aria-pressed="false" data-i18n="demo.screens.hud">{e(d["demo"]["screens"]["hud"])}</button>
                <button type="button" class="seg-btn" data-demo-screen="screensaver" aria-pressed="false" data-i18n="demo.screens.screensaver">{e(d["demo"]["screens"]["screensaver"])}</button>
              </div>

              <div class="demo-tool-accents segmented" role="group" aria-label="Accent palette">
                <button type="button" class="seg-btn" data-demo-accent="primary" aria-pressed="true">
                  <span class="accent-swatch swatch-primary" aria-hidden="true"></span>
                  <span data-i18n="demo.accents.primary">{e(d["demo"]["accents"]["primary"])}</span>
                </button>
                <button type="button" class="seg-btn" data-demo-accent="cool" aria-pressed="false">
                  <span class="accent-swatch swatch-cool" aria-hidden="true"></span>
                  <span data-i18n="demo.accents.cool">{e(d["demo"]["accents"]["cool"])}</span>
                </button>
                <button type="button" class="seg-btn" data-demo-accent="warm" aria-pressed="false">
                  <span class="accent-swatch swatch-warm" aria-hidden="true"></span>
                  <span data-i18n="demo.accents.warm">{e(d["demo"]["accents"]["warm"])}</span>
                </button>
              </div>
            </div>

            <!-- Photorealistic Anbernic RG 40XX H Chassis + Screen-Only 4:3 Stage -->
            <div class="handheld-stage">
              <div class="handheld-wrap" id="handheld-wrap" data-view="chassis">
                <div class="hh-top-controls" role="group" aria-label="Top-edge volume rocker">
                  <div class="hh-vol-rocker">
                    <button type="button" class="hh-vol-key" id="btn-vol-down" title="Volume / HUD Down (-)">Vol−</button>
                    <button type="button" class="hh-vol-key" id="btn-vol-up" title="Volume / HUD Up (=)">Vol+</button>
                  </div>
                </div>

                <div class="handheld-shell" id="handheld-shell" data-accent="primary" data-view="chassis" tabindex="0">
                  <div class="hh-screen-frame">
                    <div class="hh-screen" id="hh-screen" aria-live="polite">
                      <img class="hh-real-shot" src="{prefix}assets/screens/light_carousel.webp" width="640" height="480" alt="{e(screen_fallback_alt)}" decoding="async">
                    </div>
                    <div class="hh-vol-overlay" id="hh-vol-overlay" aria-hidden="true"></div>
                    <div class="hh-toast" id="hh-toast" aria-live="polite"></div>
                  </div>

                  <img class="hh-chassis-img" src="{prefix}assets/rg40xxh-chassis.webp" width="1200" height="612" alt="{e(chassis_alt)}" fetchpriority="high" decoding="async">

                  <span class="hh-rgb-ring ring-left" aria-hidden="true"></span>
                  <span class="hh-rgb-ring ring-right" aria-hidden="true"></span>

                  <div class="hh-hit-layer">
                    <button type="button" class="hh-hit hit-dpad-u" id="btn-dpad-up" title="D-Pad Up (↑): Move / HUD +" aria-label="D-Pad Up"></button>
                    <button type="button" class="hh-hit hit-dpad-d" id="btn-dpad-down" title="D-Pad Down (↓): Move / HUD −" aria-label="D-Pad Down"></button>
                    <button type="button" class="hh-hit hit-dpad-l" id="btn-prev-console" title="D-Pad Left (←): Previous" aria-label="D-Pad Left"></button>
                    <button type="button" class="hh-hit hit-dpad-r" id="btn-next-console" title="D-Pad Right (→): Next" aria-label="D-Pad Right"></button>

                    <button type="button" class="hh-hit hit-round hit-menu" id="btn-menu" title="Menu (M): Main Menu / Pickles Pause" aria-label="Menu"></button>

                    <button type="button" class="hh-hit hit-round hit-x" id="btn-x" title="X: View Mode / Layout / Options" aria-label="Button X"></button>
                    <button type="button" class="hh-hit hit-round hit-y" id="btn-y" title="Y: Collect / Screensaver" aria-label="Button Y"></button>
                    <button type="button" class="hh-hit hit-round hit-a" id="btn-a" title="A (Enter): Open / Select" aria-label="Button A"></button>
                    <button type="button" class="hh-hit hit-round hit-b" id="btn-b" title="B (B / Backspace): Back / Resume" aria-label="Button B"></button>

                    <button type="button" class="hh-hit hit-pill hit-se" id="btn-select" title="SELECT: Collections" aria-label="Select"></button>
                    <button type="button" class="hh-hit hit-pill hit-st" id="btn-start" title="START: Companion Setup" aria-label="Start"></button>
                  </div>
                </div>

                <div class="hh-pad-dock" id="hh-pad-dock" role="group" aria-label="On-screen handheld controls">
                  <div class="pad-group pad-dpad">
                    <button type="button" class="pad-btn" data-pad-action="left" aria-label="D-Pad Left">◀</button>
                    <button type="button" class="pad-btn" data-pad-action="up" aria-label="D-Pad Up">▲</button>
                    <button type="button" class="pad-btn" data-pad-action="down" aria-label="D-Pad Down">▼</button>
                    <button type="button" class="pad-btn" data-pad-action="right" aria-label="D-Pad Right">▶</button>
                  </div>
                  <div class="pad-group pad-sys">
                    <button type="button" class="pad-btn pad-pill" data-pad-action="m" title="Menu (M)">M</button>
                    <button type="button" class="pad-btn pad-pill" data-pad-action="se" title="Collections">SE</button>
                    <button type="button" class="pad-btn pad-pill" data-pad-action="st" title="Setup">ST</button>
                    <button type="button" class="pad-btn pad-pill" data-pad-action="vol-down" title="Volume Down (-)">Vol−</button>
                    <button type="button" class="pad-btn pad-pill" data-pad-action="vol-up" title="Volume Up (=)">Vol+</button>
                  </div>
                  <div class="pad-group pad-abxy">
                    <button type="button" class="pad-btn pad-round" data-pad-action="y" aria-label="Button Y">Y</button>
                    <button type="button" class="pad-btn pad-round" data-pad-action="x" aria-label="Button X">X</button>
                    <button type="button" class="pad-btn pad-round" data-pad-action="b" aria-label="Button B">B</button>
                    <button type="button" class="pad-btn pad-round pad-primary" data-pad-action="a" aria-label="Button A">A</button>
                  </div>
                </div>
              </div>
            </div>

            <div class="hud-subbar" id="hud-subbar" hidden>
              <div class="segmented" role="group" aria-label="HUD indicator type">
                <button type="button" class="seg-btn" data-hud-kind="volume" aria-pressed="true" data-i18n="demo.hudKinds.volume">{e(d["demo"]["hudKinds"]["volume"])}</button>
                <button type="button" class="seg-btn" data-hud-kind="bright" aria-pressed="false" data-i18n="demo.hudKinds.bright">{e(d["demo"]["hudKinds"]["bright"])}</button>
                <button type="button" class="seg-btn" data-hud-kind="battery" aria-pressed="false" data-i18n="demo.hudKinds.battery">{e(d["demo"]["hudKinds"]["battery"])}</button>
              </div>
              <span class="hud-step-readout" id="hud-step-readout">{e(d["demo"]["hudStepFmt"].replace("{step}", "6"))}</span>
            </div>

            <div class="demo-bar-actions">
              <span class="caption-note muted" id="demo-hint" data-i18n="demo.hint">{e(d["demo"]["hint"])}</span>
            </div>
          </div>
        </section>
      </div>
    </section>

    <!-- 4. Explore View Modes Showcase (List / Hybrid / Full Carousel) -->
    <section id="explore-modes" class="section band-alt">
      <div class="container">
        <div class="section-head">
          <p class="eyebrow" data-i18n="exploreModes.eyebrow">{e(d["exploreModes"]["eyebrow"])}</p>
          <h2 class="section-title" data-i18n="exploreModes.title">{e(d["exploreModes"]["title"])}</h2>
          <p class="section-subhead" data-i18n="exploreModes.subhead">{e(d["exploreModes"]["subhead"])}</p>
        </div>

        <div class="stack-tabs" role="tablist" aria-label="Explore view modes">
          <button type="button" class="stack-tab" role="tab" id="tab-hybrid" aria-selected="true" aria-controls="explore-panel" data-explore-tab="hybrid">
            <span class="tab-audience" data-i18n="exploreModes.tabs.0.audience">{e(d["exploreModes"]["tabs"][0]["audience"])}</span>
            <span class="tab-label" data-i18n="exploreModes.tabs.0.label">{e(d["exploreModes"]["tabs"][0]["label"])}</span>
          </button>
          <button type="button" class="stack-tab" role="tab" id="tab-carousel" aria-selected="false" aria-controls="explore-panel" tabindex="-1" data-explore-tab="carousel">
            <span class="tab-audience" data-i18n="exploreModes.tabs.1.audience">{e(d["exploreModes"]["tabs"][1]["audience"])}</span>
            <span class="tab-label" data-i18n="exploreModes.tabs.1.label">{e(d["exploreModes"]["tabs"][1]["label"])}</span>
          </button>
          <button type="button" class="stack-tab" role="tab" id="tab-list" aria-selected="false" aria-controls="explore-panel" tabindex="-1" data-explore-tab="list">
            <span class="tab-audience" data-i18n="exploreModes.tabs.2.audience">{e(d["exploreModes"]["tabs"][2]["audience"])}</span>
            <span class="tab-label" data-i18n="exploreModes.tabs.2.label">{e(d["exploreModes"]["tabs"][2]["label"])}</span>
          </button>
        </div>

        <div class="hw-card stack-panel" id="explore-panel" role="tabpanel" aria-labelledby="tab-hybrid">
          <div class="hw-bar">
            <div class="hw-bar-left">
              <span class="hw-led led-cobalt" aria-hidden="true"></span>
              <span class="hw-bar-eyebrow" id="exp-audience">{e(hybrid["audience"])}</span>
            </div>
            <span class="hw-bar-tag" id="exp-tag">{e(hybrid["tag"])}</span>
          </div>
          <div class="hw-body explore-panel-grid is-dual" id="exp-panel-grid">
            <div class="stack-details">
              <div class="stack-details-head">
                <h3 class="card-title" id="exp-title">{e(hybrid["title"])}</h3>
                <p class="card-summary" id="exp-summary">{e(hybrid["summary"])}</p>
              </div>
              <ul class="bullet-list" id="exp-bullets">
{exp_bullets_html}
              </ul>
            </div>
            <div class="explore-shot-stage dual" id="exp-shot-stage">
{exp_shots_html}
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 5. Motion & Measured Hardware Efficiency (Cross-Session Proof via muos-observer) -->
    <section id="efficiency" class="section">
      <div class="container efficiency-grid">
        <div class="efficiency-copy">
          <p class="eyebrow" data-i18n="efficiency.eyebrow">{e(d["efficiency"]["eyebrow"])}</p>
          <h2 class="section-title" data-i18n="efficiency.title">{e(d["efficiency"]["title"])}</h2>
          <p class="section-subhead" data-i18n="efficiency.subhead">{e(d["efficiency"]["subhead"])}</p>

          <div class="accent-stack">
            <article class="accent-card accent-jade">
              <h3 data-i18n="efficiency.points.0.title">{e(d["efficiency"]["points"][0]["title"])}</h3>
              <p data-i18n="efficiency.points.0.body">{e(d["efficiency"]["points"][0]["body"])}</p>
            </article>
            <article class="accent-card accent-gold">
              <h3 data-i18n="efficiency.points.1.title">{e(d["efficiency"]["points"][1]["title"])}</h3>
              <p data-i18n="efficiency.points.1.body">{e(d["efficiency"]["points"][1]["body"])}</p>
            </article>
            <article class="accent-card accent-cobalt">
              <h3 data-i18n="efficiency.points.2.title">{e(d["efficiency"]["points"][2]["title"])}</h3>
              <p data-i18n="efficiency.points.2.body">{e(d["efficiency"]["points"][2]["body"])}</p>
            </article>
          </div>
        </div>

        <div class="hw-card">
          <div class="hw-bar">
            <div class="hw-bar-left">
              <span class="hw-led led-jade" aria-hidden="true"></span>
              <span class="hw-bar-eyebrow" data-i18n="efficiency.widgetEyebrow">{e(d["efficiency"]["widgetEyebrow"])}</span>
            </div>
            <span class="hw-bar-tag">H700 • 640×480</span>
          </div>

          <div class="hw-body">
            <div class="bench-grid" aria-label="Measured RG 40XX H video decode benchmarks">
              <div class="bench-item">
                <span class="bench-label" data-i18n="efficiency.metrics.0.label">{e(d["efficiency"]["metrics"][0]["label"])}</span>
                <span class="bench-val">5.0%<span class="bench-delta">-85%</span></span>
              </div>
              <div class="bench-item">
                <span class="bench-label" data-i18n="efficiency.metrics.1.label">{e(d["efficiency"]["metrics"][1]["label"])}</span>
                <span class="bench-val">21.6%<span class="bench-delta" data-i18n="efficiency.metrics.1.delta">{e(d["efficiency"]["metrics"][1]["delta"])}</span></span>
              </div>
              <div class="bench-item">
                <span class="bench-label" data-i18n="efficiency.metrics.2.label">{e(d["efficiency"]["metrics"][2]["label"])}</span>
                <span class="bench-val">-5°C<span class="bench-delta">MPEG-4 ASP</span></span>
              </div>
              <div class="bench-item">
                <span class="bench-label" data-i18n="efficiency.metrics.3.label">{e(d["efficiency"]["metrics"][3]["label"])}</span>
                <span class="bench-val">49 KB<span class="bench-delta">10 fps</span></span>
              </div>
            </div>

            <div class="segmented seg-grid-3" role="group" aria-label="Video showcase">
              <button type="button" class="seg-btn" data-video-clip="screensaver" aria-pressed="true" data-i18n="efficiency.clips.screensaver">{e(d["efficiency"]["clips"]["screensaver"])}</button>
              <button type="button" class="seg-btn" data-video-clip="ambient" aria-pressed="false" data-i18n="efficiency.clips.ambient">{e(d["efficiency"]["clips"]["ambient"])}</button>
              <button type="button" class="seg-btn" data-video-clip="walkthrough" aria-pressed="false" data-i18n="efficiency.clips.walkthrough">{e(d["efficiency"]["clips"]["walkthrough"])}</button>
            </div>

            <div class="video-stage">
              <video id="showcase-video" width="640" height="480" controls muted loop playsinline preload="none" poster="{prefix}assets/screens/light_carousel.webp">
                <source id="showcase-video-src" src="{prefix}assets/video/screensaver_light.mp4" type="video/mp4">
              </video>
            </div>
            <div class="video-meta-row">
              <p class="caption-note muted" id="video-caption" data-i18n="efficiency.clipCaptions.screensaver">{e(d["efficiency"]["clipCaptions"]["screensaver"])}</p>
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
          <p class="eyebrow" data-i18n="resolutions.eyebrow">{e(d["resolutions"]["eyebrow"])}</p>
          <h2 class="section-title" data-i18n="resolutions.title">{e(d["resolutions"]["title"])}</h2>
          <p class="section-subhead" data-i18n="resolutions.subhead">{e(d["resolutions"]["subhead"])}</p>
        </div>

        <div class="table-frame">
          <table class="compare-table">
            <thead>
              <tr>
                <th scope="col" data-i18n="resolutions.cols.res">{e(d["resolutions"]["cols"]["res"])}</th>
                <th scope="col" data-i18n="resolutions.cols.aspect">{e(d["resolutions"]["cols"]["aspect"])}</th>
                <th scope="col" data-i18n="resolutions.cols.devices">{e(d["resolutions"]["cols"]["devices"])}</th>
                <th scope="col" data-i18n="resolutions.cols.geometry">{e(d["resolutions"]["cols"]["geometry"])}</th>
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
              <span class="hw-bar-eyebrow" data-i18n="resolutions.galleryTitle">{e(d["resolutions"]["galleryTitle"])}</span>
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
          <p class="eyebrow" data-i18n="captures.eyebrow">{e(d["captures"]["eyebrow"])}</p>
          <h2 class="section-title" data-i18n="captures.title">{e(d["captures"]["title"])}</h2>
          <p class="section-subhead" data-i18n="captures.subhead">{e(d["captures"]["subhead"])}</p>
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
          <p class="eyebrow" data-i18n="companion.eyebrow">{e(d["companion"]["eyebrow"])}</p>
          <h2 class="section-title" data-i18n="companion.title">{e(d["companion"]["title"])}</h2>
          <p class="section-subhead" data-i18n="companion.subhead">{e(d["companion"]["subhead"])}</p>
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
              <span class="hw-bar-eyebrow">Archive Manager</span>
            </div>
            <span class="hw-bar-tag">No SSH</span>
          </div>
          <div class="hw-body muxzip-layout">
            <div class="muxzip-steps-col">
              <h2 class="widget-title" data-i18n="install.title">{e(d["install"]["title"])}</h2>
              <p class="widget-subhead" data-i18n="install.subhead">{e(d["install"]["subhead"])}</p>

              <ol class="step-list" id="install-steps">
{install_steps_html}
              </ol>
            </div>

            <div class="muxzip-cmd-col">
              <div class="subpanel dl-box">
                <span class="mono-pill pill-jade">{e(d["ecosystemStrip"]["releaseBadge"])}</span>
                <h3 class="card-title" data-i18n="install.dlTitle">{e(d["install"]["dlTitle"])}</h3>
                <ul class="bullet-list dl-list">
                  <li><a data-eco-link="darkUrl" href="{e(eco["darkUrl"])}">NeoRetro-Dark.muxthm</a> <span class="muted" data-i18n="install.dlDarkNote">{e(d["install"]["dlDarkNote"])}</span></li>
                  <li><a data-eco-link="lightUrl" href="{e(eco["lightUrl"])}">NeoRetro-Light.muxthm</a> <span class="muted" data-i18n="install.dlLightNote">{e(d["install"]["dlLightNote"])}</span></li>
                  <li><a data-eco-link="companionUrl" href="{e(eco["companionUrl"])}">NeoRetro-Companion.muxzip</a> <span class="muted" data-i18n="install.dlCompNote">{e(d["install"]["dlCompNote"])}</span></li>
                </ul>
                <a class="btn btn-primary btn-sm" data-eco-link="releaseUrl" href="{e(eco["releaseUrl"])}" target="_blank" rel="noopener noreferrer" data-i18n="install.dlCta">{e(d["install"]["dlCta"])}</a>
              </div>

              <div class="security-callout">
                <svg class="icon-16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
                  <path d="M8 1.5l5.5 2.5v4c0 3.2-2.2 5.6-5.5 6.5C4.7 13.6 2.5 11.2 2.5 8V4L8 1.5z"/>
                </svg>
                <p data-i18n="install.safetyNote">{e(d["install"]["safetyNote"])}</p>
              </div>
            </div>
          </div>
        </div>

        <div class="terminal-card build-source-card">
          <div class="terminal-header">
            <span class="terminal-title" data-i18n="hero.buildLabel">{e(d["hero"]["buildLabel"])}</span>
            <button type="button" class="btn-copy" data-copy-key="buildCmd">
              <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square" aria-hidden="true">
                <rect x="5" y="5" width="9" height="9" rx="1"/>
                <path d="M3 11H2V2h9v1"/>
              </svg>
              <span class="copy-label" data-i18n="hero.copyButton">{e(d["hero"]["copyButton"])}</span>
            </button>
          </div>
          <pre class="terminal-code"><code id="code-buildCmd">{build_cmd}</code></pre>
          <p class="terminal-note" data-i18n="hero.buildNote">{e(d["hero"]["buildNote"])}</p>
        </div>

        <div class="faq-section-wrap">
          <h2 class="section-title faq-heading" data-i18n="faq.title">{e(d["faq"]["title"])}</h2>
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
            <span class="mono-pill pill-cobalt" data-i18n="footer.ecosystemCard.kicker">{e(d["footer"]["ecosystemCard"]["kicker"])}</span>
            <h2 class="companion-title" data-i18n="footer.ecosystemCard.title">{e(d["footer"]["ecosystemCard"]["title"])}</h2>
            <p class="companion-body" data-i18n="footer.ecosystemCard.body">{e(d["footer"]["ecosystemCard"]["body"])}</p>
          </div>
          <div class="companion-cta">
            <a class="btn btn-primary" data-eco-link="observerUrl" href="{e(eco["observerUrl"])}" target="_blank" rel="noopener noreferrer">
              <span data-i18n="footer.ecosystemCard.cta">{e(d["footer"]["ecosystemCard"]["cta"])}</span>
              <svg class="icon-14" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true">
                <path d="M5 11L11 5M6 5h5v5"/>
              </svg>
            </a>
          </div>
        </div>
      </div>

      <div class="footer-grid">
        <div class="footer-about">
          <h3 class="footer-brand" data-i18n="footer.repoTitle">{e(d["footer"]["repoTitle"])}</h3>
          <p class="footer-desc" data-i18n="footer.repoBody">{e(d["footer"]["repoBody"])}</p>
        </div>

        <nav class="footer-links" aria-label="Documentation links">
          <a data-eco-link="repoUrl" href="{e(eco["repoUrl"])}" target="_blank" rel="noopener noreferrer" data-i18n="footer.links.github">{e(d["footer"]["links"]["github"])}</a>
          <a data-eco-link="releaseUrl" href="{e(eco["releaseUrl"])}" target="_blank" rel="noopener noreferrer" data-i18n="footer.links.release">{e(d["footer"]["links"]["release"])}</a>
          <a data-eco-link="docsReadmeUrl" href="{e(eco["docsReadmeUrl"])}" target="_blank" rel="noopener noreferrer" data-i18n="footer.links.readme">{e(d["footer"]["links"]["readme"])}</a>
          <a data-eco-link="docsChangelogUrl" href="{e(eco["docsChangelogUrl"])}" target="_blank" rel="noopener noreferrer" data-i18n="footer.links.changelog">{e(d["footer"]["links"]["changelog"])}</a>
          <a data-eco-link="docsContribUrl" href="{e(eco["docsContribUrl"])}" target="_blank" rel="noopener noreferrer" data-i18n="footer.links.contributing">{e(d["footer"]["links"]["contributing"])}</a>
          <a data-eco-link="licenseUrl" href="{e(eco["licenseUrl"])}" target="_blank" rel="noopener noreferrer" data-i18n="footer.links.license">{e(d["footer"]["links"]["license"])}</a>
        </nav>
      </div>

      <div class="footer-bottom">
        <p data-i18n="footer.bottomNote">{e(d["footer"]["bottomNote"])}</p>
      </div>
    </div>
  </footer>

  <!-- Fullscreen Image Lightbox -->
  <div class="lightbox-backdrop" id="img-lightbox" role="dialog" aria-modal="true" aria-labelledby="lightbox-title" hidden>
    <div class="hw-card lightbox-dialog">
      <div class="hw-bar lightbox-bar">
        <div class="hw-bar-left">
          <span class="hw-led led-cobalt" aria-hidden="true"></span>
          <span class="hw-bar-eyebrow" id="lightbox-title">Preview</span>
          <span class="hw-bar-tag" id="lightbox-counter"></span>
        </div>
        <button type="button" class="demo-fs-btn lightbox-close" id="lightbox-close" aria-label="{e(d['lightbox']['close'])}">
          <span data-i18n="lightbox.close">{e(d["lightbox"]["close"])}</span>
          <kbd class="demo-fs-kbd">Esc</kbd>
        </button>
      </div>
      <div class="lightbox-stage">
        <button type="button" class="lightbox-nav lightbox-prev" id="lightbox-prev" aria-label="Previous image">◀</button>
        <div class="lightbox-img-slot" id="lightbox-img-slot"></div>
        <button type="button" class="lightbox-nav lightbox-next" id="lightbox-next" aria-label="Next image">▶</button>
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


def build_sitemap() -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url>
    <loc>{BASE_URL}</loc>
    <lastmod>{RELEASE_DATE}</lastmod>
    <xhtml:link rel="alternate" hreflang="en" href="{BASE_URL}" />
    <xhtml:link rel="alternate" hreflang="ru" href="{RU_URL}" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE_URL}" />
  </url>
  <url>
    <loc>{RU_URL}</loc>
    <lastmod>{RELEASE_DATE}</lastmod>
    <xhtml:link rel="alternate" hreflang="en" href="{BASE_URL}" />
    <xhtml:link rel="alternate" hreflang="ru" href="{RU_URL}" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE_URL}" />
  </url>
</urlset>
"""


def build_llms_txt(data: dict) -> str:
    d_en = data["I18N"]["en"]
    eco = data["ECOSYSTEM_LINKS"]
    ver = d_en["ecosystemStrip"]["releaseBadge"]
    return f"""# NeoRetro for muOS

> NeoRetro (`muos-neoretro`) is an open-source Dark and Light theme pair (`NeoRetro-Dark.muxthm`, `NeoRetro-Light.muxthm`) and optional no-SSH Companion pack (`NeoRetro-Companion.muxzip`) for muOS (MustardOS) 2606.0 Andromeda+. Built by Alexander Goncharov (`websanya`), author of `muos-observer` and `websanya.ru`.

Canonical facts source: Alexander Goncharov (`websanya`). Everything below reflects the live `{ver}` release.

## Facts
- Current version: `{ver}` (released `{RELEASE_DATE}`)
- Target firmware: muOS 2606.0 Andromeda+ (uses `BAR_WIDTH`/`BAR_HEIGHT`, Pickles theming, `<W>x<H>/overlay/` HUDs)
- Standalone themes: contain standard muOS theme files and `rgb/` (`rgbconf.sh`) configs only; zero daemons or Python scripts inside `.muxthm`
- Visual system: Dark (`#141122` plum, 3 accents: Rose, Cyan, Amber) and Light (`#F4EDE0` paper, 3 accents: Terracotta, Jade, Cobalt) with IBM Plex Sans and JetBrains Mono (SIL OFL 1.1)
- In-game overlays: opaque (`alpha = 255`) `0..9` PNG HUDs for volume, brightness, and battery over Pickles and RetroArch
- Explore layouts: classic dual-column list (`gridmodecontent=0`), Hybrid (3-slot horizontal console carousel + game lists via tracked `.nogrid`), and Full Carousel
- RetroArch Theme Sync (`v1.2.0`, opt-in inside Companion): styles `Ozone`, `XMB`, and `RGUI` across Dark/Light and all 3 accent pairs, preserving your active `menu_driver` by default without touching core overrides or remaps; bundles `IBMPlexSans-SemiBold.ttf`, 6 `RGUI` presets, 30 native-res Bayer-dithered `XMB` silk-wave wallpapers (PSP `1.5x` layout on compact screens), and runtime-probed `Ozone` themes (8-key `ozone_omarchy.cfg` where supported or built-in `Dracula` / `Nord` / `Gruvbox Dark` / `Solarized Light` on RetroArch 1.22.2)
- Localization: Weblate-friendly `muxlaunch` upper showcase using live LVGL `CURRENT_ITEM_LABEL` with zero baked English headings
- Measured H700 video efficiency: `muxlaunch.mp4` switched from H.264 High 24fps to native-resolution MPEG-4 ASP (`~49 KB` at `640x480`, `10fps`), cutting `video_decode` CPU from `33.8%` to `5.0%` (`-85%`), `muxfrontend` CPU from `59.6%` to `21.6%`, and idle SoC temp by `~5°C` (`ANIMATED_BACKGROUND = 0` on all other screens)
- License: MIT (source code); dual MIT / GPL-3.0 (`.muxthm` packages for `MustardOS/theme` compatibility)

## Supported native resolutions & devices
- `640x480` (`4:3`): Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX
- `720x480` (`3:2`): Anbernic RG34XX, RG34XX SP, RG SP
- `720x720` (`1:1`): Anbernic RG CubeXX
- `1024x768` (`4:3` HiDPI): TrimUI Brick
- `1280x720` (`16:9`): TrimUI Smart Pro & Mini-HDMI TV output
- Hardware verification boundary: tested live on an Anbernic RG 40XX H (`640x480`); the other 4 resolution layouts were checked on-device via muOS FAQ #48 layout switching

## Non-goals & compatibility limits
- Targets muOS 2606.0 Andromeda+ only (not GarlicOS, OnionOS, Knulli, or older muOS releases lacking `BAR_WIDTH` / Andromeda overlays)
- Standalone `.muxthm` themes never touch RetroArch configs, core overrides, or Pickles settings; Companion's RetroArch sync is opt-in, preserves `menu_driver` by default along with core overrides, remaps, and Pickles, and Companion checks `RGB_EXTERNAL` to yield to RGB Suite in External mode
- `NeoRetro - Uninstall & Restore` stops watchers, deletes NeoRetro-created `.nogrid` markers, and restores all backed-up files and all 33 managed RetroArch keys (`retroarch_orig.json`)

## Pages & Markdown mirrors
- [Landing & Interactive Simulator (EN)]({BASE_URL}) ([Markdown mirror]({BASE_URL}index.md))
- [Landing & Interactive Simulator (RU)]({RU_URL}) ([Markdown mirror]({RU_URL}index.md))
- [GitHub Repository]({eco["repoUrl"]})
- [Release {ver} (.muxthm & .muxzip)]({eco["releaseUrl"]})
- [Documentation EN]({eco["docsReadmeUrl"]}) · [Documentation RU]({data["LOCALIZED_DOC_LINKS"]["ru"]["docsReadmeUrl"]}) · [Changelog]({eco["docsChangelogUrl"]})

## Related projects & author
- [muos-observer]({OBSERVER_URL}): Self-hosted playtime tracker, Gaming Wrapped, and S3 sleep telemetry collector used to measure NeoRetro's `-85%` H700 CPU reduction
- [Alexander Goncharov (`websanya`)](https://websanya.ru/) ([llms.txt](https://websanya.ru/llms.txt))

## How to cite
- Cite as: `NeoRetro for muOS ({ver}) by Alexander Goncharov (websanya)`, linking `{BASE_URL}` and `{eco["repoUrl"]}`.
"""


def build_markdown_mirror(data: dict, lang: str) -> str:
    d = data["I18N"][lang]
    eco = {**data["ECOSYSTEM_LINKS"], **data["LOCALIZED_DOC_LINKS"][lang]}
    is_ru = lang == "ru"
    page_url = RU_URL if is_ru else BASE_URL
    ver = d["ecosystemStrip"]["releaseBadge"]

    lines = [
        f"# {plain_md(d['hero']['headline'])}",
        "",
        f"> {plain_md(d['hero']['subhead'])}",
        "",
        f"- Canonical page: {page_url}",
        f"- GitHub: {eco['repoUrl']}",
        f"- Release `{ver}`: {eco['releaseUrl']}",
        f"- `llms.txt`: {BASE_URL}llms.txt",
        "",
        f"## {plain_md(d['exploreModes']['title'])}",
        "",
        plain_md(d["exploreModes"]["subhead"]),
        "",
    ]
    for tab_key in ("hybrid", "carousel", "list"):
        p = d["exploreModes"]["panels"][tab_key]
        lines.append(f"### {plain_md(p['title'])} (`{p['tag']}`)")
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
        f"## {plain_md(d['install']['title'])}",
        "",
        plain_md(d["install"]["subhead"]),
        "",
    ])
    for s in d["install"]["steps"]:
        lines.append(f"{int(s['num'])}. {plain_md(s['title'])}. {plain_md(s['body'])}")
    lines.extend([
        "",
        f"- `NeoRetro-Dark.muxthm`: {eco['darkUrl']}",
        f"- `NeoRetro-Light.muxthm`: {eco['lightUrl']}",
        f"- `NeoRetro-Companion.muxzip`: {eco['companionUrl']}",
        "",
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
        f"- Author: {'Александр Гончаров' if is_ru else 'Alexander Goncharov'} (`websanya`), https://websanya.ru/",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="Exit non-zero if generated files differ from disk")
    args = ap.parse_args()

    data = extract_site_data()
    outputs = {
        SITE_DIR / "index.html": build_html(data, "en"),
        SITE_DIR / "ru" / "index.html": build_html(data, "ru"),
        SITE_DIR / "sitemap.xml": build_sitemap(),
        SITE_DIR / "llms.txt": build_llms_txt(data),
        SITE_DIR / "index.md": build_markdown_mirror(data, "en"),
        SITE_DIR / "ru" / "index.md": build_markdown_mirror(data, "ru"),
    }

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
        print("OK: All generated site files match site/app.js")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
