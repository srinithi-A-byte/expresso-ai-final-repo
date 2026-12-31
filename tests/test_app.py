import os
import tempfile
import unittest
from unittest.mock import patch
from app import create_app
from app.company import COMPANY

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

    def test_company_details(self):
        for path in ['/', '/investors', '/privacy', '/terms']:
            page = self.client.get(path).get_data(as_text=True)
            for key in ['name', 'address', 'cin', 'contact_person', 'email']:
                self.assertIn(COMPANY[key], page, f'{key} missing on {path}')
            self.assertIn(f'href="mailto:{COMPANY["email"]}"', page)
            for gone in ['98841', 'wa.me', 'GST', 'Chennai, India', '<dt>Phone</dt>']:
                self.assertNotIn(gone, page, f'{gone} on {path}')

    def test_phone_appears_when_set(self):
        with patch.dict(COMPANY, {'phone': '+91 90000 00000'}):
            page = self.client.get('/').get_data(as_text=True)
        self.assertIn('href="tel:+919000000000"', page)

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
