"""Structural and source-preservation checks for the practice catalog."""
import json
import re
import unittest

from build_practice_catalog import ROOT, ORDER, build, prose
from check_transcript_evidence import normalize


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()
        cls.content = (ROOT / 'PRACTICE_CATALOG.md').read_text()
        cls.practices = [
            p for key in ORDER
            for p in json.loads((ROOT / f'sources/specifications/{key}.json').read_text())['practices']
        ]

    def test_every_assignment_once(self):
        ids = re.findall(r'^\*\*ID:\*\* `([^`]+)`', self.content, re.M)
        self.assertEqual(len(ids), 250)
        self.assertEqual(set(ids), {p['id'] for p in self.practices})

    def test_internal_links(self):
        anchors = set(re.findall(r'<a id="([^"]+)"', self.content))
        for target in re.findall(r'\]\(#([^)]*)\)', self.content):
            self.assertIn(target, anchors)

    def test_source_instructions_and_evidence_preserved(self):
        for p in self.practices:
            card = self.content.split(f'<a id="{p["id"]}"></a>', 1)[1].split('<a id=', 1)[0]
            for instruction in p['source_instructions']:
                self.assertIn(prose(instruction), card)
            for evidence in p.get('evidence', []):
                self.assertIn(evidence['quote'], card)

    def test_no_application_settings(self):
        self.assertNotRegex(self.content, r'\b(?:MIDI|practiceType|maxHits|practiceBatch)\b')

    def test_transcript_review_regressions(self):
        for suffix in ['11', '12', '14', '15']:
            card = self.content.split(f'<a id="master-class-08-p{suffix}"></a>', 1)[1].split('<a id=', 1)[0]
            self.assertNotIn('harmonic triples may be together or separated', card)
            self.assertIn('Close or wide', card)
        ongoing = self.content.split('<a id="master-class-19-p04"></a>', 1)[1].split('<a id=', 1)[0]
        self.assertIn('ongoing practice', ongoing)
        self.assertIn('ten complete patterns', self.content)

    def test_reproducible(self):
        build()
        self.assertEqual(self.content, (ROOT / 'PRACTICE_CATALOG.md').read_text())

    def test_separate_collections_remain_separate(self):
        card = self.content.split('<a id="master-class-19-p06"></a>', 1)[1].split('<a id=', 1)[0]
        self.assertIn('Set 1: B, D, F, A flat', card)
        self.assertIn('Set 2: F sharp, A, C, E flat', card)

    def test_second_pass_corrections(self):
        self.assertNotIn('harmonic triples may be together or separated', self.content)
        self.assertNotIn('no threshold licenses removal of all checks', self.content)
        self.assertIn('clue-assisted example cannot count', self.content)
        self.assertIn('**Earlier work / context**', self.content)
        by_id = {p['id']: p for p in self.practices}
        self.assertEqual(by_id['master-class-08-p04']['materials']['all_string_pitches'],
                         ['F', 'B-flat', 'E-flat', 'A-flat', 'C', 'F'])
        self.assertEqual(by_id['master-class-08-p05']['materials']['all_string_pitches'],
                         ['A', 'D', 'G', 'C', 'E', 'A'])
        for suffix in ['04', '05']:
            self.assertIn('master-class-09', by_id[f'master-class-08-p{suffix}']['materials']['pitch_list_source'])
            self.assertEqual(by_id[f'master-class-22-p{suffix}']['completion']['kind'], 'self_assessed')

    def test_evidence_comparison_preserves_accidentals(self):
        self.assertNotEqual(normalize('C#'), normalize('C'))
        self.assertNotEqual(normalize('B♭'), normalize('B'))
        self.assertEqual(normalize('C♯'), normalize('C#'))


if __name__ == '__main__':
    unittest.main()
