"""
CyberRAT— Integration tests for the REST API
Author: Syed Mubashir Ahmed Hashmi (20089221)

Each test class starts a fresh app with an empty in-memory database
(TestingConfig), so tests never touch the real cyberrat.db file.
The Flask test client sends real HTTP-style requests through every layer:
routes -> RBAC middleware -> services -> models -> database.
"""
import unittest

import tests  # noqa: F401  (sets the import path and safe settings)
from app import create_app
from app.extensions import db, limiter

STRONG_PASSWORD = "Secure#Pass2026"
ANSWERS = {"c1": 5, "c2": 5, "c3": 1, "c4": 3, "c5": 1,
           "c6": 3, "c7": 1, "c8": 4, "c9": 5, "c10": 1}

# The test database is seeded with one admin user (from TestingConfig):
class ApiTestCase(unittest.TestCase):
    """Shared helpers: a fresh app and database for every test class."""

    @classmethod
    def setUpClass(cls):
        cls.app = create_app("testing")
        cls.app.config["MAIL_DEBUG_MODE"] = True   # OTP returned in the response, no email
        limiter.enabled = False                    # rate limits are tested separately by design
        cls.client = cls.app.test_client()
        cls.admin_email = cls.app.config["SEED_ADMIN_EMAIL"]
        cls.admin_password = cls.app.config["SEED_ADMIN_PASSWORD"]

    @classmethod
    def tearDownClass(cls):
        with cls.app.app_context():
            db.session.remove()
            db.drop_all()
        limiter.enabled = True

    # ── helpers ──────────────────────────────────────────────
    def signup(self, email, role="analyst", password=STRONG_PASSWORD):
        return self.client.post("/api/auth/signup", json={
            "email": email, "password": password,
            "first_name": "Test", "last_name": "User", "role": role,
        })

    def login(self, email, password=STRONG_PASSWORD):
        """Full two-step login. Returns the Authorization header."""
        step1 = self.client.post("/api/auth/login", json={"email": email, "password": password})
        self.assertEqual(step1.status_code, 200, step1.get_json())
        body = step1.get_json()
        step2 = self.client.post("/api/auth/verify-otp",
                                 json={"user_id": body["user_id"], "otp": body["debug_otp"]})
        self.assertEqual(step2.status_code, 200, step2.get_json())
        return {"Authorization": "Bearer " + step2.get_json()["access_token"]}

    def submit(self, headers, company="Test Cafe Ltd", answers=ANSWERS):
        return self.client.post("/api/assessment/submit", headers=headers, json={
            "company_name": company, "sector": "Retail", "company_size": "Micro", "answers": answers,
        })


class TestHealthAndKeys(ApiTestCase):

    def test_health_check(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_server_public_key_is_p256(self):
        body = self.client.get("/api/crypto/server-key").get_json()
        self.assertIn("BEGIN PUBLIC KEY", body["public_key_pem"])
        self.assertIn("P-256", body["curve"])


class TestAuthentication(ApiTestCase):

    def test_two_step_login_gives_jwt(self):
        headers = self.login(self.admin_email, self.admin_password)
        me = self.client.get("/api/auth/me", headers=headers).get_json()
        self.assertEqual(me["user"]["role"], "admin")

    def test_wrong_password_is_refused(self):
        response = self.client.post("/api/auth/login",
                                    json={"email": self.admin_email, "password": "Wrong#Pass1"})
        self.assertEqual(response.status_code, 401)

    def test_same_message_for_unknown_email_and_wrong_password(self):
        # Prevents attackers from finding out which emails have accounts.
        unknown = self.client.post("/api/auth/login",
                                   json={"email": "nobody@test.ie", "password": "Wrong#Pass1"})
        wrong = self.client.post("/api/auth/login",
                                 json={"email": self.admin_email, "password": "Wrong#Pass1"})
        self.assertEqual(unknown.get_json()["message"], wrong.get_json()["message"])

    def test_wrong_otp_is_refused(self):
        step1 = self.client.post("/api/auth/login",
                                 json={"email": self.admin_email, "password": self.admin_password})
        user_id = step1.get_json()["user_id"]
        real_otp = step1.get_json()["debug_otp"]
        wrong_otp = "000000" if real_otp != "000000" else "111111"
        response = self.client.post("/api/auth/verify-otp", json={"user_id": user_id, "otp": wrong_otp})
        self.assertEqual(response.status_code, 401)

    def test_otp_can_only_be_used_once(self):
        step1 = self.client.post("/api/auth/login",
                                 json={"email": self.admin_email, "password": self.admin_password}).get_json()
        payload = {"user_id": step1["user_id"], "otp": step1["debug_otp"]}
        first = self.client.post("/api/auth/verify-otp", json=payload)
        second = self.client.post("/api/auth/verify-otp", json=payload)
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 401)

    def test_protected_route_needs_token(self):
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    def test_weak_password_is_rejected(self):
        response = self.signup("weak@test.ie", password="password")
        self.assertIn(response.status_code, (400, 422))

    def test_nobody_can_sign_up_as_admin(self):
        self.assertEqual(self.signup("hacker@test.ie", role="admin").status_code, 403)

    def test_account_locks_after_five_wrong_passwords(self):
        self.signup("lockme@test.ie")
        for _ in range(5):
            self.client.post("/api/auth/login", json={"email": "lockme@test.ie", "password": "Wrong#Pass1"})
        # Even the correct password is now refused with 423 Locked (30-minute lock).
        response = self.client.post("/api/auth/login",
                                    json={"email": "lockme@test.ie", "password": STRONG_PASSWORD})
        self.assertEqual(response.status_code, 423)


