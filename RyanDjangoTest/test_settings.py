# Ryan Medlin
# 10/19/2024
# This file contains the tests for the runSwT file

from django.test import TestCase, Client

class HealthCheckTest(TestCase):

    # Initialize the test client
    def setUp(self):
        self.client = Client()

    # Test the /health/ endpoint
    def test_health_check(self):
        response = self.client.get('/health/')
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {"status": "healthy"})
    
    # Test a non-existent enpoint to ensure it returns a 404 status code
    def test_non_existent_endpoint(self):
        response = self.client.get('/non-existent/')
        self.asserEqual(response.status_code, 404)

    # Test another valid endpoint
    def test_another_valid_endpoint(self):
        response = self.client.get('/status/')
        self.assertEqual(response.status_code, 200)
        self.assertJSONEqual(response.content, {"status": "ok"})
    
    # Test that a POST request to the /health/ enpoint returns a 405 status code
    def test_health_check_post_method(self):
        response = self.client.post('/health/')
        self.assertEqual(response.status_code, 405)