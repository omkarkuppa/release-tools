import unittest
import os
from Tools.Common.Email import CreateDraftEmail

class TestCreateDraftEmail(unittest.TestCase):
    def setUp(self):
        self.to_email = "user@example.com"
        self.subject = "Test Subject"
        self.html_body = "<html><body>Hello <a href='https://example.com'>link</a></body></html>"
        self.output_path = "test_draft_email.eml"

    def tearDown(self):
        if os.path.exists(self.output_path):
            os.remove(self.output_path)

    def test_create_draft_email_creates_file(self):
        CreateDraftEmail(self.to_email, self.subject, self.html_body, self.output_path)
        self.assertTrue(os.path.exists(self.output_path))

    def test_email_content(self):
        CreateDraftEmail(self.to_email, self.subject, self.html_body, self.output_path)
        with open(self.output_path, 'r') as f:
            content = f.read()
            self.assertIn(self.subject, content)
            self.assertIn(self.to_email, content)
            self.assertIn("X-Unsent: 1", content)
            self.assertIn("Content-Type: text/html", content)
            self.assertIn("https://example.com", content)

if __name__ == '__main__':  # pragma: no cover
    unittest.main()