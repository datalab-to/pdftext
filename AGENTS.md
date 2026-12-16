# pdftext

Extracts plain text, or structured blocks, lines and spans with fonts and bboxes, from PDFs. It's
a thin layer over pypdfium2, Apache licensed. Published to PyPI as `pdftext`. User documentation:
the README.

## Layout

| Path | What it is |
| --- | --- |
| `pdftext/extraction.py` | The API: `plain_text_output`, `dictionary_output`, `table_output` |
| `pdftext/pdf/` | Reading characters, pages and links from pdfium |
| `pdftext/postprocessing.py`, `pdftext/tables.py` | Text cleanup and sorting; text inside table cells |
| `pdftext/schema.py`, `pdftext/settings.py` | Output types; settings, overridable with environment variables |
| `pdftext/scripts/extract_text.py` | The `pdftext` CLI |
| `tests/` | CPU tests for the API, CLI, postprocessing and tables; sample PDFs in `tests/data/` |
| `benchmark/` | Speed and accuracy against pymupdf and pdfplumber |

## Setup and checks

The repo uses Poetry. CI tests Python 3.10, 3.11 and 3.13; if `poetry install` fails to build a
dependency, pick one of those with `poetry env use 3.13`.

```bash
pip install poetry && poetry install   # what CI installs
poetry run pytest                      # what CI runs on every PR
poetry run pdftext benchmark/adversarial_short.pdf   # the CLI check CI runs
poetry run python benchmark/benchmark.py --max 5 --result_path results --pdftext_only
poetry run python benchmark/verify_benchmark_scores.py results/results.json
```

The benchmark downloads its PDFs from Hugging Face on the first run. CI runs it on 5 PDFs and
fails if pdftext's mean alignment with pymupdf is 90% or less.

## Rules

- Follow the [org guide](https://github.com/datalab-to/.github/blob/main/CONTRIBUTING.md). Write
  PR descriptions with the headings in the PR template.
- Title PRs as Conventional Commits, `<type>(<scope>): <description>`; the guide lists the types.
  Add a scope naming the part of the repo you changed, usually a package or top-level folder
  (`fix(cli): ...`); leave it out only when no single part fits. PRs are squash-merged, so the
  title becomes the commit message.
- Keep each PR to one change. Match the patterns and tests near the code you change, and don't
  reformat unrelated files.
- Run the smallest relevant checks first, and say in the PR which checks you didn't run and why.
- Don't bump the version or edit `CHANGELOG.md` unless a maintainer asks: merging a version bump
  publishes to PyPI. When asked, load the `release` skill.
- When you change a CLI flag, Python API or output format, update the README to match.
- pdfium isn't thread-safe. Keep parallel work in processes (`workers=`), never threads.
- Don't commit API keys or sample documents you don't have the rights to share.

## Skills

Skills live in `.agents/skills/`; `.claude/skills` is a link to the same folder.

- `release`: bump the version and write the changelog section.
