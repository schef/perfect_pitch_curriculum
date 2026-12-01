#!/usr/bin/env python3
"""Check quotation text and timestamp locations, not semantic interpretation."""
import json
import re

from build_book import ROOT, ORDER


def normalize(text):
    # Accidentals are musical content, not disposable punctuation.
    text = text.lower().replace('♯', '#').replace('♭', 'b')
    return re.sub(r'[^a-z0-9#]+', ' ', text).strip()


def check():
    count = 0
    failures = []
    for key in ORDER:
        transcript = (ROOT / f'transcripts/{key}.md').read_text()
        segments = []
        for match in re.finditer(r'^\[(\d+):(\d+):(\d+)\] (.*)', transcript, re.M):
            seconds = int(match[1]) * 3600 + int(match[2]) * 60 + int(match[3])
            segments.append((seconds, match[4]))
        lesson = json.loads((ROOT / f'sources/specifications/{key}.json').read_text())
        for practice in lesson['practices']:
            for evidence in practice['evidence']:
                count += 1
                # Markdown timestamps are whole seconds; JSON retains fractions.
                window = ' '.join(text for seconds, text in segments
                                  if int(evidence['start']) - 1 <= seconds <= int(evidence['end']) + 1)
                if normalize(evidence['quote']) not in normalize(window):
                    failures.append(f'{practice["id"]}: {evidence["start"]}–{evidence["end"]}')
    if failures:
        raise SystemExit('Quotation/timestamp mismatches:\n' + '\n'.join(failures))
    print(f'PASS: {count} evidence excerpts match their transcript timestamp windows across {len(ORDER)} recordings.')
    print('This checks text/location only, not completeness, interpretation, inherited rules, or audio accuracy.')


if __name__ == '__main__':
    check()
