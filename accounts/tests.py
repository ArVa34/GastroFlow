from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AccountTests(TestCase):
    def test_signup_rejects_different_passwords(self):
        # Form validation: the two passwords must match, and no account is created
        response = self.client.post(reverse("accounts:signup"), {
            "username": "newowner",
            "first_name": "Nikos",
            "last_name": "Papas",
            "email": "nikos@example.com",
            "password1": "Strong-pass-123",
            "password2": "Different-pass-456",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "didn’t match")
        self.assertFalse(User.objects.filter(username="newowner").exists())

    def test_dashboard_redirects_visitors_to_login(self):
        url = reverse("accounts:dashboard")
        response = self.client.get(url)
        self.assertRedirects(response, f"{reverse('accounts:login')}?next={url}")