class TestRoleBasedAccess(ApiTestCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls().signup("viewer@test.ie", role="viewer")
        cls().signup("analyst@test.ie", role="analyst")

    def test_viewer_cannot_submit_assessment(self):
        headers = self.login("viewer@test.ie")
        self.assertEqual(self.submit(headers).status_code, 403)

    def test_viewer_cannot_see_admin_stats(self):
        headers = self.login("viewer@test.ie")
        self.assertEqual(self.client.get("/api/results/stats", headers=headers).status_code, 403)

    def test_analyst_can_submit_but_not_manage_users(self):
        headers = self.login("analyst@test.ie")
        self.assertEqual(self.submit(headers).status_code, 201)
        self.assertEqual(self.client.get("/api/auth/users", headers=headers).status_code, 403)

    def test_users_only_see_their_own_assessments(self):
        analyst = self.login("analyst@test.ie")
        self.submit(analyst, company="Analyst Only Ltd")
        viewer = self.login("viewer@test.ie")
        body = self.client.get("/api/assessment/list", headers=viewer).get_json()
        names = [a["company_name"] for a in body.get("assessments", [])]
        self.assertNotIn("Analyst Only Ltd", names)


class TestAssessmentFlow(ApiTestCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        test = cls()
        cls.headers = test.login(cls.admin_email, cls.admin_password)
        cls.result = test.submit(cls.headers).get_json()
        cls.assessment_id = cls.result["assessment"]["id"]

    def test_score_and_risk_level(self):
        scoring = self.result["scoring"]
        self.assertEqual(scoring["overall_score"], 5.11)
        self.assertEqual(scoring["risk_level"], "High")
        self.assertEqual(scoring["domain_scores"]["detect"], 5.0)

    def test_result_has_recommendations(self):
        response = self.client.get(f"/api/results/{self.assessment_id}", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertGreater(len(response.get_json()["assessment"]["recommendations_list"]), 0)

    def test_answers_are_stored_encrypted_and_can_be_decrypted(self):
        from app.models.assessment import Assessment
        from app.services.crypto import decrypt_stored_answers
        with self.app.app_context():
            row = db.session.get(Assessment, self.assessment_id)
            self.assertNotIn('"c1"', row.encrypted_answers)    # not plain JSON in the database
            self.assertEqual(decrypt_stored_answers(row), ANSWERS)

    def test_pdf_report_export(self):
        response = self.client.get(f"/api/export/assessment/{self.assessment_id}/pdf", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data.startswith(b"%PDF"))

    def test_admin_dashboard_stats(self):
        body = self.client.get("/api/results/stats", headers=self.headers).get_json()
        self.assertGreaterEqual(body["total"], 1)


class TestAuditLog(ApiTestCase):

    def test_login_events_are_logged(self):
        headers = self.login(self.admin_email, self.admin_password)
        logs = self.client.get("/api/results/audit?limit=50", headers=headers).get_json()["logs"]
        actions = {log["action"] for log in logs}
        self.assertIn("LOGIN_SUCCESS", actions)

    def test_audit_log_is_kept_after_user_is_deleted(self):
        from app.models.audit_log import AuditLog
        from app.models.user import User
        self.signup("leaver@test.ie")
        self.login("leaver@test.ie")
        with self.app.app_context():
            before = AuditLog.query.filter_by(user_email="leaver@test.ie").count()
            user_id = User.query.filter_by(email="leaver@test.ie").first().id
        admin = self.login(self.admin_email, self.admin_password)
        self.assertEqual(self.client.delete(f"/api/auth/users/{user_id}", headers=admin).status_code, 200)
        with self.app.app_context():
            after = AuditLog.query.filter_by(user_email="leaver@test.ie").count()
        self.assertGreater(before, 0)
        self.assertGreaterEqual(after, before)


if __name__ == "__main__":
    unittest.main()
