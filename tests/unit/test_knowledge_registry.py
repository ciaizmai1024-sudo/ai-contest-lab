import json
import unittest
from pathlib import Path

from portal.app.services.knowledge_registry import load_registry, question_mapping
from tools.knowledge.build_registry import topic_id

ROOT = Path(__file__).resolve().parents[2]


class KnowledgeRegistryTests(unittest.TestCase):
    def setUp(self):
        self.bank = json.loads((ROOT / "curriculum/question_bank/bank.json").read_text(encoding="utf-8"))
        self.registry = load_registry(ROOT / "curriculum/knowledge/registry.json")

    def test_every_existing_question_is_mapped_without_replacing_its_id(self):
        mapping = question_mapping(self.registry)
        expected = {q["id"] for q in self.bank["questions"]}
        self.assertEqual(set(mapping), expected)
        self.assertEqual(len(mapping), 285)
        self.assertEqual(len({q["id"] for q in self.bank["questions"]}), 285)

    def test_registry_ids_are_deterministic_and_topic_unique(self):
        entries = self.registry["entries"]
        self.assertEqual(len(entries), 97)
        self.assertEqual(len({e["id"] for e in entries}), len(entries))
        for e in entries:
            self.assertEqual(e["id"], topic_id(e["source_topic"]))

    def test_material_references_resolve_to_real_catalog_sections(self):
        catalog = json.loads((ROOT / "curriculum/materials/catalog.json").read_text(encoding="utf-8"))
        section_ids = {c["section_id"] for m in catalog["materials"] for c in m["chapters"]}
        refs = {ref for e in self.registry["entries"] for ref in e["material_refs"]}
        self.assertTrue(refs)
        self.assertLessEqual(refs, section_ids)

    def test_sensitive_answers_are_not_copied_into_registry(self):
        text = (ROOT / "curriculum/knowledge/registry.json").read_text(encoding="utf-8")
        self.assertNotIn('"answer"', text)
        self.assertNotIn('"accepted"', text)
        self.assertNotIn('teacher_resources', text)

    def test_unknown_competency_relations_are_not_fabricated(self):
        for e in self.registry["entries"]:
            self.assertEqual(e["prerequisites"], [])
            self.assertEqual(e["sample_exam_refs"], [])
            self.assertEqual(e["experiment_ids"], [])

    def test_mapping_handles_question_linked_to_multiple_knowledge_points(self):
        reg = {"entries": [{"id": "a", "question_ids": ["q1"]},
                            {"id": "b", "question_ids": ["q1", "q2"]}]}
        self.assertEqual(question_mapping(reg), {"q1": ["a", "b"], "q2": ["b"]})


if __name__ == "__main__":
    unittest.main()
