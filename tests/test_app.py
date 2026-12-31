import os
import tempfile
import unittest
from app import create_app

class EspressoSiteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ['DATABASE_PATH'] = os.path.join(self.tmp.name, 'test.db')
        os.environ['SECRET_KEY'] = 'test-secret-key'
        os.environ['ADMIN_USERNAME'] = 'testadmin'
        os.environ['ADMIN_PASSWORD'] = 'test-password'
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_home_and_legal_pages(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/investors').status_code, 200)
        self.assertEqual(self.client.get('/privacy').status_code, 200)
        self.assertEqual(self.client.get('/terms').status_code, 200)

    def test_enquiry_validation_and_storage(self):
        bad = self.client.post('/api/enquiries', json={'name':'A','email':'bad','service':'Film','message':'short'})
        self.assertEqual(bad.status_code, 400)
        good = self.client.post('/api/enquiries', json={'name':'Test User','email':'test@example.com','service':'Film & VFX project','message':'A detailed project enquiry.'})
        self.assertEqual(good.status_code, 201)
        self.assertTrue(good.get_json()['ok'])

    def test_admin_auth_and_dashboard(self):
        self.assertEqual(self.client.get('/admin').status_code, 302)
        self.client.post('/api/enquiries', json={'name':'Test User','email':'test@example.com','service':'Film','message':'A detailed project enquiry.'})
        self.client.post('/admin/login', data={'username':'testadmin','password':'test-password'})
        response = self.client.get('/admin')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Test User', response.data)
        self.assertEqual(self.client.get('/admin/export.csv').status_code, 200)

if __name__ == '__main__': unittest.main()
