from django.core.management import call_command
from django.test import TestCase

from products.models import Category, Product


class SeedProductsCommandTests(TestCase):
    def test_seed_products_creates_catalog_and_is_idempotent(self):
        call_command("seed_products", verbosity=0)

        self.assertEqual(Category.objects.count(), 6)
        self.assertEqual(Product.objects.count(), 50)
        self.assertTrue(Product.objects.filter(slug="classic-leather-journal").exists())

        call_command("seed_products", verbosity=0)

        self.assertEqual(Category.objects.count(), 6)
        self.assertEqual(Product.objects.count(), 50)
