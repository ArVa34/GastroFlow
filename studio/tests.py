from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class StudioAccessTests(TestCase):
    def test_customer_without_template_gets_403(self):
        User.objects.create_user("customer", password="Demo-pass-123")
        self.client.login(username="customer", password="Demo-pass-123")
        response = self.client.get(reverse("studio:index"))
        self.assertEqual(response.status_code, 403)