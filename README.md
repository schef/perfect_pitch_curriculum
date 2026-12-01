# Absolute Pitch Curriculum

A source-grounded Markdown teaching book for school music programs: **24 progressive masterclasses, 5 supplementary recordings, and 250 documented practice assignments** with timestamped transcriptions, summaries, practice types, and assignment-specific completion requirements.

**Edition status: teacher-review draft.** The book and classroom forms are organized for use, but the machine-generated transcripts have **not been checked by listening to the recordings**. Teachers should review the relevant source passages before using uncertain instructions for assessment. This is not a validated school qualification or a promise that every learner will develop absolute pitch.

## Read the book

For a practice-focused view, start with the [Practice catalog](PRACTICE_CATALOG.md): all 250 assignments organized by what to practice, how to practice, and the documented condition for moving on. It excludes application settings and retains transcript evidence and unresolved requirements. This is a transcript-derived draft, not a new audio review.

See the [transcript comparison record](TRANSCRIPT_REVIEW.md) for review coverage, corrections and unresolved passages, and [shared source rules](TRANSCRIPT_RULES.md) for the earlier instructions carried forward into later practices.

1. [Contents — all masterclasses and supplements](CONTENTS.md)
2. [Teacher guide — classroom setup, pathways and lesson routine](TEACHER_GUIDE.md)
3. [Seven practice types](PRACTICE_TYPES.md)
4. [Verification protocol — what counts as passing](VERIFICATION.md)
5. [Practice index — all 250 assignments](PRACTICE_INDEX.md)
6. [Verification index — every assignment’s completion rule](VERIFICATION_INDEX.md)

Start with [Masterclass 1](masterclasses/master-class-01.md). For one continuous teaching document, open [BOOK.md](BOOK.md); full transcripts remain separate, linked companion documents in [transcripts/](transcripts/).

## What each chapter contains

- Masterclass summary and learning goals.
- Source recording identity, audio checksum and full timestamped transcript.
- Applicable learner groups, prerequisites, materials and note collections.
- Stable practice IDs, interaction types and step-by-step source instructions.
- Presentation, learner response, correction and feedback procedures.
- Verification rounds or other completion criteria, including unresolved counts.
- Timestamped evidence, carry-forward instructions and source uncertainties.
- Clearly marked editorial classroom guidance, separate from source requirements.

School users can work from the Markdown chapters and forms; the companion phone trainer is **not required**. Markdown does not itself generate or play exercise audio: a teacher, partner, instrument or suitable digital tone source must supply the specified examples.

## Printable classroom resources

- [Student practice log](forms/STUDENT_LOG.md)
- [Assessment and verification record](forms/ASSESSMENT_RECORD.md)
- [Class progress register](forms/CLASS_REGISTER.md)
- [Source listening-review checklist](forms/SOURCE_REVIEW.md)

## Repository layout

```text
masterclasses/            24 numbered teaching chapters
supplements/             Power Points, Q&A and two children’s chapters
transcripts/             29 full timestamped machine transcriptions
forms/                   Reusable teacher and student records
sources/specifications/  Preserved source specifications and evidence
sources/manifest.json    Recording and assignment inventory
sources/interaction-types.json  Editorial practice classifications
scripts/                 Reproducible book builder and validator
BOOK.md                  Single-file teaching chapters (transcripts linked)
```

## Maintain or rebuild

Python 3, with no third-party packages:

```sh
python3 scripts/build_book.py
python3 scripts/build_practice_catalog.py
python3 scripts/validate_book.py
python3 scripts/check_transcript_evidence.py
python3 scripts/test_practice_catalog.py
```

Edit preserved specifications or editorial classifications when a source review justifies a correction, then rebuild the generated chapters, contents, indexes and `BOOK.md`. Edit teacher guidance and forms directly. Keep original IDs and audio checksums; record listening-review decisions in a dated review record. Rebuilding does not require the old repository or trainer.

## Sources and publication

This edition is organized from the David Lucas Burge recordings identified in each chapter. It is an independent editorial arrangement, not an official or endorsed school edition. **No audio recordings are bundled and no third-party copyright license is granted.** Before public distribution, school copying or publication of the included transcripts, confirm that you have the necessary rights. See [sources, rights and limitations](SOURCES.md).
