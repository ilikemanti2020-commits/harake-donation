import os
import unittest
from app import create_app
from extensions import db
from models import User, Donation

class HarakeTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:' # Use in-memory DB for testing
        self.app.config['WTF_CSRF_ENABLED'] = False # Disable CSRF for easier testing

        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_register_login_donate(self):
        # 1. Register
        print("Testing Registration...")
        response = self.client.post('/register', data=dict(
            name='Test User',
            email='test@example.com',
            password='password123'
        ), follow_redirects=True)
        self.assertIn(b'Login', response.data) # Should redirect to login or show login page
        
        # Verify user in DB
        with self.app.app_context():
            user = User.query.filter_by(email='test@example.com').first()
            self.assertIsNotNone(user)
            print("User Registered Successfully.")

        # 2. Login
        print("Testing Login...")
        response = self.client.post('/login', data=dict(
            email='test@example.com',
            password='password123'
        ), follow_redirects=True)
        self.assertIn(b'Logout', response.data) # Should show logout link if logged in
        print("User Logged In Successfully.")

        # 3. Donate
        print("Testing Donation...")
        # First visit donate page
        response = self.client.get('/donate')
        self.assertEqual(response.status_code, 200)

        # Submit price check (donate form submit)
        response = self.client.post('/donate', data=dict(
            flower='Lotus',
            quantity='5'
        ))
        self.assertIn(b'Payment Details', response.data)
        self.assertIn(b'250', response.data) # 5 * 50
        print("Donation Form Submitted Successfully.")

        # 4. Payment
        print("Testing Payment...")
        response = self.client.post('/payment', data=dict(
            flower='Lotus',
            quantity='5',
            amount='250'
        ), follow_redirects=True)
        self.assertIn(b'Donation Successful', response.data)

        # Verify donation in DB
        with self.app.app_context():
            donation = Donation.query.first()
            self.assertIsNotNone(donation)
            self.assertEqual(donation.flower_type, 'Lotus')
            self.assertEqual(donation.amount, 250.0)
            print("Donation Recorded in DB Successfully.")

if __name__ == '__main__':
    unittest.main()
