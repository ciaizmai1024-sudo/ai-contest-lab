import json
import os
import tempfile
import unittest
from pathlib import Path

from portal.app.services import material_library

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "curriculum/materials/catalog.json"


class MaterialLibraryTests(unittest.TestCase):
    def test_catalog_has_two_real_student_books_and_toc_ranges_within_pdf_pages(self):
        doc = material_library.load_catalog(CATALOG)
        self.assertEqual({x["id"] for x in doc["materials"]}, {"quickstart-60", "practice-tutorial-120"})
        for book in doc["materials"]:
            self.assertEqual(book["visibility"], "student")
            self.assertEqual(book["kind"], "pdf")
            self.assertTrue(book["chapters"])
            for chapter in book["chapters"]:
                self.assertGreaterEqual(chapter["start"], 1)
                self.assertLessEqual(chapter["start"], chapter["end"])
                self.assertLessEqual(chapter["end"], book["pages"])

    def test_pdf_assets_exist_and_match_catalog_hashes(self):
        doc = material_library.load_catalog(CATALOG)
        for book in doc["materials"]:
            path = material_library.asset_path(CATALOG, book, "pdf")
            self.assertIsNotNone(path)
            self.assertEqual(path.stat().st_size, book["size"])
            self.assertEqual(material_library.sha256_file(path), book["sha256"])

    def test_ten_student_notebooks_are_valid_and_hash_pinned(self):
        doc = material_library.load_catalog(CATALOG)
        self.assertEqual(len(doc["notebooks"]), 10)
        for nb in doc["notebooks"]:
            path = material_library.asset_path(CATALOG, nb, "notebook")
            self.assertIsNotNone(path)
            self.assertEqual(path.stat().st_size, nb["size"])
            self.assertEqual(material_library.sha256_file(path), nb["sha256"])
            notebook = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(notebook.get("nbformat"), 4)
            self.assertTrue(notebook.get("cells"))
            self.assertTrue(all(c.get("cell_type") in ("markdown", "code", "raw")
                                and isinstance(c.get("source"), (str, list))
                                for c in notebook["cells"]))

    def test_path_traversal_and_symlink_are_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "materials"
            (root / "public").mkdir(parents=True)
            (root / "notebooks").mkdir()
            catalog = root / "catalog.json"
            catalog.write_text("{}")
            self.assertIsNone(material_library.asset_path(catalog, {"file":"public/../../secret.pdf"}, "pdf"))
            secret = Path(tmp) / "secret.pdf"
            secret.write_bytes(b"private")
            (root / "public" / "leak.pdf").symlink_to(secret)
            self.assertIsNone(material_library.asset_path(catalog, {"file":"public/leak.pdf"}, "pdf"))

    def test_catalog_rejects_teacher_visibility_and_invalid_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "catalog.json"
            doc = json.loads(CATALOG.read_text(encoding="utf-8"))
            doc["materials"][0]["visibility"] = "teacher"
            p.write_text(json.dumps(doc))
            with self.assertRaises(material_library.MaterialLibraryError):
                material_library.load_catalog(p)
            doc = json.loads(CATALOG.read_text(encoding="utf-8"))
            doc["notebooks"][0]["id"] = "../secret"
            p.write_text(json.dumps(doc))
            with self.assertRaises(material_library.MaterialLibraryError):
                material_library.load_catalog(p)


if __name__ == "__main__":
    unittest.main()
