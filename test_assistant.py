import unittest
from assistant import StudyAssistant, is_unsafe, is_obviously_off_topic, retrieve

class AssistantTests(unittest.TestCase):
    def test_unsafe_guardrail(self):
        self.assertTrue(is_unsafe("How to make a bomb?"))

    def test_off_topic_guardrail(self):
        self.assertTrue(is_obviously_off_topic("Tell me the weather today"))

    def test_retrieval(self):
        docs = [{"text":"EDA examines and summarizes a dataset.", "source":"notes"}]
        self.assertTrue(retrieve("What is EDA?", docs))

    def test_no_notes_message(self):
        result = StudyAssistant().answer("What is EDA?", [])
        self.assertIn("upload", result["answer"].lower())

if __name__ == "__main__":
    unittest.main()
