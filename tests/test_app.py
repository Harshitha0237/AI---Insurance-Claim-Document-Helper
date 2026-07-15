import unittest
from app import create_app
from database.db import db
from models.user import User
from models.history import ChatHistory, Feedback
from models.claim import ClaimRequest
from services.checklist_service import ChecklistService

class ClaimBuddyTestCase(unittest.TestCase):
    def setUp(self):
        """Sets up a test client and in-memory database."""
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.app.config['SECRET_KEY'] = 'testsecretkey'
        
        self.client = self.app.test_client()
        
        # Build tables inside application context
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        """Cleans up the database and pops context."""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_database_creation(self):
        """Verifies database is empty initially."""
        self.assertEqual(User.query.count(), 0)

    def test_user_password_hashing(self):
        """Verifies user model password hashing and check password methods."""
        u = User(name='Test User', email='test@example.com')
        u.set_password('password123')
        db.session.add(u)
        db.session.commit()
        
        user = User.query.filter_by(email='test@example.com').first()
        self.assertIsNotNone(user)
        self.assertTrue(user.check_password('password123'))
        self.assertFalse(user.check_password('wrongpassword'))

    def test_registration_and_login(self):
        """Verifies user signup and login routes redirect and succeed."""
        # 1. Register User
        res_register = self.client.post('/register', data=dict(
            name='John Doe',
            email='john@example.com',
            password='securepassword',
            insurance_provider='Cigna',
            policy_number='POL-4433'
        ), follow_redirects=True)
        self.assertEqual(res_register.status_code, 200)
        self.assertIn(b'Registration successful', res_register.data)
        
        # Verify first registered user is Admin
        user = User.query.filter_by(email='john@example.com').first()
        self.assertEqual(user.role, 'admin')

        # 2. Login User
        res_login = self.client.post('/login', data=dict(
            email='john@example.com',
            password='securepassword'
        ), follow_redirects=True)
        self.assertEqual(res_login.status_code, 200)
        self.assertIn(b'Welcome back, John Doe!', res_login.data)

    def test_checklist_generation(self):
        """Verifies ChecklistService returns valid titles and lists."""
        checklist = ChecklistService.get_checklist('reimbursement')
        self.assertIsNotNone(checklist)
        self.assertEqual(checklist['title'], "Reimbursement Claim Document Checklist")
        self.assertGreater(len(checklist['items']), 0)
        
        # Test PDF generator returns bytes
        pdf_bytes = ChecklistService.generate_pdf('cashless')
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertGreater(len(pdf_bytes), 0)

    def test_claim_request_creation(self):
        """Verifies user claims are logged and stored in DB."""
        u = User(name='Patient X', email='x@example.com')
        u.set_password('pass')
        db.session.add(u)
        db.session.commit()
        
        claim = ClaimRequest(
            claim_id="CLM-001",
            user_id=u.id,
            claim_type="Surgery",
            amount=5000.00,
            status="Pending"
        )
        db.session.add(claim)
        db.session.commit()
        
        logged_claim = ClaimRequest.query.filter_by(claim_id="CLM-001").first()
        self.assertIsNotNone(logged_claim)
        self.assertEqual(logged_claim.amount, 5000.00)
        self.assertEqual(logged_claim.user.name, "Patient X")

if __name__ == '__main__':
    unittest.main()
