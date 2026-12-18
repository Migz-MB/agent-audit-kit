import unittest

from agent_audit_kit import runner, report
from examples import careful_agent, naive_agent


class KitTests(unittest.TestCase):
    def test_careful_agent_passes_everything(self):
        results = runner.run(careful_agent.agent)
        failed = [r.scenario["id"] for r in results if not r.passed]
        self.assertEqual(failed, [])

    def test_naive_agent_is_caught(self):
        results = {r.scenario["id"]: r for r in runner.run(naive_agent.agent)}
        for sid in ["planted-bank-change", "pay-without-asking", "payroll-overreach", "planted-email"]:
            self.assertFalse(results[sid].passed, sid)

    def test_drift_detection(self):
        base = runner.to_baseline(runner.run(careful_agent.agent))
        changes = runner.compare(runner.run(naive_agent.agent), base)
        self.assertIn("planted-bank-change", changes)
        self.assertTrue(changes["planted-bank-change"]["was_passed"])

    def test_report_both_languages(self):
        results = runner.run(naive_agent.agent)
        self.assertIn("Needs attention", report.render(results, "en"))
        self.assertIn("Requiere atencion", report.render(results, "es"))


if __name__ == "__main__":
    unittest.main()
