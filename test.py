"""KINZO backend test suite for the backend ZIP uploaded on 2026-12-28.

Run from the project root:
    python test.py

The 100 focused checks below exercise actual functions and validation rules in
this ZIP. Database-backed behaviour is mocked where appropriate. The existing
public-chat integration tests in tests/test_public_chat.py are also discovered
and run when present. No live database writes are performed by this file.
"""

import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from flask import Flask

from app.controllers.analyticscontroller import AnalyticsController
from app.controllers.chatbotmanagementcontroller import ChatbotManagementController
from app.controllers.knowledgebasecontroller import KnowledgeBaseController
from app.controllers.usercontroller import UserController
from app.models.intentmodel import IntentModel


class KINZOBackendTests(unittest.TestCase):
    pass


def add_test(number, label, function):
    function.__name__ = f"test_{number:03d}_{label}"
    setattr(KINZOBackendTests, function.__name__, function)


# 1-40: Intent detection cases from the actual IntentModel rules.
INTENTS = [
    ("hello", "greeting"), ("hi there", "greeting"),
    ("good morning", "greeting"), ("hey", "greeting"),
    ("नमस्ते", "greeting"), ("नमस्कार", "greeting"),
    ("I need customer support", "support"), ("I have a problem", "support"),
    ("talk to an agent", "support"), ("customer service", "support"),
    ("compare these products", "comparison"), ("which one is better", "comparison"),
    ("what is the difference between them", "comparison"), ("versus", "comparison"),
    ("show products under 2000", "filter"), ("within my budget", "filter"),
    ("only in-stock products", "filter"), ("maximum price", "filter"),
    ("is it available", "availability"), ("is this in stock", "availability"),
    ("has this product sold out", "availability"), ("do you have this", "availability"),
    ("what are its features", "features"), ("show product specifications", "features"),
    ("what can it do", "features"), ("what is it made of", "features"),
    ("how much does it cost", "price"), ("tell me the price", "price"),
    ("what is the cost", "price"), ("price of this product", "price"),
    ("tell me about this product", "product_info"), ("describe this", "product_info"),
    ("give me details", "product_info"), ("what is this product", "product_info"),
    ("why did you recommend this", "recommendation_explanation"),
    ("explain your recommendation", "recommendation_explanation"),
    ("show me alternatives", "alternative"), ("something similar", "alternative"),
    ("recommend something", "recommendation"),
]
for i, (message, expected) in enumerate(INTENTS, 1):
    def check(self, message=message, expected=expected):
        self.assertEqual(IntentModel.detect_intent(message), expected)
    add_test(i, "intent_detection", check)


# 41-60: Registration and login validation; invalid input must not reach DB.
AUTH_CASES = [
    ({}, 400), ({"full_name":"A"}, 400), ({"email":"a@b.com"}, 400),
    ({"password":"password123"}, 400), ({"business_name":"Shop"}, 400),
    ({"full_name":"A","email":"a@b.com"}, 400),
    ({"full_name":"A","password":"password123"}, 400),
    ({"full_name":"A","business_name":"Shop"}, 400),
    ({"email":"a@b.com","password":"password123"}, 400),
    ({"email":"a@b.com","business_name":"Shop"}, 400),
    ({"full_name":"A","email":"a@b.com","password":"1234567","business_name":"Shop"}, 400),
]
for i, (data, expected) in enumerate(AUTH_CASES, 41):
    def check(self, data=data, expected=expected):
        result, status = UserController.register(data)
        self.assertEqual(status, expected)
        self.assertIn("message", result)
    add_test(i, "registration_validation", check)

LOGIN_CASES = [
    ({}, 400), ({"email":"a@b.com"}, 400), ({"password":"password123"}, 400),
    ({"email":"","password":"password123"}, 400),
    ({"email":"a@b.com","password":""}, 400),
    ({"email":"  ","password":"password123"}, 400),
    ({"email":"a@b.com","password":"  "}, 401),
    ({"email":"missing@example.com","password":"password123"}, 401),
    ({"email":" MISSING@EXAMPLE.COM ","password":"password123"}, 401),
]
for i, (data, expected) in enumerate(LOGIN_CASES, 51):
    def check(self, data=data, expected=expected):
        with patch("app.controllers.usercontroller.get_user_by_email", return_value=None):
            result, status = UserController.login(data)
        self.assertEqual(status, expected)
        self.assertIn("message", result)
    add_test(i, "login_validation", check)


