import json
import os
import sys
import unittest
from decimal import Decimal
from unittest.mock import patch
os.environ.setdefault("TABLE_NAME", "test-resume")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import app
class FakeTable:
    def query(self, **kwargs):
        return {"Items": [{"PK":"RESUME","SK":"personal","data":{"name":"Test Person"}},{"PK":"RESUME","SK":"experience","data":[{"company":"Example"}]},{"PK":"RESUME","SK":"education","data":[]},{"PK":"RESUME","SK":"skills","data":["Python","AWS"]}]}
class HandlerTests(unittest.TestCase):
    def setUp(self):
        p=patch.object(app,"table",FakeTable());p.start();self.addCleanup(p.stop)
    def test_personal_section(self):
        r=app.lambda_handler({"path":"/prod/personal"},None);self.assertEqual(r["statusCode"],200);self.assertEqual(json.loads(r["body"]),{"name":"Test Person"})
    def test_full_resume(self):
        r=app.lambda_handler({"path":"/resume"},None);self.assertEqual(r["statusCode"],200);self.assertEqual(json.loads(r["body"])["skills"],["Python","AWS"])
    def test_unknown_route(self):
        self.assertEqual(app.lambda_handler({"path":"/missing"},None)["statusCode"],404)
    def test_decimal_serialization(self):
        self.assertEqual(app._json_safe(Decimal("2.0")),2)
if __name__ == "__main__": unittest.main()
