#!/usr/bin/env python3
"""Build the learner-facing catalog from transcript-derived specifications only."""
import json

from build_book import ROOT, ORDER, LABELS, title, stamp


def prose(value):
    if value is None:
        return 'Not specified.'
    if isinstance(value, bool):
        return 'Yes' if value else 'No'
    if isinstance(value, list):
        return '; '.join(prose(v) for v in value)
    if isinstance(value, dict):
        return '; '.join(f'{label(k)}: {prose(v)}' for k, v in value.items())
    return str(value).replace('20 attempts or Next clicks', '20 attempts')


def label(key):
    return key.replace('_', ' ').capitalize()


def fields(value, indent=''):
    lines = []
    for key, item in value.items():
        if isinstance(item, dict):
            lines += [f'{indent}- **{label(key)}:**', *fields(item, indent + '  ')]
        elif isinstance(item, list) and item and all(isinstance(part, list) for part in item):
            lines.append(f'{indent}- **{label(key)}:**')
            lines += [f'{indent}  - Set {i}: {", ".join(prose(tone) for tone in part)}'
                      for i, part in enumerate(item, 1)]
        else:
            lines.append(f'{indent}- **{label(key)}:** {prose(item)}')
    return lines


def build():
    taxonomy = json.loads((ROOT / 'sources/interaction-types.json').read_text())['practices']
    lessons = [json.loads((ROOT / f'sources/specifications/{key}.json').read_text()) for key in ORDER]
    practices = [p for lesson in lessons for p in lesson['practices']]
    ids = {p['id'] for p in practices}
    assert len(ids) == len(practices) == 250
    lines = ['# Practice catalog', '',
             '[Start here](README.md) · [Verification guide](VERIFICATION.md) · [Shared source rules](TRANSCRIPT_RULES.md) · [Transcript check: scope and findings](TRANSCRIPT_REVIEW.md)', '',
             '**250 assignments: what to practice, how to practice, and how to decide when to move on.**', '',
             '> Transcript-based draft, not audio-verified. This catalog reorganizes the preserved transcript-derived specifications; it is not a new listening review. Unclear source requirements remain unclear. Consult the linked transcript evidence before using an uncertain requirement for assessment.', '',
             '## How to use this catalog', '',
             '- Choose the relevant instrument and solo/partner pathway; the alternatives are not all compulsory.',
             '- Follow the stated presentation and response, not just the list of tones. Singing, naming, and recalling before hearing a reference are different tasks.',
             '- Use only the tones and constraints stated below. An illustrative tone in a transcript is not automatically a prescribed collection. No register, timing, or passing score is added when absent.',
             '- **Verification round:** the early rule is 20 correct examples consecutively, with an error restarting the count. Later assignments explicitly change the unit and count—for example, three rounds of ten complete patterns. Always use the individual card, not a universal 20-example rule. Do not assume a reset rule for a changed pattern unless its source supports it.',
             '- **Move on:** satisfy the particular completion condition below. Comfort, familiarity, ongoing practice, and counted verification are different conditions. An unspecified condition is not permission to invent a test or claim a pass.',
             '- **Inherited requirements:** wording such as “inherited,” “shared,” or “session convention” means the rule comes from earlier instruction rather than being repeated locally. Preserve that distinction.',
             '- **Partner verification:** practice may include help, but a clue-assisted example cannot count toward the verification streak (Masterclass 7, 19:09–19:50). This is different from the reference tones explicitly built into a drill. Later assistance with an unclear counting rule is flagged rather than silently counted.',
             '- **Answer order:** melodic examples are answered in the order played; harmonic examples are sung or named bottom-up (Masterclass 6, 27:22–28:02). A multi-tone example is one example, not one credit per note.',
             '- **Earlier work / context:** the links in each card identify related prior work. They are editorial navigation, not extra passing gates; follow explicit sequencing instructions in the practice steps.',
             '- Practice-type labels are editorial navigation aids, not additional instructions attributed to the speaker.',
             '- Source evidence is folded below each card. Full transcripts and original specifications remain linked for review.', '',
             '## Lessons', '']
    for key, lesson in zip(ORDER, lessons):
        lines.append(f'- [{title(key)}](#{key}) — {len(lesson["practices"])} assignments')
    for key, lesson in zip(ORDER, lessons):
        lines += ['', f'<a id="{key}"></a>', f'## {title(key)}', '',
                  f'[Full transcript](transcripts/{key}.md) · [Preserved specification](sources/specifications/{key}.json)', '']
        if not lesson['practices']:
            lines += ['No separate practice assignment documented for this recording.', '']
            continue
        for p in lesson['practices']:
            lines.append(f'- [{p["name"]}](#{p["id"]})')
        for p in lesson['practices']:
            types = [LABELS[t] for t in taxonomy[p['id']]]
            lines += ['', f'<a id="{p["id"]}"></a>', f'### {p["name"]}', '',
                      f'**ID:** `{p["id"]}`  ', f'**Type:** {"; ".join(types)}  ',
                      f'**For:** {prose(p["audience"])}', '',
                      f'**What to practice:** {prose(p["skill"])}', '']
            if p['prerequisites']:
                lines += ['**Earlier work / context**', '']
                for prerequisite in p['prerequisites']:
                    item = f'[{prerequisite}](#{prerequisite})' if prerequisite in ids else prerequisite
                    lines.append(f'- {item}')
                lines.append('')
            lines += ['**Tones and materials**', '', *fields(p['materials']), '',
                      f'**How the sounds are presented:** {prose(p.get("presentation"))}', '',
                      '**How to practice**', '']
            lines += [f'{i}. {prose(step)}' for i, step in enumerate(p['source_instructions'], 1)]
            lines += ['', f'**Your response:** {prose(p.get("response"))}', '',
                      f'**Checking and correcting:** {prose(p.get("correction"))}', '',
                      '**Verification / when to move on**', '']
            completion = p['completion']
            details = completion.get('details')
            if details is None:
                kind = completion.get('kind')
                if kind == 'ongoing':
                    lines.append('Continue this as an ongoing practice; no separate passing condition is documented here.')
                elif kind == 'as_needed':
                    lines.append('Use this when needed; no separate passing condition is documented here.')
                elif kind == 'inherited_unspecified':
                    lines.append('Continue the earlier practice. The carried-forward completion requirement is not resolved here; do not infer a round count.')
                elif kind == 'self_directed':
                    lines.append('Work on this according to the difficulties you notice; no fixed passing condition is documented here.')
                else:
                    lines.append('No separate completion condition is documented here. Do not infer a passing score or a required number of rounds.')
            elif isinstance(details, dict):
                lines += fields(details)
            else:
                lines.append(prose(details))
            if 'session_convention' in str(completion.get('kind')):
                lines += ['', '*This passing rule is carried forward from the session convention, not stated independently in this passage.*']
            uncertainties = []
            for item in p['uncertainties']:
                item = item.replace('MIDI bounds', 'register limits')
                if 'comparison report' in item:
                    item = 'A hard numeric keyboard-close cutoff is not given.'
                if 'app transposition table' in item:
                    item = 'The spoken B-flat-instrument F-sharp/G-sharp example requires careful source review; no transposition table is added here.'
                uncertainties.append(item)
            if uncertainties:
                lines += ['', '**Not specified / needs clarification**', '']
                lines += [f'- {item}' for item in uncertainties]
            lines += ['', '<details>', '<summary>Transcript evidence and source references</summary>', '',
                      f'[Read the full transcript](transcripts/{key}.md). Quotes below are preserved machine-transcription excerpts, not listening-verified quotations. References to other lessons must be checked in those lessons.', '']
            for evidence in p.get('evidence', []):
                lines.append(f'- **{stamp(evidence["start"])}–{stamp(evidence["end"])}** (segment {evidence.get("segment_id", "not recorded")}): {evidence["quote"]}')
            lines += ['', '</details>', '']
    (ROOT / 'PRACTICE_CATALOG.md').write_text('\n'.join(lines).rstrip() + '\n')
    print(f'Built PRACTICE_CATALOG.md: {len(practices)} assignments across {len(lessons)} recordings.')


if __name__ == '__main__':
    build()
