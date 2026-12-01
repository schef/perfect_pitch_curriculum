#!/usr/bin/env python3
"""Validate inventories, source coverage, completion fidelity and local Markdown links."""
import json
import re
from pathlib import Path
from urllib.parse import unquote

from build_book import LABELS, ORDER, ROOT, cell, text


def validate():
    errors = []

    def check(condition, message):
        if not condition:
            errors.append(message)

    manifest = json.loads((ROOT / 'sources/manifest.json').read_text())
    types = json.loads((ROOT / 'sources/interaction-types.json').read_text())['practices']
    check(manifest['recordings'] == 29, 'Expected 29 recordings')
    check(manifest['assignments'] == 250, 'Expected 250 source assignments')
    check([d['id'] for d in manifest['lessons']] == ORDER, 'Incorrect chapter order')
    ids = set()
    seen_types = set()
    book = (ROOT / 'BOOK.md').read_text()
    practice_index = (ROOT / 'PRACTICE_INDEX.md').read_text()
    verification_index = (ROOT / 'VERIFICATION_INDEX.md').read_text()
    numbered_count = 0
    for lesson in manifest['lessons']:
        key = lesson['id']
        d = json.loads((ROOT / f'sources/specifications/{key}.json').read_text())
        chapter = (ROOT / lesson['chapter']).read_text()
        transcript = (ROOT / lesson['transcript']).read_text()
        check(d['source_sha256'] in chapter, f'Missing audio checksum: {key}')
        check('audio-unverified' in chapter, f'Missing review limitation: {key}')
        check('[00:' in transcript, f'Missing timestamped transcript: {key}')
        check('](audio/' not in transcript, f'Unbundled audio link: {key}')
        check(lesson['practice_ids'] == [p['id'] for p in d['practices']], f'Manifest coverage: {key}')
        for p in d['practices']:
            pid = p['id']
            check(pid not in ids, f'Duplicate ID: {pid}')
            ids.add(pid)
            if key in ORDER[:24]:
                numbered_count += 1
            check(bool(types.get(pid)), f'Unclassified assignment: {pid}')
            check(all(t in LABELS for t in types.get(pid, [])), f'Invalid classification: {pid}')
            seen_types.update(types.get(pid, []))
            anchor = f'<a id="{pid}"></a>'
            check(chapter.count(anchor) == 1, f'Missing/duplicate assignment chapter section: {pid}')
            check(book.count(anchor) == 1, f'Missing/duplicate assignment in BOOK: {pid}')
            for name, value in [('practice', practice_index), ('verification', verification_index)]:
                check(f'[{pid}]' in value, f'Missing {name} index entry: {pid}')
                check(cell(p['completion']) in value, f'Altered completion rule in {name} index: {pid}')
            check(text(p['completion'].get('details', p['completion'])) in chapter,
                  f'Completion detail omitted: {pid}')
            for instruction in p['source_instructions']:
                check(instruction in chapter, f'Source instruction omitted: {pid}')
            for e in p['evidence']:
                check(e.get('quote', '') in chapter, f'Evidence quote omitted: {pid}')
    check(len(ids) == 250 and numbered_count == 241, 'Expected 241 numbered and 9 supplementary assignments')
    check(set(LABELS) <= seen_types, 'Seven interactions plus preparation must be represented')

    # Validate file targets and explicit assignment fragments; automatic heading
    # fragments are not used in generated links. External URLs are not fetched.
    md_files = list(ROOT.rglob('*.md'))
    for path in md_files:
        body = path.read_text()
        for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)', body):
            if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target):
                continue
            raw, _, fragment = unquote(target).partition('#')
            destination = (path.parent / raw).resolve() if raw else path
            check(destination.exists(), f'Broken local link: {path.relative_to(ROOT)} -> {target}')
            if fragment and destination.is_file():
                linked = destination.read_text()
                check(f'id="{fragment}"' in linked, f'Missing anchor: {path.relative_to(ROOT)} -> {target}')
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'Validated {len(md_files)} Markdown documents: 29 recordings, 250 unique assignments '
          '(241 numbered + 9 supplementary), all practice types, source instructions, '
          'completion rules, evidence excerpts, local links and assignment anchors.')


if __name__ == '__main__':
    validate()
