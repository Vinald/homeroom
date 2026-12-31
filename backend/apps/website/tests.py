from django.core.cache import cache
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import ContactMessage


class PublicContactThrottleTests(APITestCase):
    def setUp(self):
        cache.clear()

    def test_contact_form_is_throttled_per_client(self):
        url = reverse("public-contact")
        payload = {"name": "Visitor", "email": "visitor@example.com", "message": "Hello"}
        for _ in range(5):
            self.assertEqual(self.client.post(url, payload).status_code, 204)
        self.assertEqual(self.client.post(url, payload).status_code, 429)
        self.assertEqual(ContactMessage.objects.count(), 5)
