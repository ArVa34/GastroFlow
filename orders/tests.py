from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from accounts.roles import STUDIO_GROUP
from catalog.models import Category, Item

from .models import Order


class OrderTests(TestCase):
    def setUp(self):
        # setUp runs before every test: a fresh user and a menu template to buy
        self.owner = User.objects.create_user("owner1", password="Demo-pass-123")
        category = Category.objects.create(name="Menu templates")
        self.template = Item.objects.create(
            category=category,
            name="Beach Bar Menu Template",
            description="Sea-blue menu design",
            price=Decimal("59.00"),
            image="items/test.webp",
            is_digital=True,
            theme="beach-bar",
        )

    def test_buying_a_template_creates_order_and_unlocks_studio(self):
        self.client.login(username="owner1", password="Demo-pass-123")
        self.client.post(reverse("orders:cart_add", args=[self.template.pk]))
        response = self.client.post(reverse("orders:checkout"), {
            "business_name": "Aqua Beach Bar",
            "phone": "2100000000",
        })
        order = Order.objects.get(user=self.owner)
        self.assertRedirects(response, reverse("orders:order_detail", args=[order.pk]))
        self.assertEqual(order.total, Decimal("59.00"))
        self.assertEqual(order.lines.count(), 1)
        self.assertTrue(self.owner.groups.filter(name=STUDIO_GROUP).exists())

    def test_other_customers_order_gives_404(self):
        # Orders are filtered by their owner, so another user's order number gives 404
        order = Order.objects.create(user=self.owner, business_name="Aqua", phone="1", total=Decimal("59.00"))
        User.objects.create_user("other", password="Demo-pass-123")
        self.client.login(username="other", password="Demo-pass-123")
        response = self.client.get(reverse("orders:order_detail", args=[order.pk]))
        self.assertEqual(response.status_code, 404)