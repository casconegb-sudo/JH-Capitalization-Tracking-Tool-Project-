from django.test import TestCase, Client
from django.urls import reverse

class HealthCheckTest(TestCase):

    # Initialize the test client
    def setUp(self):
        self.client = Client()

    # Test the /health/ endpoint
    def test_health_check(self):
        response = self.client.get(reverse('health_check'))
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {"status": "healthy"})