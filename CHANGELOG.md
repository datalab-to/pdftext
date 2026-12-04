# Changelog

Releases before October 2026 are summarized in one line each. Their full notes are on the
[GitHub releases page](https://github.com/datalab-to/pdftext/releases).

## 0.7.1 - 2026-07-08

- Upgrades to pypdfium2 5.10.1.

## 0.7.0 - 2026-07-01

- Upgrades to pypdfium2 5.9.0, fixes pdfium resource leaks and edge cases, validates input better,
  and speeds up character extraction.

## 0.6.3 - 2025-06-11

- Small rotations no longer cause extra line breaks (under 1% of PDFs), plus minor speedups.

## 0.6.2 - 2025-02-28

- Breaks spans at newlines and in a few more places.

## 0.6.1 - 2025-02-26

- Detects superscripts.

## 0.6.0 - 2025-02-18

- Removes duplicated words, and link boxes line up with text boxes.

## 0.5.1 - 2025-01-28

- Fixes character boxes when rebuilding spans, including characters with zero area.

## 0.5.0 - 2025-01-22

- Adds table extraction and support for PDF links and references, and fixes box sorting.

## 0.4.1 - 2024-12-30

- Pins pypdfium2 below 4.30.1, which breaks text extraction.

## 0.4.0 - 2024-12-12

- Replaces the decision-tree model with simpler heuristics for segmenting spans, lines and blocks,
  which is faster and more accurate.

## 0.3.20 - 2024-12-03

- Fixes misplaced quotes and other special characters with loose character boxes.

## 0.3.19 - 2024-11-19

- Closes PDF documents properly, which fixes warnings and memory leaks.

## 0.3.18 - 2024-10-25

- Flattens form fields when using multiple workers.

## 0.3.17 - 2024-10-18

- Fixes cases where visual and text coordinates didn't line up.

## 0.3.16 - 2024-10-17

- Reverts an extraction change from 0.3.14.

## 0.3.15 - 2024-10-17

- Supports Python 3.13.

## 0.3.14 - 2024-10-17

- Improves line breaks and ignores special characters.

## 0.3.13 - 2024-10-08

- Fixes a bug when flattening PDFs.

## 0.3.12 - 2024-10-08

- Accepts PDF paths that aren't strings.

## 0.3.11 - 2024-10-08

- Faster inference with ONNX, and form fields are flattened into the PDF.

## 0.3.10 - 2024-05-27

- Fixes boxes that weren't converted back from normalized coordinates.

## 0.3.9 - 2024-05-24

- About 10% faster.

## 0.3.8 - 2024-05-23

- Optional parallel workers (`--workers`), up to 2x faster on large PDFs.

## 0.3.7 - 2024-05-07

- Fixes missing font information on some spans.

## 0.3.6 - 2024-05-06

- Fixes zero-size character boxes on rotated pages with `loose=True`.

## 0.3.5 - 2024-05-02

- Fixes font names.

## 0.3.4 - 2024-05-02

- Uses pdfium's line breaks.

## 0.3.3 - 2024-05-02

- Option to keep characters in JSON output, and fixes to pdfium calls.

## 0.3.2 - 2024-04-30

- Adds a probability threshold for block predictions.

## 0.3.1 - 2024-04-29

- Converts a range of pages instead of the whole document.

## 0.3.0 - 2024-04-29

- Joins words split by a hyphen at a line end (keep them with `keep_hyphens`), stores spans instead
  of single characters in JSON output, and predicts blocks more accurately.

## 0.2.1 - 2024-04-26

- Character boxes cover the full character (`loose` boxes).

## 0.2.0 - 2024-04-26

- Rotates boxes on rotated PDFs.

## 0.1.2 - 2024-04-26

- Faster and more accurate.

## 0.1.1 - 2024-04-25

- More accurate line detection.

## 0.1.0 - 2024-04-25

- First release: fast text extraction with pypdfium2, as plain text or as blocks and lines with
  font information.
