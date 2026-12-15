"""Build the three GitHub Pages locales using only the Python standard library."""

import argparse
import ast
from html import escape
import json
from pathlib import Path
import shutil
from xml.etree.ElementTree import Element, SubElement, ElementTree

SOURCE = Path(__file__).resolve().parent
BASE = "https://afu1986.github.io/NAC-Carplay-AndroidAuto-fullscreen/"
REPO = "https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen"
ROUTES = {"en": ("", "English"), "fr": ("fr/", "Français"), "zh-TW": ("zh-tw/", "繁體中文")}
SOCIAL = "assets/nac-carplay-fullscreen-social.png"
UPSTREAM = "https://github.com/ludwig-v/open-my-nac"
LICENSE_URL = f"{REPO}/blob/main/LICENSE"


def installer_version():
    module = ast.parse((SOURCE.parent / "main.py").read_text(encoding="utf-8"))
    for statement in module.body:
        if isinstance(statement, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "VERSION" for target in statement.targets
        ):
            return ast.literal_eval(statement.value)
    raise ValueError("Installer version is missing")


def page(locale, data, verification, version):
    route, _ = ROUTES[locale]
    local = "../" if route else "./"
    url = BASE + route
    title = escape(data["title"])
    name = escape(data["name"])
    description = escape(data["description"], quote=True)
    alternate_links = "\n".join(
        f'<link rel="alternate" hreflang="{language}" href="{BASE}{path}">'
        for language, (path, _) in ROUTES.items()
    )
    language_links = []
    for language, (path, label) in ROUTES.items():
        current = ' aria-current="page"' if language == locale else ""
        language_links.append(f'<a lang="{language}" hreflang="{language}" href="{local}{path}"{current}>{label}</a>')
    structured = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "SoftwareSourceCode", "@id": BASE + "#project", "name": data["name"], "codeRepository": REPO,
             "programmingLanguage": "Python", "softwareVersion": version, "description": data["intro"],
             "license": LICENSE_URL},
            {"@type": "WebSite", "@id": BASE + "#website", "url": BASE, "name": data["name"], "inLanguage": list(ROUTES)},
            {"@type": "WebPage", "@id": url + "#page", "url": url, "name": data["title"],
             "description": data["description"], "inLanguage": locale, "isPartOf": {"@id": BASE + "#website"},
             "about": {"@id": BASE + "#project"}},
        ],
    }
    structured_json = json.dumps(structured, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    meta = f'<meta name="google-site-verification" content="{escape(verification, quote=True)}">' if verification and not route else ""
    labels = [escape(item) for item in data["nav"]]
    language_label, footer_label = {
        "en": ("Languages", "Project links"),
        "fr": ("Langues", "Liens du projet"),
        "zh-TW": ("語言", "專案連結"),
    }[locale]
    diagram_title, stock, expanded, caption = map(escape, data["diagram"])
    headers = list(map(escape, data["compatibility"][:2]))
    rows = data["compatibility"][2:]
    table_rows = "\n".join(
        f"<tr><th scope=\"row\">{escape(item)}</th><td>{escape(result)}</td></tr>"
        for item, result in zip(rows[::2], rows[1::2])
    )
    setup, check, install = map(escape, data["start"])
    restore_title, restore_text = map(escape, data["restore"])
    warn_title, warn_text = map(escape, data["warning"])
    faq = "\n".join(f"<h3>{escape(question)}</h3><p>{escape(answer)}</p>" for question, answer in data["faq"])
    credits_title, upstream_label, ssh_note = map(escape, data["credits"])
    readme_url = f'{REPO}/blob/main/{data["readme_file"]}'
    return f"""<!DOCTYPE html>
<html lang="{locale}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="robots" content="index,follow">
<link rel="canonical" href="{url}">
{alternate_links}
<link rel="alternate" hreflang="x-default" href="{BASE}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="{name}">
<meta property="og:locale" content="{ {'en':'en_US','fr':'fr_FR','zh-TW':'zh_TW'}[locale] }">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:image" content="{BASE}{SOCIAL}">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:image:alt" content="{title} · WHD 1920×720">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{BASE}{SOCIAL}">
<meta name="twitter:image:alt" content="{title} · WHD 1920×720">
{meta}
<link rel="icon" href="{local}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{local}assets/site.css">
<script type="application/ld+json">{structured_json}</script>
</head>
<body>
<a class="skip" href="#main">{escape(data['skip'])}</a>
<header><div class="wrap header">
<a href="{local}">{name}</a>
<nav aria-label="{language_label}">{' '.join(language_links)}</nav>
</div></header>
<main id="main" class="wrap">
<div class="hero">
<h1>{title}</h1>
<p class="lead">{escape(data['intro'])}</p>
<nav class="links" aria-label="{labels[0]} · {labels[1]} · {labels[2]}">
<a href="#compatibility">{labels[0]}</a>
<a href="#quick-start">{labels[1]}</a>
<a href="#faq">{labels[2]}</a>
</nav>
</div>
<section aria-labelledby="geometry">
<h2 id="geometry">{diagram_title}</h2>
<figure>
<div class="compare">
<div><h3>{stock}</h3><div class="display"><span>1200 × 720</span></div></div>
<div><h3>{expanded}</h3><div class="display full"><span>1920 × 720</span></div></div>
</div>
<figcaption>{caption}</figcaption>
</figure>
</section>
<section aria-labelledby="compatibility">
<h2 id="compatibility">{labels[0]}</h2>
<table>
<thead><tr><th scope="col">{headers[0]}</th><th scope="col">{headers[1]}</th></tr></thead>
<tbody>{table_rows}</tbody>
</table>
</section>
<section aria-labelledby="quick-start">
<h2 id="quick-start">{labels[1]}</h2>
<p>{setup}</p>
<p>{check}</p>
<pre class="shell"><code>python3 main.py --lang {locale} --validate-payload
python3 main.py --lang {locale} --check --details 192.168.1.100</code></pre>
<p>{install}</p>
<pre class="shell"><code>python3 main.py --lang {locale} --install 192.168.1.100</code></pre>
<h3>{restore_title}</h3>
<p>{restore_text}</p>
<p><a href="{readme_url}">{escape(data['readme'])}</a> ·
<a href="{REPO}/releases">{escape(data['windows_download'])}</a></p>
<aside class="warning"><h3>{warn_title}</h3><p>{warn_text}</p></aside>
</section>
<section aria-labelledby="faq">
<h2 id="faq">{labels[2]}</h2>
{faq}
</section>
<section aria-labelledby="credits">
<h2 id="credits">{credits_title}</h2>
<p>{upstream_label} · <a href="{UPSTREAM}">ludwig-v/open-my-nac</a>. {ssh_note}</p>
<p><a href="{LICENSE_URL}" rel="license">GPL-2.0-only</a></p>
</section>
</main>
<footer class="wrap">
<span>{escape(data['footer'])} <small>v{escape(version)}</small></span>
<nav aria-label="{footer_label}"><a href="{REPO}">{escape(data['repository'])}</a>
<a href="{REPO}/blob/main/CHANGELOG.md">Changelog</a></nav>
</footer>
</body>
</html>
"""


def build(destination, verification=""):
    locales = json.loads((SOURCE / "locales.json").read_text(encoding="utf-8"))
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SOURCE / "assets", destination / "assets", dirs_exist_ok=True)
    version = installer_version()
    sitemap = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for locale, (route, _) in ROUTES.items():
        folder = destination / route
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(page(locale, locales[locale], verification, version), encoding="utf-8")
        SubElement(SubElement(sitemap, "url"), "loc").text = BASE + route
    ElementTree(sitemap).write(destination / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    name = escape(locales["en"]["name"])
    (destination / "404.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | {name}</title><meta name="robots" content="noindex">
<link rel="stylesheet" href="{BASE}assets/site.css"></head>
<body><main class="wrap hero"><h1>Page not found</h1><p><a href="{BASE}">{name}</a></p>
<nav><a href="{BASE}fr/" lang="fr">Français</a><a href="{BASE}zh-tw/" lang="zh-TW">繁體中文</a></nav>
</main></body></html>
""", encoding="utf-8")
    (destination / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--verification", default="", help="Google Search Console HTML verification token")
    args = parser.parse_args()
    build(args.destination, args.verification)
