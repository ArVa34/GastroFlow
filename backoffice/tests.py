from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class BackofficeAccessTests(TestCase):
    def test_customer_gets_403(self):
        # A logged-in user who is not staff must not open the back-office, even by typing the URL
        User.objects.create_user("customer", password="Demo-pass-123")
        self.client.login(username="customer", password="Demo-pass-123")
        response = self.client.get(reverse("backoffice:item_list"))
        self.assertEqual(response.status_code, 403)

    def test_staff_can_open_backoffice(self):
        User.objects.create_user("staff", password="Demo-pass-123", is_staff=True)
        self.client.login(username="staff", password="Demo-pass-123")
        response = self.client.get(reverse("backoffice:item_list"))
        self.assertEqual(response.status_code, 200)