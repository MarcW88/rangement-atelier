"""Keep the same site menu across the generated page types."""
import json
import re
import unittest
from urllib.parse import urlsplit

from scripts.build_atelier import ROOT


class SiteNavigationTest(unittest.TestCase):
    def test_menu_is_consistent_and_all_destinations_exist(self):
        pages = json.loads((ROOT / "atelier-pages.json").read_text(encoding="utf-8"))
        menus = set()
        for route in pages:
            with self.subTest(route=route):
                html = (ROOT / route.strip("/") / "index.html").read_text(encoding="utf-8")
                menus_on_page = re.findall(r'<nav aria-label="Navigation principale">(.*?)</nav>', html, re.S)
                self.assertEqual(len(menus_on_page), 1)
                menu = menus_on_page[0]
                menus.add(menu.replace(' aria-current="page"', ''))
                for href in re.findall(r'href="([^"]+)"', menu):
                    destination = urlsplit(href)
                    self.assertIn(destination.path, pages)
                    if destination.fragment:
                        target = ROOT / destination.path.strip("/") / "index.html"
                        self.assertIn(f'id="{destination.fragment}"', target.read_text(encoding="utf-8"))
        self.assertEqual(len(menus), 1)

    def test_detail_page_types_use_the_same_article_structure(self):
        from scripts.build_atelier import render

        pages = json.loads((ROOT / "atelier-pages.json").read_text(encoding="utf-8"))
        route = "/servantes-atelier/compactes/"
        for section in ("comparison", "guide", "blog", "brand", "model"):
            with self.subTest(section=section):
                html = render(route, {**pages[route], "section": section}, pages, set())
                self.assertIn('<section class="page-hero">', html)
                self.assertIn('<div class="content-layout">', html)
                self.assertIn('<article class="content-main">', html)
                self.assertIn('<aside class="content-sidebar">', html)
                self.assertIn('content="noindex,follow"', html)
