"""Render and check the Atelier routes without external services."""

import argparse
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://rangement-atelier.fr"
NAVIGATION = {
    "/equipements/": "Équipements",
    "/servantes-atelier/": "Servantes",
    "/coffres-outils/": "Coffres et caisses",
    "/etablis-atelier/": "Établis",
    "/rangement-mural/": "Rangement mural",
    "/armoires-atelier/": "Armoires",
    "/organisation-tiroirs/": "Organisation des tiroirs",
    "/guides/": "Guides",
    "/methodologie/": "Méthodologie",
}
SECTIONS = ("home", "hub", "comparison", "guide", "trust")


def link(route, label, current):
    active = ' aria-current="page"' if route == current else ""
    return f'<a href="{escape(route, quote=True)}"{active}>{escape(label)}</a>'


def indexable_routes():
    return set(json.loads((ROOT / "indexable-routes.json").read_text(encoding="utf-8")))


def robots_for(route, approved):
    return "index,follow" if route in approved else "noindex,follow"


def render_sitemap(approved):
    urls = "\n".join(f"  <url><loc>{escape(ORIGIN + route)}</loc></url>" for route in sorted(approved))
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>
"""


def render(route, page, pages, approved):
    title = escape(page["title"])
    description = escape(page["summary"], quote=True)
    canonical = escape(f"{ORIGIN}{route}", quote=True)
    nav = "\n      ".join(link(url, label, route) for url, label in NAVIGATION.items() if url in pages)
    related = ""
    if page["links"]:
        links = "\n        ".join(
            f'<li>{link(url, pages[url]["title"], route)}</li>' for url in page["links"]
        )
        related = f"""
    <section aria-labelledby="related">
      <h2 id="related">À consulter</h2>
      <ul>
        {links}
      </ul>
    </section>"""
    intro = f'<p class="intro">{description}</p>'
    main_class = ' class="home-page"' if route == "/" else ""
    if "article" in page:
        source = ROOT / ".content" / "pages" / f'{page["article"]}.html'
        article = source.read_text(encoding="utf-8").strip()
        if route == "/":
            intro = f"{intro}\n{article}"
        else:
            intro = f'<article class="content-main">\n    {intro}\n{article}\n    </article>'
    return f"""<!doctype html>
<html lang="fr-FR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{description}">
  <meta name="robots" content="{robots_for(route, approved)}">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="fr-FR" href="{canonical}">
  <link rel="stylesheet" href="/atelier.css">
  <title>{title}{' | Rangement Atelier' if route != '/' else ''}</title>
</head>
<body>
  <a class="skip" href="#contenu">Aller au contenu</a>
  <header>
    <a class="wordmark" href="/">Rangement Atelier</a>
    <nav aria-label="Navigation principale">
      {nav}
    </nav>
  </header>
  <main id="contenu"{main_class}>
    <h1>{title}</h1>
    {intro}{related}
  </main>
  <footer>
    {link("/methodologie/", "Méthodologie", route)}
    {link("/transparence-affiliation/", "Transparence affiliation", route)}
  </footer>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--section", choices=SECTIONS)
    parser.add_argument("--list-routes", action="store_true")
    args = parser.parse_args()
    pages = json.loads((ROOT / "atelier-pages.json").read_text(encoding="utf-8"))

    for route, page in pages.items():
        parts = route.strip("/").split("/")
        if not route.startswith("/") or not route.endswith("/") or (
            route != "/" and any(not part or not part.replace("-", "").isalnum() for part in parts)
        ):
            parser.error(f"Invalid route: {route}")
        unknown = set(page["links"]) - pages.keys()
        if unknown:
            parser.error(f"{route} links to unknown routes: {sorted(unknown)}")

    selected = {
        route: page for route, page in pages.items()
        if args.section is None or page["section"] == args.section
    }
    if args.list_routes:
        print("\n".join(selected))
        return

    approved = indexable_routes()
    if unknown := approved - pages.keys():
        parser.error(f"Unknown indexable routes: {sorted(unknown)}")

    if args.section is None:
        sitemap = ROOT / "sitemap.xml"
        expected = render_sitemap(approved)
        if args.check:
            if not sitemap.is_file() or sitemap.read_text(encoding="utf-8") != expected:
                parser.exit(1, "Sitemap out of date. Run python scripts/build_atelier.py.\n")
        else:
            sitemap.write_text(expected, encoding="utf-8")

    stale = []
    for route, page in selected.items():
        filename = ROOT / route.strip("/") / "index.html"
        expected = render(route, page, pages, approved)
        if args.check:
            if not filename.is_file() or filename.read_text(encoding="utf-8") != expected:
                stale.append(route)
        else:
            filename.parent.mkdir(parents=True, exist_ok=True)
            filename.write_text(expected, encoding="utf-8")
    if stale:
        parser.exit(1, f"Stale pages: {', '.join(stale)}. Run python scripts/build_atelier.py.\n")
    print(f"{len(selected)} pages {'checked' if args.check else 'rendered'}")


if __name__ == "__main__":
    main()