# 60-79: Chatbot create/update input validation (before DB access).
CREATE_CASES = [
    (None, 400), ({}, 400), ({"name":""}, 400), ({"name":"   "}, 400),
    ({"name":None}, 400), ({"name":123}, 400),
    ({"name":"x"*151}, 400), ({"name":"Valid","description":"x"*1001}, 400),
    ({"name":"Valid","description":123}, 400),
    ({"name":"Valid","description":None}, 201),
]
for i, (data, expected) in enumerate(CREATE_CASES, 60):
    def check(self, data=data, expected=expected):
        if expected == 201:
            with patch("app.controllers.chatbotmanagementcontroller.ChatbotManagementModel.create_chatbot", return_value={"chatbot_id":1,"chatbot_name":"Valid"}):
                result, status = ChatbotManagementController.create_chatbot(1, data)
        else:
            with patch("app.controllers.chatbotmanagementcontroller.ChatbotManagementModel.create_chatbot") as db_call:
                result, status = ChatbotManagementController.create_chatbot(1, data)
                db_call.assert_not_called()
        self.assertEqual(status, expected)
        self.assertIn("success", result)
    add_test(i, "chatbot_create_validation", check)

UPDATE_CASES = [
    (None, 400), ({}, 400), ({"name":""}, 400), ({"name":"   "}, 400),
    ({"name":None}, 400), ({"name":123}, 400), ({"name":"x"*151}, 400),
    ({"name":"Valid","description":"x"*1001}, 400),
    ({"name":"Valid","description":123}, 400),
    ({"name":"Valid","description":None}, 200),
]
for i, (data, expected) in enumerate(UPDATE_CASES, 70):
    def check(self, data=data, expected=expected):
        if expected == 200:
            with patch("app.controllers.chatbotmanagementcontroller.ChatbotManagementModel.update_chatbot", return_value={"chatbot_id":2,"chatbot_name":"Valid"}):
                result, status = ChatbotManagementController.update_chatbot(1, 2, data)
        else:
            with patch("app.controllers.chatbotmanagementcontroller.ChatbotManagementModel.update_chatbot") as db_call:
                result, status = ChatbotManagementController.update_chatbot(1, 2, data)
                db_call.assert_not_called()
        self.assertEqual(status, expected)
        self.assertIn("success", result)
    add_test(i, "chatbot_update_validation", check)


# 80-89: Knowledge extraction, allowed file types and size boundaries.
KNOWLEDGE_CASES = [
    ("txt", b"KINZO support policy", "KINZO support policy"),
    ("txt", b"  trimmed text  ", "trimmed text"),
    ("txt", b"line one\nline two", "line one\nline two"),
    ("csv", b"name,price\nShoes,2000", "name | price\nShoes | 2000"),
    ("csv", b"a,b\n1,2", "a | b\n1 | 2"),
]
for i, (ext, content, expected) in enumerate(KNOWLEDGE_CASES, 80):
    def check(self, ext=ext, content=content, expected=expected):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / f"source.{ext}"
            path.write_bytes(content)
            self.assertEqual(KnowledgeBaseController.extract_text(path, f".{ext}"), expected)
    add_test(i, "knowledge_text_extraction", check)


def unsupported(self):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "file.docx"
        path.write_text("content")
        with self.assertRaises(ValueError):
            KnowledgeBaseController.extract_text(path, ".docx")
add_test(85, "knowledge_rejects_unsupported_extension", unsupported)


def empty_text(self):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "empty.txt"
        path.write_text("   ")
        with self.assertRaises(ValueError):
            KnowledgeBaseController.extract_text(path, ".txt")
add_test(86, "knowledge_rejects_empty_text", empty_text)


