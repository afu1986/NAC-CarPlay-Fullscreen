"""Check generated Pages metadata and links, including the project base path."""

from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

from build import BASE, LICENSE_URL, REPO, ROUTES, SOCIAL, UPSTREAM


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = {}
        self.schema = []
        self.in_schema = False
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.setdefault(tag, []).append(attrs)
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.in_schema = True

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_schema = False

    def handle_data(self, data):
        if self.in_schema:
            self.schema.append(json.loads(data))


def validate(directory):
    urls = {locale: BASE + route for locale, (route, _) in ROUTES.items()}
    alternates = {**urls, "x-default": BASE}
    descriptions = set()
    for locale, (route, _) in ROUTES.items():
        file = directory / route / "index.html"
        page = Page(file)
        assert page.tags["html"] == [{"lang": locale}], file
        assert len(page.tags["h1"]) == 1, file
        canonical = [tag["href"] for tag in page.tags["link"] if tag.get("rel") == "canonical"]
        assert canonical == [urls[locale]], file
        found = {tag["hreflang"]: tag["href"] for tag in page.tags["link"] if tag.get("rel") == "alternate"}
        assert found == alternates, file
        assert len([tag for tag in page.tags["link"] if tag.get("rel") == "alternate"]) == len(alternates)
        meta = {tag.get("name", tag.get("property")): tag.get("content") for tag in page.tags["meta"]}
        assert meta["robots"] == "index,follow" and meta["og:url"] == urls[locale], file
        assert meta["og:image"] == meta["twitter:image"] == BASE + SOCIAL, file
        assert meta["twitter:card"] == "summary_large_image" and meta["viewport"], file
        descriptions.add(meta["description"])
        assert len(page.schema) == 1, file
        graph = {node["@type"]: node for node in page.schema[0]["@graph"]}
        assert graph["SoftwareSourceCode"]["codeRepository"] == REPO, file
        assert graph["SoftwareSourceCode"]["license"] == LICENSE_URL, file
        assert {"href": LICENSE_URL, "rel": "license"} in page.tags["a"], file
        assert {"href": UPSTREAM} in page.tags["a"], file
        assert graph["WebPage"]["url"] == urls[locale] and graph["WebPage"]["inLanguage"] == locale, file
        assert graph["WebPage"]["about"]["@id"] == graph["SoftwareSourceCode"]["@id"], file
        for tag in page.tags["a"] + page.tags["link"]:
            resolved = urljoin(urls[locale], tag["href"])
            if not resolved.startswith(BASE):
                continue
            parsed = urlsplit(resolved)
            relative = unquote(parsed.path.removeprefix(urlsplit(BASE).path))
            target = directory / relative
            if target.is_dir():
                target /= "index.html"
            assert target.is_file(), (file, resolved)
            if parsed.fragment:
                target_page = Page(target)
                assert any(attrs.get("id") == parsed.fragment for tags in target_page.tags.values() for attrs in tags)
    assert len(descriptions) == len(urls)
    sitemap = ElementTree.parse(directory / "sitemap.xml")
    assert {loc.text for loc in sitemap.findall(".//{*}loc")} == set(urls.values())
    assert (directory / "assets" / "nac-carplay-fullscreen-social.png").stat().st_size < 1_000_000
    assert {"name": "robots", "content": "noindex"} in Page(directory / "404.html").tags["meta"]
    assert not (directory / "robots.txt").exists()
    print(f"Validated {len(urls)} Pages locales, SEO metadata, sitemap, 404 and local links.")


if __name__ == "__main__":
    validate(Path(sys.argv[1]))
