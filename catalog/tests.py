from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Item, Rating


class CatalogTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name="Table stands")
        self.item = Item.objects.create(
            category=category,
            name="Oak Wood Table Stand",
            description="Solid oak block with a slot for an A6 card",
            price=Decimal("16.90"),
            image="items/test.webp",
        )

    def test_search_finds_words_in_the_description(self):
        # The brief's search: name OR one more field (the description)
        response = self.client.get(reverse("catalog:item_list"), {"q": "solid oak"})
        self.assertContains(response, "Oak Wood Table Stand")
        response = self.client.get(reverse("catalog:item_list"), {"q": "sticker"})
        self.assertNotContains(response, "Oak Wood Table Stand")

    def test_rating_endpoint_returns_json_and_updates_the_same_rating(self):
        User.objects.create_user("rater", password="Demo-pass-123")
        self.client.login(username="rater", password="Demo-pass-123")
        url = reverse("catalog:rate_item", args=[self.item.pk])

        response = self.client.post(url, {"stars": 4}, HTTP_ACCEPT="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["average"], "4.0")

        # Rating again changes the existing rating instead of adding a second one
        response = self.client.post(url, {"stars": 2}, HTTP_ACCEPT="application/json")
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(Rating.objects.get().stars, 2)

    def test_rating_needs_login(self):
        url = reverse("catalog:rate_item", args=[self.item.pk])
        response = self.client.post(url, {"stars": 5}, HTTP_ACCEPT="application/json")
        self.assertEqual(response.status_code, 401)