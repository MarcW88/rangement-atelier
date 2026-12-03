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
