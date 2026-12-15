"""Exercise malformed submissions and many-to-many catalog relationships."""
import copy
import json
import unittest
from pathlib import Path

from validate_catalog import validate

ROOT = Path(__file__).resolve().parents[1]


class CatalogValidationTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / 'catalog/formats.json').read_text())
        self.schema = json.loads((ROOT / 'catalog/schema.json').read_text())

    def test_catalog_supports_shared_labels_and_variants(self):
        self.assertEqual(validate(self.data, self.schema), [])
        self.assertTrue(any(len(f['labels']) > 1 for f in self.data['formats']))
        self.assertGreater(sum('16' in f['labels'] for f in self.data['formats']), 1)
        self.assertTrue(any(s['registration'] == 'wildcard' for f in self.data['formats'] for s in f['implementation_paths']))

    def test_duplicate_stable_ids_rejected_even_if_content_differs(self):
        for key in ('formats', 'evidence', 'dispatch_checks'):
            with self.subTest(key=key):
                data = copy.deepcopy(self.data)
                data[key][1]['id'] = data[key][0]['id']
                self.assertTrue(any('duplicate IDs' in e for e in validate(data, self.schema)))

    def test_invalid_confidence_and_implementation_states(self):
        for key in ('research_confidence', 'implementation_state'):
            with self.subTest(key=key):
                data = copy.deepcopy(self.data)
                data['formats'][0][key] = 'fully-supported'
                self.assertTrue(validate(data, self.schema))

    def test_missing_and_dangling_evidence_rejected(self):
        for refs in ([], ['missing-evidence']):
            with self.subTest(refs=refs):
                data = copy.deepcopy(self.data)
                data['formats'][0]['evidence_refs'] = refs
                self.assertTrue(validate(data, self.schema))

    def test_bad_sample_revision_and_research_path(self):
        for key, value in [('fixture_ids', ['missing-sample']), ('source_revision', '0' * 40), ('research_paths', ['research/../README.md'])]:
            with self.subTest(key=key):
                data = copy.deepcopy(self.data)
                data['formats'][0][key] = value
                self.assertTrue(validate(data, self.schema))

    def test_sample_label_must_match_format(self):
        self.data['dispatch_checks'][0]['message']['label'] = 'ZZ'
        self.assertTrue(any('sample label' in e for e in validate(self.data, self.schema)))

    def test_unknown_fields_rejected(self):
        self.data['formats'][0]['confidence_typo'] = 'observed'
        self.assertTrue(validate(self.data, self.schema))


if __name__ == '__main__':
    unittest.main()
