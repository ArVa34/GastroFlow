from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AnalyticsTests(TestCase):
    def test_json_endpoint_for_staff(self):
        User.objects.create_user("staff", password="Demo-pass-123", is_staff=True)
        self.client.login(username="staff", password="Demo-pass-123")
        response = self.client.get(reverse("analytics:data"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # The four widgets and the headline numbers are all in the JSON
        for key in ["kpis", "revenue_by_day", "best_sellers", "top_rated", "views_by_category"]:
            self.assertIn(key, data)
        # Default range: the last 30 days, one point per day
        self.assertEqual(len(data["revenue_by_day"]["labels"]), 30)

    def test_json_endpoint_is_staff_only(self):
        User.objects.create_user("customer", password="Demo-pass-123")
        self.client.login(username="customer", password="Demo-pass-123")
        response = self.client.get(reverse("analytics:data"))
        self.assertEqual(response.status_code, 403)