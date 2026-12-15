import unittest
from urllib.parse import urlparse
from quantpath import bank, dataset, ROLES


class SnapshotChecks(unittest.TestCase):
    def test_references(self):
        jobs = dataset("job_references")
        self.assertTrue(jobs)
        self.assertEqual(len(jobs), len({r["job_id"] for r in jobs}))
        for row in jobs:
            self.assertEqual(row["current_status"], "unknown")
            self.assertTrue(row["observed_at"] and row["source_id"])
            url = urlparse(row["source_url"])
            self.assertIn(url.scheme, {"http", "https"})
            self.assertTrue(url.hostname and not url.username and not url.query)

    def test_bank(self):
        questions, rubrics = bank()
        skills = {s["skill_id"] for s in dataset("skills")}
        self.assertEqual({q["role"] for q in questions}, set(ROLES.values()))
        self.assertEqual(len(questions), len({q["question_id"] for q in questions}))
        self.assertEqual(len(rubrics), len({r["rubric_id"] for r in rubrics}))
        self.assertEqual({q["question_id"] for q in questions},
                         {r["question_id"] for r in rubrics})
        for q in questions:
            self.assertTrue(q["skill_ids"] and set(q["skill_ids"]) <= skills)
            rows = [r for r in rubrics if r["question_id"] == q["question_id"]]
            self.assertEqual({r["rubric_id"] for r in rows}, set(q["rubric_refs"]))
            self.assertEqual(sum(r["score_max"] for r in rows), 10)
