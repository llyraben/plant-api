import tempfile
import unittest
from app import app


class CalendarTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        app.config.update(TESTING=True, DATABASE=directory.name + "/test.db")
        self.client = app.test_client()
        self.data = dict(day="2024-02-29", plant=" Фикус ", kind="Полив")

    def create(self):
        response = self.client.post("/tasks", json=self.data)
        self.assertEqual(response.status_code, 201)
        return response.json

    def test_create_and_list(self):
        task = self.create()
        self.assertFalse(task["done"])
        self.assertEqual(task["plant"], "Фикус")
        self.assertEqual(self.client.get("/tasks").json, [task])

    def test_update(self):
        self.create()
        change = dict(done=True, day="2026-03-01")
        result = self.client.patch("/tasks/1", json=change).json
        self.assertTrue(result["done"])
        self.assertEqual(result["day"], change["day"])

    def test_delete(self):
        self.create()
        self.assertEqual(self.client.delete("/tasks/1").status_code, 204)
        self.assertEqual(self.client.get("/tasks").json, [])
        self.assertEqual(self.client.delete("/tasks/1").status_code, 404)

    def test_invalid_input(self):
        for patch in [dict(day="2025-02-29"),dict(plant=" "),dict(kind="Нет"),
                      dict(note="a"*501),dict(done=1),dict(id=4)]:
            with self.subTest(patch=patch):
                self.assertEqual(self.client.post("/tasks",json=self.data|patch).status_code,400)
        self.assertEqual(self.client.post("/tasks",json={"plant":"Алоэ"}).status_code,400)

    def test_missing(self):
        self.assertEqual(self.client.patch("/tasks/42",json={"done":True}).status_code,404)

    def test_cors(self):
        self.assertIn("PATCH", self.client.options("/tasks/1").headers["Access-Control-Allow-Methods"])
