"""Render and check the Atelier routes without external services."""

import argparse
import json
import re
from html import escape, unescape
from pathlib import Path
from string import Template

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
SECTIONS = ("home", "hub", "comparison", "usage", "guide", "trust", "blog", "brand", "model", "shop")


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
    equipment = [("/equipements/", "Tous les équipements"), *EQUIPMENT.items()]
    guides = [("/guides/", "Tous les guides")] + [
        (url, page["title"]) for url, page in pages.items() if page["section"] == "guide"
    ]
    groups = []
    for name, entries in (("Équipements", equipment), ("Guides pratiques", guides)):
        items = "".join(
            f'<li>{link(url, label, route)}</li>' for url, label in entries if url in pages
        )
        groups.append(f"""<li class="nav-item">
          <details class="nav-group">
            <summary class="nav-link">{name}</summary>
            <ul class="dropdown">{items}</ul>
          </details>
        </li>""")
    groups.insert(1, f'<li class="nav-item">{link("/comparatifs/", "Comparatifs", route)}</li>')
    groups.insert(2, f'<li class="nav-item">{link("/usages/", "Par usage", route)}</li>')
    groups.insert(3, f'<li class="nav-item">{link("/marques/", "Marques", route)}</li>')
    groups.insert(4, f'<li class="nav-item">{link("/modeles/", "Modèles", route)}</li>')
    groups.append(f'<li class="nav-item">{link("/#periodes", "Temps forts", route)}</li>')
    return "\n".join(groups)


def footer_columns(route, pages):
    columns = (
        ("Équipements", EQUIPMENT.items()),
        ("Guides et périodes", (("/comparatifs/", "Comparatifs"), ("/usages/", "Par usage"), ("/marques/", "Marques"), ("/modeles/", "Modèles"), ("/guides/", "Guides pratiques"), ("/#periodes", "Temps forts"))),
        ("Le site", (("/methodologie/", "Méthodologie"), ("/transparence-affiliation/", "Transparence affiliation"))),
    )
    return "".join(
        f'<div class="footer-col"><h4>{title}</h4>' + "".join(
            link(url, label, route) for url, label in entries if url in pages or url.startswith("/#")
        ) + "</div>"
        for title, entries in columns
    )


def breadcrumbs(route, pages):
    if route == "/":
        return ""
    trail = [("/", "Accueil")]
    family = "/" + route.strip("/").split("/")[0] + "/"
    if family in EQUIPMENT:
        trail.append(("/equipements/", "Équipements"))
        if route != family:
            trail.append((family, EQUIPMENT[family]))
    elif family in {"/guides/", "/comparatifs/", "/usages/", "/marques/", "/modeles/"} and family != route:
        trail.append((family, pages[family]["title"]))
    parents = "".join(f"<li>{link(url, label, route)}</li>" for url, label in trail if url in pages)
    return f"""<nav class="breadcrumbs" aria-label="Fil d’Ariane">
      <ol class="page-breadcrumb">{parents}<li aria-current="page">{escape(pages[route]["title"])}</li></ol>
    </nav>"""


def directory_links(children, pages):
    return "".join(
        f'<a class="hub-link" href="{escape(url, quote=True)}">'
        f'<span>{escape(pages[url]["title"])}</span><span class="hub-link-arrow" aria-hidden="true">→</span></a>'
        for url in children
    )


def directory(route, pages):
    if route == "/comparatifs/":
        groups = []
        comparisons = [url for url, page in pages.items() if page["section"] == "comparison"]
        for prefix, label in [*EQUIPMENT.items(), ("/comparatifs/", "Face-à-face entre modèles")]:
            children = [url for url in comparisons if url.startswith(prefix)]
            if children:
                groups.append(f'<section class="comparison-family"><h2>{escape(label)}</h2>'
                              f'<div class="hub-grid">{directory_links(children, pages)}</div></section>')
        entries = "\n".join(groups)
    else:
        if route == "/equipements/":
            children = [url for url in EQUIPMENT if url in pages]
        else:
            children = [
                url for url in pages
                if url.startswith(route) and url != route
                and url.strip("/").count("/") == route.strip("/").count("/") + 1
            ]
        entries = f'<div class="hub-grid">{directory_links(children, pages)}</div>' if children else ""
    if not entries:
        return ""
    return f"""<nav class="hub-directory" aria-label="Pages de la rubrique">
      {entries}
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
      <h4>Sur cette page</h4><ol class="toc-list">{items}</ol>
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
    intro = f'<p class="intro lead">{description}</p>'
    if page.get("reviewed_on"):
        reviewed_on = escape(page["reviewed_on"])
        intro += f'<p class="page-meta">Vérifié le <time datetime="{reviewed_on}">{reviewed_on}</time></p>'
    article = ""
    if "article" in page:
        source = ROOT / ".content" / "pages" / f'{page["article"]}.html'
        article = source.read_text(encoding="utf-8").strip()
    if section == "home":
        actions, _, rest = article.partition("\n</div>")
        if actions.startswith('<div class="hero-actions home-hero-actions">') and rest:
            intro += f"\n{actions}\n</div>"
            article = rest.strip()
        body = article
    elif section in {"comparison", "usage", "guide", "blog", "brand", "model"}:
        heading_number = 0

        def add_heading_anchor(match):
            nonlocal heading_number
            heading_number += 1
            attributes = match[1]
            if re.search(r'\sid=', attributes):
                return match[0]
            return f'<h2{attributes} id="comparaison-section-{heading_number}">'

        article = re.sub(r'<h2\b([^>]*)>', add_heading_anchor, article)
        toc = contents(article)
        sidebar = f'<aside class="content-sidebar"><div class="sidebar-box sidebar-toc">{toc}</div></aside>' if toc else ""
        body = f'<div class="content-layout"><article class="content-main">{article}</article>{sidebar}</div>'
    elif section in {"hub", "shop"}:
        body = f'{directory(route, pages)}<article class="content-main">{article}</article>'
    else:
        body = f'<article class="content-main">{article}</article>'
    trail = breadcrumbs(route, pages)
    hero = f'<div class="container">{trail}</div><section class="page-hero"><div class="container"><h1>{title}</h1>{intro}</div></section>'
    if section == "home":
        hero = f"""<section class="hero"><div class="container">
          <div class="hero-inner">
            <div class="hero-content"><h1 class="hero-title">{title}</h1>{intro}</div>
            <div class="hero-visual"><figure class="editorial-media"><img src="/assets/atelier-hero.webp" width="1200" height="800" alt="Établi, outils suspendus et servante à tiroirs dans un garage"></figure></div>
          </div>
        </div></section>"""
    template = Template((ROOT / "templates" / "page.html").read_text(encoding="utf-8"))
    if section == "home":
        body = f"{body}{related}"
    else:
        body = f'<section class="section page-body"><div class="container">{body}{related}</div></section>'
    return template.substitute(
        title=title if route == "/" else f"{title} | Rangement Atelier",
        description=description, canonical=canonical, robots=robots_for(route, approved),
        navigation=nav, section=section, hero=hero, body=body,
        footer=footer_columns(route, pages),
    )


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
