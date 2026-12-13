from django.test import TestCase
from django.urls import reverse

from .models import ContactMessage


class ContactTests(TestCase):
    def test_valid_message_is_saved(self):
        response = self.client.post(reverse("core:contact"), {
            "name": "Maria",
            "email": "maria@example.com",
            "subject": "templates",
            "message": "Can I use the Beach Bar template in two languages?",
        })
        self.assertRedirects(response, reverse("core:contact"))
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_invalid_email_and_short_message_are_rejected(self):
        response = self.client.post(reverse("core:contact"), {
            "name": "Maria",
            "email": "not-an-email",
            "subject": "general",
            "message": "Hi",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter a valid email address.")
        self.assertContains(response, "Please write at least 10 characters.")
        self.assertEqual(ContactMessage.objects.count(), 0)