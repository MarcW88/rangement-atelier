"""Keep public provenance distinct from verified image authorization."""
import copy
import unittest
from scripts.validate_product_registry import validate_registry

class ProductImageProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.registry = {"products": {"example-product": {
            "name": "Produit de test",
            "internal_url": "/exemple/",
            "image": {
                "url": "/assets/test.webp",
                "source_type": "MANUFACTURER_PUBLIC",
                "source_page": "https://example.com/product",
                "original_url": "https://example.com/image.webp",
                "attribution": "Fabricant de test",
                "rights_basis": "Source publique",
                "rights_checked": False,
                "rights_status": "not_verified_owner_requested_use",
            },
            "amazon": {},
            "specs": ["Dimension de test"],
            "best_for": "Cas de test",
        }}}
        self.affiliate = {"amazon_fr": {
            "tracking_id": "example-21",
            "base_url": "https://www.amazon.fr",
        }}

    def test_public_source_can_be_recorded_without_claiming_authorization(self):
        validate_registry(self.registry, self.affiliate)
        image = self.registry['products']['example-product']['image']
        self.assertFalse(image['rights_checked'])
        self.assertEqual(image['source_type'], 'MANUFACTURER_PUBLIC')

    def test_public_source_requires_provenance(self):
        for field in ('source_page', 'original_url', 'attribution', 'rights_basis'):
            registry = copy.deepcopy(self.registry)
            registry['products']['example-product']['image'].pop(field)
            with self.subTest(field=field), self.assertRaises(SystemExit):
                validate_registry(registry, self.affiliate)

    def test_unverified_source_cannot_claim_verified_rights(self):
        image = self.registry['products']['example-product']['image']
        image['rights_checked'] = True
        with self.assertRaises(SystemExit):
            validate_registry(self.registry, self.affiliate)

    def test_authorized_source_still_requires_checked_rights(self):
        image = self.registry['products']['example-product']['image']
        image['source_type'] = 'MANUFACTURER_AUTHORIZED'
        with self.assertRaises(SystemExit):
            validate_registry(self.registry, self.affiliate)