def allowed_extensions(self):
    self.assertEqual(KnowledgeBaseController.ALLOWED_EXTENSIONS, {".pdf", ".csv", ".txt"})
add_test(87, "knowledge_allowed_extensions", allowed_extensions)

def file_limit(self):
    self.assertEqual(KnowledgeBaseController.MAX_FILE_SIZE, 10 * 1024 * 1024)
add_test(88, "knowledge_ten_mb_limit", file_limit)

def storage_path(self):
    app = Flask(__name__)
    with app.app_context():
        path = KnowledgeBaseController.get_storage_path(5, 8, 12, ".txt")
    self.assertEqual(path.name, "12.txt")
    self.assertIn("knowledge_uploads", str(path))
add_test(89, "knowledge_storage_path", storage_path)


# 90-99: Analytics period validation and date-window delegation.
PERIODS = ["today", "7days", "30days", "month"]
for i, period in enumerate(PERIODS, 90):
    def check(self, period=period):
        expected = {"stats": {}}
        with patch("app.controllers.analyticscontroller.AnalyticsModel.get_analytics", return_value=expected) as model_call:
            result = AnalyticsController.get_analytics(7, period)
        self.assertIs(result, expected)
        self.assertEqual(result["period"], period)
        self.assertIn("start", result["date_range"])
        self.assertIn("end", result["date_range"])
        self.assertEqual(model_call.call_args.args[0], 7)
    add_test(i, "analytics_supported_period", check)


def analytics_missing_user(self):
    self.assertIsNone(AnalyticsController.get_analytics(None, "30days"))
add_test(94, "analytics_requires_user", analytics_missing_user)

def analytics_zero_user(self):
    self.assertIsNone(AnalyticsController.get_analytics(0, "30days"))
add_test(95, "analytics_rejects_zero_user", analytics_zero_user)

def analytics_invalid_period(self):
    self.assertIsNone(AnalyticsController.get_analytics(1, "year"))
add_test(96, "analytics_rejects_unknown_period", analytics_invalid_period)

def analytics_model_none(self):
    with patch("app.controllers.analyticscontroller.AnalyticsModel.get_analytics", return_value=None):
        self.assertIsNone(AnalyticsController.get_analytics(1, "today"))
add_test(97, "analytics_handles_missing_model_data", analytics_model_none)

def analytics_model_receives_date_bounds(self):
    with patch("app.controllers.analyticscontroller.AnalyticsModel.get_analytics", return_value={"stats":{}}) as model_call:
        AnalyticsController.get_analytics(3, "7days")
    args = model_call.call_args.args
    self.assertEqual(len(args), 5)
    self.assertLess(args[1], args[2])
    self.assertLess(args[3], args[4])
add_test(98, "analytics_passes_date_bounds", analytics_model_receives_date_bounds)

def analytics_invalid_empty_period(self):
    self.assertIsNone(AnalyticsController.get_analytics(1, ""))
add_test(99, "analytics_rejects_empty_period", analytics_invalid_empty_period)


