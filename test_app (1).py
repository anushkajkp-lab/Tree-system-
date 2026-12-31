"""Basic automated tests for the Tree Registration prototype."""
import tempfile
import unittest
from pathlib import Path
import app as tree_app

class TreeRegistrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        tree_app.DB_PATH = Path(self.temp.name) / "test.db"
        tree_app.UPLOAD_DIR = Path(self.temp.name) / "uploads"
        tree_app.UPLOAD_DIR.mkdir()
        tree_app.app.config["TESTING"] = True
        tree_app.init_db()
        self.client = tree_app.app.test_client()

    def tearDown(self):
        self.temp.cleanup()

    def post_record(self, **fields):
        data = {"species": "Mango", "location": "Test Plot C", "health": "Healthy",
                "substitute": "SIMULATED: sample placeholder image"}
        data.update(fields)
        return self.client.post("/register", data=data, follow_redirects=True)

    def test_two_records_get_different_ids(self):
        self.post_record(tree_id="TEST-TREE-A")
        self.post_record(tree_id="TEST-TREE-B", species="Neem")
        with tree_app.db() as con:
            rows = con.execute("SELECT tree_id FROM trees WHERE tree_id LIKE 'TEST-%'").fetchall()
        self.assertEqual(len(rows), 2)
        self.assertNotEqual(rows[0]["tree_id"], rows[1]["tree_id"])

    def test_duplicate_id_rejected(self):
        self.post_record(tree_id="SIM-TREE-001")
        response = self.post_record(tree_id="SIM-TREE-001")
        self.assertIn(b"Duplicate ID rejected", response.data)

    def test_missing_required_field_rejected(self):
        response = self.post_record(species="")
        self.assertIn(b"Missing or invalid required fields", response.data)


    def test_saved_record_list_shows_open_link(self):
        self.post_record(tree_id="TEST-LIST-1")
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Saved records", response.data)
        self.assertIn(b"/tree/TEST-LIST-1", response.data)
        self.assertIn(b"Open saved record", response.data)

    def test_record_can_be_opened(self):
        self.post_record(tree_id="TEST-OPEN-1")
        response = self.client.get("/tree/TEST-OPEN-1")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Mango", response.data)

if __name__ == "__main__":
    unittest.main()
