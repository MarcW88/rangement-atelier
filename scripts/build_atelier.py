"""Render and check the Atelier routes without external services."""

import argparse
import json
import re
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://rangement-atelier.fr"
EQUIPMENT = {
    "/servantes-atelier/": "Servantes d’atelier",
    "/coffres-outils/": "Coffres et caisses",
    "/etablis-atelier/": "Établis d’atelier",
    "/rangement-mural/": "Rangement mural",
    "/armoires-atelier/": "Armoires d’atelier",
    "/organisation-tiroirs/": "Organisation des tiroirs",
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


def navigation(route, pages):
    families = "".join(
        f"<li>{link(url, label, route)}</li>"
        for url, label in EQUIPMENT.items() if url in pages
    )
    return f"""<details class="nav-item equipment-menu">
        <summary class="nav-link">Équipements</summary>
        <ul class="dropdown"><li>{link("/equipements/", "Tous les équipements", route)}</li>{families}</ul>
      </details>
      {link("/guides/", "Guides", route)}
      {link("/methodologie/", "Méthodologie", route)}"""


def breadcrumbs(route, pages):
    if route == "/":
        return ""
    trail = [("/", "Accueil")]
    family = "/" + route.strip("/").split("/")[0] + "/"
    if family in EQUIPMENT:
        trail.append(("/equipements/", "Équipements"))
        if route != family:
            trail.append((family, EQUIPMENT[family]))
    elif family == "/guides/" and family != route:
        trail.append((family, "Guides"))
    parents = "".join(f"<li>{link(url, label, route)}</li>" for url, label in trail if url in pages)
    return f"""<nav class="breadcrumbs" aria-label="Fil d’Ariane">
      <ol>{parents}<li aria-current="page">{escape(pages[route]["title"])}</li></ol>
    </nav>"""


def directory(route, pages):
    if route == "/equipements/":
        children = [url for url in EQUIPMENT if url in pages]
    else:
        children = [
            url for url in pages
            if url.startswith(route) and url != route
            and url.strip("/").count("/") == route.strip("/").count("/") + 1
        ]
    if not children:
        return ""
    entries = "".join(
        f'<li>{link(url, pages[url]["title"], route)}'
        f'<p>{escape(pages[url]["summary"])}</p></li>'
        for url in children
    )
    return f"""<nav class="hub-directory" aria-label="Pages de la rubrique">
      <ul>{entries}</ul>
    </nav>"""


def contents(article):
    headings = re.findall(r'<h2\b[^>]*\bid="([^"]+)"[^>]*>(.*?)</h2>', article, re.DOTALL)
    if len(headings) < 2:
        return ""
    items = "".join(
        f'<li><a href="#{escape(anchor, quote=True)}">{escape(unescape(re.sub(r"<[^>]+>", "", label)).strip())}</a></li>'
        for anchor, label in headings
    )
    return f"""<nav class="comparison-toc" aria-label="Sur cette page">
      <p class="sidebar-box-head">Sur cette page</p><ol class="toc-list sidebar-box-body">{items}</ol>
    </nav>"""


def render(route, page, pages, approved):
    title = escape(page["title"])
    description = escape(page["summary"], quote=True)
    canonical = escape(f"{ORIGIN}{route}", quote=True)
    nav = navigation(route, pages)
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
    section = page["section"]
    intro = f'<p class="intro">{description}</p>'
    article = ""
    if "article" in page:
        source = ROOT / ".content" / "pages" / f'{page["article"]}.html'
        article = source.read_text(encoding="utf-8").strip()
    if section == "home":
        actions, _, rest = article.partition("\n</div>")
        if actions.startswith('<div class="home-hero-actions">') and rest:
            intro += f"\n{actions}\n</div>"
            article = rest.strip()
        body = article
    elif section == "comparison":
        heading_number = 0

        def add_heading_anchor(match):
            nonlocal heading_number
            heading_number += 1
            attributes = match[1]
            if re.search(r'\sid=', attributes):
                return match[0]
            return f'<h2{attributes} id="comparaison-section-{heading_number}">'

        article = re.sub(r'<h2\b([^>]*)>', add_heading_anchor, article)
        body = f'<div class="content-layout">{contents(article)}<article class="content-main">{article}</article></div>'
    elif section == "hub":
        body = f'{directory(route, pages)}<article class="content-main">{article}</article>'
    else:
        body = f'<article class="content-main">{article}</article>'
    trail = breadcrumbs(route, pages)
    hero = f'<div class="page-hero"><div class="container">{trail}<h1>{title}</h1>{intro}</div></div>'
    if section == "home":
        hero = f"""<div class="hero home-hero"><div class="container">
          <div class="hero-inner home-hero-grid">
            <div class="home-hero-copy"><h1 class="hero-title">{title}</h1>{intro}</div>
            <figure class="home-hero-visual"><img src="/assets/atelier-hero.webp" width="1200" height="800" alt="Établi, outils suspendus et servante à tiroirs dans un garage"></figure>
          </div>
        </div></div>"""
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
  <header class="site-header">
    <div class="header-inner">
      <a class="wordmark site-logo" href="/">Rangement Atelier</a>
      <nav aria-label="Navigation principale">
        {nav}
      </nav>
    </div>
  </header>
  <main id="contenu" class="{section}-page">
    {hero}
    <div class="container page-body">{body}{related}</div>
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