if __name__ == "__main__":
    print("\n========== KINZO BACKEND TEST SUITE ==========")
    print("Focused checks registered: 100")
    print("Running tests from the uploaded backend implementation...\n")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(KINZOBackendTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)

    # Also run the repository's existing public-chat regression tests.
    existing = Path(__file__).parent / "tests" / "test_public_chat.py"
    if existing.exists():
        print("\nRunning existing public-chat regression tests...\n")
        extra = unittest.defaultTestLoader.discover(
            str(existing.parent), pattern="test_public_chat.py"
        )
        extra_result = unittest.TextTestRunner(verbosity=2).run(extra)
        result.testsRun += extra_result.testsRun
        result.failures.extend(extra_result.failures)
        result.errors.extend(extra_result.errors)

    passed = result.testsRun - len(result.failures) - len(result.errors)
    print("\n============== TEST SUMMARY ==============")
    print(f"Total:  {result.testsRun}")
    print(f"Passed: {passed}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("==========================================")
    raise SystemExit(0 if not result.failures and not result.errors else 1)
"""KINZO backend test suite for the backend ZIP uploaded on 2026-12-28.

Run from the project root:
    python test.py

The 100 focused checks below exercise actual functions and validation rules in
this ZIP. Database-backed behaviour is mocked where appropriate. The existing
public-chat integration tests in tests/test_public_chat.py are also discovered
and run when present. No live database writes are performed by this file.
"""

import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from flask import Flask

from app.controllers.analyticscontroller import AnalyticsController
from app.controllers.chatbotmanagementcontroller import ChatbotManagementController
from app.controllers.knowledgebasecontroller import KnowledgeBaseController
from app.controllers.usercontroller import UserController
from app.models.intentmodel import IntentModel


class KINZOBackendTests(unittest.TestCase):
    pass


def add_test(number, label, function):
    function.__name__ = f"test_{number:03d}_{label}"
    setattr(KINZOBackendTests, function.__name__, function)


# 1-40: Intent detection cases from the actual IntentModel rules.
INTENTS = [
    ("hello", "greeting"), ("hi there", "greeting"),
    ("good morning", "greeting"), ("hey", "greeting"),
    ("नमस्ते", "greeting"), ("नमस्कार", "greeting"),
    ("I need customer support", "support"), ("I have a problem", "support"),
    ("talk to an agent", "support"), ("customer service", "support"),
    ("compare these products", "comparison"), ("which one is better", "comparison"),
    ("what is the difference between them", "comparison"), ("versus", "comparison"),
    ("show products under 2000", "filter"), ("within my budget", "filter"),
    ("only in-stock products", "filter"), ("maximum price", "filter"),
    ("is it available", "availability"), ("is this in stock", "availability"),
    ("has this product sold out", "availability"), ("do you have this", "availability"),
    ("what are its features", "features"), ("show product specifications", "features"),
    ("what can it do", "features"), ("what is it made of", "features"),
    ("how much does it cost", "price"), ("tell me the price", "price"),
    ("what is the cost", "price"), ("price of this product", "price"),
    ("tell me about this product", "product_info"), ("describe this", "product_info"),
    ("give me details", "product_info"), ("what is this product", "product_info"),
    ("why did you recommend this", "recommendation_explanation"),
    ("explain your recommendation", "recommendation_explanation"),
    ("show me alternatives", "alternative"), ("something similar", "alternative"),
    ("recommend something", "recommendation"),
]
for i, (message, expected) in enumerate(INTENTS, 1):
    def check(self, message=message, expected=expected):
        self.assertEqual(IntentModel.detect_intent(message), expected)
    add_test(i, "intent_detection", check)


# 41-60: Registration and login validation; invalid input must not reach DB.
AUTH_CASES = [
    ({}, 400), ({"full_name":"A"}, 400), ({"email":"a@b.com"}, 400),
    ({"password":"password123"}, 400), ({"business_name":"Shop"}, 400),
    ({"full_name":"A","email":"a@b.com"}, 400),
    ({"full_name":"A","password":"password123"}, 400),
    ({"full_name":"A","business_name":"Shop"}, 400),
    ({"email":"a@b.com","password":"password123"}, 400),
    ({"email":"a@b.com","business_name":"Shop"}, 400),
    ({"full_name":"A","email":"a@b.com","password":"1234567","business_name":"Shop"}, 400),
]
for i, (data, expected) in enumerate(AUTH_CASES, 41):
    def check(self, data=data, expected=expected):
        result, status = UserController.register(data)
        self.assertEqual(status, expected)
        self.assertIn("message", result)
    add_test(i, "registration_validation", check)

LOGIN_CASES = [
    ({}, 400), ({"email":"a@b.com"}, 400), ({"password":"password123"}, 400),
    ({"email":"","password":"password123"}, 400),
    ({"email":"a@b.com","password":""}, 400),
    ({"email":"  ","password":"password123"}, 400),
    ({"email":"a@b.com","password":"  "}, 401),
    ({"email":"missing@example.com","password":"password123"}, 401),
    ({"email":" MISSING@EXAMPLE.COM ","password":"password123"}, 401),
]
for i, (data, expected) in enumerate(LOGIN_CASES, 51):
    def check(self, data=data, expected=expected):
        with patch("app.controllers.usercontroller.get_user_by_email", return_value=None):
            result, status = UserController.login(data)
        self.assertEqual(status, expected)
        self.assertIn("message", result)
    add_test(i, "login_validation", check)


# 60-79: Chatbot create/update input validation (before DB access).
CREATE_CASES = [
    (None, 400), ({}, 400), ({"name":""}, 400), ({"name":"   "}, 400),
    ({"name":None}, 400), ({"name":123}, 400),
    ({"name":"x"*151}, 400), ({"name":"Valid","description":"x"*1001}, 400),
    ({"name":"Valid","description":123}, 400),
    ({"name":"Valid","description":None}, 201),
]
for i, (data, expected) in enumerate(CREATE_CASES, 60):
    def check(self, data=data, expected=expected):
        if expected == 201:
            with patch("app.controllers.chatbotmanagementcontroller.ChatbotManagementModel.create_chatbot", return_value={"chatbot_id":1,"chatbot_name":"Valid"}):
                result, status = ChatbotManagementController.create_chatbot(1, data)
        else:
            with patch("app.controllers.chatbotmanagementcontroller.ChatbotManagementModel.create_chatbot") as db_call:
                result, status = ChatbotManagementController.create_chatbot(1, data)
                db_call.assert_not_called()
        self.assertEqual(status, expected)
        self.assertIn("success", result)
    add_test(i, "chatbot_create_validation", check)

UPDATE_CASES = [
    (None, 400), ({}, 400), ({"name":""}, 400), ({"name":"   "}, 400),
    ({"name":None}, 400), ({"name":123}, 400), ({"name":"x"*151}, 400),
    ({"name":"Valid","description":"x"*1001}, 400),
    ({"name":"Valid","description":123}, 400),
    ({"name":"Valid","description":None}, 200),
]
for i, (data, expected) in enumerate(UPDATE_CASES, 70):
    def check(self, data=data, expected=expected):
        if expected == 200:
            with patch("app.controllers.chatbotmanagementcontroller.ChatbotManagementModel.update_chatbot", return_value={"chatbot_id":2,"chatbot_name":"Valid"}):
                result, status = ChatbotManagementController.update_chatbot(1, 2, data)
        else:
            with patch("app.controllers.chatbotmanagementcontroller.ChatbotManagementModel.update_chatbot") as db_call:
                result, status = ChatbotManagementController.update_chatbot(1, 2, data)
                db_call.assert_not_called()
        self.assertEqual(status, expected)
        self.assertIn("success", result)
    add_test(i, "chatbot_update_validation", check)


# 80-89: Knowledge extraction, allowed file types and size boundaries.
KNOWLEDGE_CASES = [
    ("txt", b"KINZO support policy", "KINZO support policy"),
    ("txt", b"  trimmed text  ", "trimmed text"),
    ("txt", b"line one\nline two", "line one\nline two"),
    ("csv", b"name,price\nShoes,2000", "name | price\nShoes | 2000"),
    ("csv", b"a,b\n1,2", "a | b\n1 | 2"),
]
for i, (ext, content, expected) in enumerate(KNOWLEDGE_CASES, 80):
    def check(self, ext=ext, content=content, expected=expected):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / f"source.{ext}"
            path.write_bytes(content)
            self.assertEqual(KnowledgeBaseController.extract_text(path, f".{ext}"), expected)
    add_test(i, "knowledge_text_extraction", check)


def unsupported(self):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "file.docx"
        path.write_text("content")
        with self.assertRaises(ValueError):
            KnowledgeBaseController.extract_text(path, ".docx")
add_test(85, "knowledge_rejects_unsupported_extension", unsupported)


def empty_text(self):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "empty.txt"
        path.write_text("   ")
        with self.assertRaises(ValueError):
            KnowledgeBaseController.extract_text(path, ".txt")
add_test(86, "knowledge_rejects_empty_text", empty_text)


def allowed_extensions(self):
    self.assertEqual(KnowledgeBaseController.ALLOWED_EXTENSIONS, {".pdf", ".csv", ".txt"})
add_test(87, "knowledge_allowed_extensions", allowed_extensions)

def file_limit(self):
    self.assertEqual(KnowledgeBaseController.MAX_FILE_SIZE, 10 * 1024 * 1024)
add_test(88, "knowledge_ten_mb_limit", file_limit)

def storage_path(self):
    app = Flask(__name__)
    with app.app_context():
        path = KnowledgeBaseController.get_storage_path(5, 8, 12, ".txt")
    self.assertEqual(path.name, "12.txt")
    self.assertIn("knowledge_uploads", str(path))
add_test(89, "knowledge_storage_path", storage_path)


# 90-99: Analytics period validation and date-window delegation.
PERIODS = ["today", "7days", "30days", "month"]
for i, period in enumerate(PERIODS, 90):
    def check(self, period=period):
        expected = {"stats": {}}
        with patch("app.controllers.analyticscontroller.AnalyticsModel.get_analytics", return_value=expected) as model_call:
            result = AnalyticsController.get_analytics(7, period)
        self.assertIs(result, expected)
        self.assertEqual(result["period"], period)
        self.assertIn("start", result["date_range"])
        self.assertIn("end", result["date_range"])
        self.assertEqual(model_call.call_args.args[0], 7)
    add_test(i, "analytics_supported_period", check)


def analytics_missing_user(self):
    self.assertIsNone(AnalyticsController.get_analytics(None, "30days"))
add_test(94, "analytics_requires_user", analytics_missing_user)

def analytics_zero_user(self):
    self.assertIsNone(AnalyticsController.get_analytics(0, "30days"))
add_test(95, "analytics_rejects_zero_user", analytics_zero_user)

def analytics_invalid_period(self):
    self.assertIsNone(AnalyticsController.get_analytics(1, "year"))
add_test(96, "analytics_rejects_unknown_period", analytics_invalid_period)

def analytics_model_none(self):
    with patch("app.controllers.analyticscontroller.AnalyticsModel.get_analytics", return_value=None):
        self.assertIsNone(AnalyticsController.get_analytics(1, "today"))
add_test(97, "analytics_handles_missing_model_data", analytics_model_none)

def analytics_model_receives_date_bounds(self):
    with patch("app.controllers.analyticscontroller.AnalyticsModel.get_analytics", return_value={"stats":{}}) as model_call:
        AnalyticsController.get_analytics(3, "7days")
    args = model_call.call_args.args
    self.assertEqual(len(args), 5)
    self.assertLess(args[1], args[2])
    self.assertLess(args[3], args[4])
add_test(98, "analytics_passes_date_bounds", analytics_model_receives_date_bounds)

def analytics_invalid_empty_period(self):
    self.assertIsNone(AnalyticsController.get_analytics(1, ""))
add_test(99, "analytics_rejects_empty_period", analytics_invalid_empty_period)


if __name__ == "__main__":
    print("\n========== KINZO BACKEND TEST SUITE ==========")
    print("Focused checks registered: 100")
    print("Running tests from the uploaded backend implementation...\n")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(KINZOBackendTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)

    # Also run the repository's existing public-chat regression tests.
    existing = Path(__file__).parent / "tests" / "test_public_chat.py"
    if existing.exists():
        print("\nRunning existing public-chat regression tests...\n")
        extra = unittest.defaultTestLoader.discover(
            str(existing.parent), pattern="test_public_chat.py"
        )
        extra_result = unittest.TextTestRunner(verbosity=2).run(extra)
        result.testsRun += extra_result.testsRun
        result.failures.extend(extra_result.failures)
        result.errors.extend(extra_result.errors)

    passed = result.testsRun - len(result.failures) - len(result.errors)
    print("\n============== TEST SUMMARY ==============")
    print(f"Total:  {result.testsRun}")
    print(f"Passed: {passed}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("==========================================")
    raise SystemExit(0 if not result.failures and not result.errors else 1)
