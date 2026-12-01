#!/usr/bin/env python3
"""Build the Markdown book from preserved source specifications (stdlib only)."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = {
    'meditation': 'Meditation / recall',
    'pitch_extraction': 'Pitch extraction / singing',
    'pitch_naming': 'Pitch naming',
    'listening_judgment': 'Listening judgment',
    'pitch_adjustment': 'Pitch adjustment',
    'personal_association': 'Personal association',
    'instrument_exploration': 'Instrument exploration',
    'preparation': 'Preparation / reading / readiness (not an eighth interaction)',
}
SUPPLEMENTS = ['master-class-12-power-point', 'power-points', 'qa', 'children-1', 'children-2']
ORDER = [f'master-class-{i:02}' for i in range(1, 25)] + SUPPLEMENTS


def title(key):
    if key in ORDER[:24]:
        return f'Masterclass {int(key[-2:])}'
    return {'master-class-12-power-point': 'Masterclass 12 — Power Point',
            'power-points': 'Power Points', 'qa': 'Questions and Answers',
            'children-1': 'Teaching Children — Part 1',
            'children-2': 'Teaching Children — Part 2'}[key]


def stamp(seconds):
    s = int(seconds)
    return f'{s // 3600:02}:{s // 60 % 60:02}:{s % 60:02}'


def text(value):
    if value is None:
        return 'Not specified in the source specification.'
    if isinstance(value, dict):
        return '; '.join(f'{k.replace("_", " ")}: {text(v)}' for k, v in value.items())
    if isinstance(value, list):
        return '; '.join(text(v) for v in value) or 'None specified.'
    return str(value)


def cell(value):
    return text(value).replace('|', '\\|').replace('\n', ' ')


def bullets(values):
    if not values:
        return 'None specified.\n'
    return '\n'.join(f'- {text(v)}' for v in values) + '\n'


def put(path, content):
    dest = ROOT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(content.rstrip() + '\n')


def import_source(source, interactions):
    """Explicit one-time snapshot; no audio or application saves are imported."""
    for key in ORDER:
        spec = source / 'curriculum' / f'{key}.json'
        put(f'sources/specifications/{key}.json', spec.read_text())
        transcript = (source / f'{key}.md').read_text()
        # Candidate audio is not bundled: retain timestamp/uncertainty without dead links.
        transcript = re.sub(r'\[Audio candidate ([^\]]+)\]\(audio/[^)]+\)',
                            r'Audio candidate \1 (audio not bundled)', transcript)
        put(f'transcripts/{key}.md', transcript)
    mapping = json.loads(interactions.read_text())
    overrides = {
        'master-class-03-p03': ['preparation'],
        'master-class-15-p01': ['preparation'],
        'children-1-p01': ['meditation'],
        'children-2-p01': ['pitch_naming'],
        'children-2-p02': ['pitch_naming'],
        'children-2-p03': ['pitch_extraction'],
        'children-2-p04': ['pitch_extraction', 'pitch_naming'],
        'children-2-p05': ['pitch_naming'],
        'children-2-p06': ['instrument_exploration'],
        'children-2-p07': ['pitch_naming'],
        'qa-p01': ['meditation', 'personal_association'],
    }
    mapping.update(overrides)
    put('sources/interaction-types.json', json.dumps({
        'notice': 'Editorial taxonomy, not terminology or additional requirements attributed to the recordings. Initial numbered-class mappings reuse the companion trainer; preparation and supplementary classifications are editorial.',
        'practices': mapping}, indent=2))


def build():
    mapping = json.loads((ROOT / 'sources/interaction-types.json').read_text())['practices']
    toc = ['# Contents', '', '[Start here](README.md) · [Teacher guide](TEACHER_GUIDE.md) · [Practice types](PRACTICE_TYPES.md) · [Verification](VERIFICATION.md)', '',
           '## Numbered masterclasses', '', '| Chapter | Summary | Assignments |', '| --- | --- | ---: |']
    practices = ['# Practice index', '', 'All source assignment IDs are stable. Variants are not automatically cumulative requirements: select the applicable instrument and learner pathway.', '',
                 '| Assignment | Practice | Type | Source completion rule |', '| --- | --- | --- | --- |']
    verification = ['# Verification requirements by assignment', '',
                    'Read together with [the assessment protocol](VERIFICATION.md). These are source-specification rules, not newly invented school quotas. Inherited conventions and unspecified counts remain explicit.', '',
                    '| Assignment | Completion kind | Rule / threshold / round count |', '| --- | --- | --- |']
    manifest = []
    book = ['# Absolute Pitch Curriculum', '', '> Teacher-review edition. Transcripts are machine-generated and audio-unverified. Source claims are not guarantees of educational outcomes. See the repository guidance before teaching.', '']
    total = 0
    for index, key in enumerate(ORDER):
        d = json.loads((ROOT / f'sources/specifications/{key}.json').read_text())
        assignments = d['practices']
        section = 'masterclasses' if key in ORDER[:24] else 'supplements'
        path = f'{section}/{key}.md'
        transcript = f'../transcripts/{key}.md'
        if index == 24:
            toc += ['', '## Supplementary recordings', '', '| Chapter | Summary | Assignments |', '| --- | --- | ---: |']
        toc.append(f'| [{title(key)}]({path}) | {cell(d["lesson_role"])} | {len(assignments)} |')
        lines = [f'# {title(key)}', '', '[Contents](../CONTENTS.md) · [Teacher guide](../TEACHER_GUIDE.md) · [Verification rules](../VERIFICATION.md)', '',
                 '> **Review status:** text-supported, audio-unverified. This chapter is an editorial teaching arrangement, not a verbatim or audio-verified account. Consult the transcript and review uncertain details before assessment.', '',
                 '## Masterclass summary', '', d['lesson_role'], '',
                 '## Learning goals', '']
        goals = list(dict.fromkeys(p['skill'] for p in assignments))
        lines += [bullets(goals) if goals else 'This is a contextual recording. No separately specified practice assignment or pass quota is recorded.', '',
                  '## Source and transcription', '', f'- [Full timestamped transcription]({transcript})',
                  f'- [Preserved structured source specification](../sources/specifications/{key}.json)',
                  f'- Recording: {d["source_audio"]}', f'- Source audio SHA-256: `{d["source_sha256"]}`', '',
                  'Audio is not bundled. Transcript pitch names, performed examples and ambiguous instructions still require listening review. Historical `trainer_mapping` fields in the preserved specification describe an earlier app audit, not this book or current app coverage.', '',
                  '## Teaching sequence', '',
                  '**School adaptation:** introduce the goal, demonstrate the applicable exercise, let learners practice with feedback, and assess only under the completion rule shown below. Choose relevant solo, team, keyboard, guitar or other-instrument alternatives; do not require all variants from every learner. Progress by readiness, not one chapter per week.', '',
                  '## Practices at a glance', '', '| ID | Practice | Type | Completion |', '| --- | --- | --- | --- |']
        for p in assignments:
            types = mapping.get(p['id'])
            if not types or any(t not in LABELS for t in types):
                raise ValueError(f'Missing/invalid classification: {p["id"]}')
            type_text = ' + '.join(LABELS[t] for t in types)
            lines.append(f'| [{p["id"]}](#{p["id"]}) | {cell(p["name"])} | {type_text} | {cell(p["completion"])} |')
        if not assignments:
            lines += ['', 'No discrete assignment is specified. Use the summary and transcript for discussion; do not invent a verification round.']
        for p in assignments:
            pid = p['id']
            type_text = ' + '.join(LABELS[t] for t in mapping[pid])
            lines += ['', f'<a id="{pid}"></a>', '', f'### {pid} — {p["name"]}', '',
                      f'**Practice type (editorial):** {type_text}', '',
                      f'**Purpose:** {p["skill"]}', '',
                      f'**For:** {text(p["audience"])}', '',
                      f'**Relationship to earlier work:** {p["relationship"]}', '',
                      '**Prerequisites**', '', bullets(p['prerequisites']), '',
                      '**Materials and configuration**', '', bullets([f'{k.replace("_", " ")}: {text(v)}' for k, v in p['materials'].items()]) if isinstance(p['materials'], dict) else text(p['materials']), '',
                      '**Procedure — source instructions**', '']
            lines += [f'{i}. {instruction}' for i, instruction in enumerate(p['source_instructions'], 1)]
            lines += ['', f'**Presentation:** {text(p["presentation"])}', '',
                      f'**Learner response:** {text(p["response"])}', '',
                      f'**Correction and feedback:** {text(p["correction"])}', '',
                      '**Verification / requirement to pass**', '',
                      f'- Completion category: `{p["completion"].get("kind", "unspecified")}`',
                      f'- {text(p["completion"].get("details", p["completion"]))}', '',
                      '**Teacher recording (school adaptation):** record this assignment ID, selected note collection/instrument, date, help given, result, round/streak where applicable, and assessor. Use [the printable forms](../forms/ASSESSMENT_RECORD.md). Participation is not a passed verification round.', '',
                      '**Interpretation / implementation notes (not additional source rules)**', '', bullets(p['implementation_decisions']), '',
                      '**Uncertainties to resolve**', '', bullets(p['uncertainties']), '',
                      '**Timestamped evidence**', '']
            for e in p['evidence']:
                lines += [f'- [{stamp(e["start"])}–{stamp(e["end"])}]({transcript}) (segment {e.get("segment_id", "not specified")}): “{e.get("quote", "") }”']
            if p.get('info', {}).get('source_windows'):
                lines += ['', '**Additional source windows**', '']
                lines += [f'- {stamp(w["start"])}–{stamp(w["end"])}: {w.get("description", "")}' for w in p['info']['source_windows']]
            practices.append(f'| [{pid}]({path}#{pid}) | {cell(p["name"])} | {type_text} | {cell(p["completion"])} |')
            verification.append(f'| [{pid}]({path}#{pid}) | {cell(p["completion"].get("kind"))} | {cell(p["completion"])} |')
            total += 1
        lines += ['', '## Carry-forward guidance', '', bullets(d.get('carry_forward', [])), '',
                  '## Source review questions', '', bullets(d.get('open_questions', [])), '',
                  '## Before moving on', '',
                  '- Review only the assignments applicable to the learner’s pathway.',
                  '- Apply the exact completion criteria above; do not replace comfort, familiarity, attempts or open exploration with a 20-correct test.',
                  '- Where the source is unclear, record the uncertainty and seek review rather than silently asserting a pass rule.',
                  '- Record accommodations separately from source requirements; avoid grading a learner’s worth or musical potential by pitch recognition.', '']
        nav = []
        for neighbor, label in [(index - 1, 'Previous'), (index + 1, 'Next')]:
            if 0 <= neighbor < len(ORDER):
                other = ORDER[neighbor]
                folder = 'masterclasses' if other in ORDER[:24] else 'supplements'
                nav.append(f'[{label}: {title(other)}](../{folder}/{other}.md)')
        lines.append(' · '.join(nav))
        chapter = '\n'.join(lines)
        put(path, chapter)
        # Relocate chapter-relative links for the single-file root edition.
        combined = chapter.replace('](../', '](').replace(f'](#{key}-', f']({path}#{key}-')
        book += [combined, '', '---', '']
        manifest.append({'id': key, 'chapter': path, 'transcript': f'transcripts/{key}.md',
                         'source_sha256': d['source_sha256'], 'practice_ids': [p['id'] for p in assignments]})
    toc += ['', '## Reference and classroom resources', '',
            '- [All practices](PRACTICE_INDEX.md)', '- [All verification requirements](VERIFICATION_INDEX.md)',
            '- [Student practice log](forms/STUDENT_LOG.md)', '- [Assessment record](forms/ASSESSMENT_RECORD.md)',
            '- [Class progress register](forms/CLASS_REGISTER.md)', '- [Source review checklist](forms/SOURCE_REVIEW.md)',
            '- [Sources, rights and limitations](SOURCES.md)', '- [Single-file teaching book](BOOK.md)']
    put('CONTENTS.md', '\n'.join(toc))
    put('PRACTICE_INDEX.md', '\n'.join(practices))
    put('VERIFICATION_INDEX.md', '\n'.join(verification))
    put('BOOK.md', '\n'.join(book))
    put('sources/manifest.json', json.dumps({'recordings': len(manifest), 'assignments': total, 'lessons': manifest}, indent=2))
    print(f'Built {len(manifest)} chapters, {total} source assignments, and single-file BOOK.md.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--import-source', type=Path, help='Explicitly refresh preserved input snapshots')
    parser.add_argument('--interactions', type=Path, help='Trainer source-ID interaction mapping for initial import')
    args = parser.parse_args()
    if args.import_source:
        if not args.interactions:
            parser.error('--import-source requires --interactions')
        import_source(args.import_source, args.interactions)
    build()
