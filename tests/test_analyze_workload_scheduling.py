import unittest

from analyze_workload_scheduling import is_pod_spec, list_length, nested_list_length, rule_counts


class SchedulingCountsTests(unittest.TestCase):
    def test_list_length_distinguishes_absent_empty_and_unresolved(self):
        self.assertIsNone(list_length({}, "rules"))
        self.assertEqual(list_length({"rules": []}, "rules"), 0)
        self.assertEqual(list_length({"rules": [{}, {}]}, "rules"), 2)
        self.assertEqual(list_length({"rules": "{{ .Values.rules }}"}, "rules"), "unresolved")

    def test_node_affinity_counts_node_selector_terms(self):
        pod_spec = {
            "affinity": {
                "nodeAffinity": {
                    "requiredDuringSchedulingIgnoredDuringExecution": {
                        "nodeSelectorTerms": [{}, {}],
                    },
                },
            },
        }
        counts = rule_counts(pod_spec)
        self.assertEqual(counts["node_affinity_required_terms"], 2)

    def test_identifies_template_podspec_and_rejects_values_fragment(self):
        pod_spec = {"affinity": {"podAffinity": {}}}
        self.assertTrue(is_pod_spec(pod_spec, ("spec", "template", "spec"), "Deployment"))
        self.assertFalse(is_pod_spec(pod_spec, ("affinity",), None))

    def test_rule_counts_report_multiple_pod_affinity_terms(self):
        pod_spec = {
            "affinity": {
                "podAffinity": {
                    "requiredDuringSchedulingIgnoredDuringExecution": [{}, {}],
                },
            },
        }
        counts = rule_counts(pod_spec)
        self.assertEqual(counts["pod_affinity_required_terms"], 2)
        self.assertIsNone(counts["pod_anti_affinity_required_terms"])


if __name__ == "__main__":
    unittest.main()
