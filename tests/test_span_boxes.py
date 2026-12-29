import math

import numpy as np
import pytest

from pdftext.extraction import dictionary_output
from pdftext.pdf.chars import PageChars
from pdftext.pdf.pages import assign_scripts, get_lines, get_spans


def page_chars(text, boxes, rotation=0):
    return PageChars(
        text,
        np.array(list(map(ord, text)), dtype=np.uint32),
        np.full(len(text), rotation, dtype=np.float64),
        np.array(boxes, dtype=np.float64),
        np.zeros(len(text), dtype=np.int32),
        [{"name": "Test", "flags": 0, "size": 10.0, "weight": 400}],
        np.arange(203, 203 + len(text)),
    )


def test_positioned_space_outside_page(tmp_path):
    import fitz

    path = tmp_path / "positioned_space.pdf"
    with fitz.open() as doc:
        page = doc.new_page(width=300, height=200)
        page.insert_font(fontname="helv")
        stream = doc.get_new_xref()
        doc.update_object(stream, "<<>>")
        # Move the space 300 points right, then undo that shift for B.
        doc.update_stream(stream, b"BT /helv 12 Tf 60 130 Td [(A) -25000 ( ) 25000 (B)] TJ ET")
        page.set_contents(stream)
        doc.save(str(path))

    page, = dictionary_output(str(path), keep_chars=True, workers=1)
    block, = page["blocks"]
    line, = block["lines"]
    span, = line["spans"]
    assert span["text"] == "A B"
    right = span["chars"][-1]["bbox"][2]
    assert right < 100
    for item in (span, line, block):
        assert item["bbox"][2] == right


@pytest.mark.parametrize("need_chars", [True, False])
def test_oversized_space_does_not_expand_span_or_line(need_chars):
    # Rounded coordinates from #38. The space's loose box extends above
    # the page and far past the following label.
    boxes = [
        [62.27, 89.2, 63.9, 95.23],
        [63.9, 89.2, 67.08, 95.23],
        [67.03, 89.2, 68.66, 95.23],
        [159.28, -175.25, 502.06, 167.53],
        [159.28, 89.2, 160.91, 95.23],
    ]
    chars = page_chars("(a) (", boxes)
    spans = get_spans(chars, need_chars=need_chars)
    assert len(spans) == 1
    span = spans[0]
    assert span["text"] == "(a) ("
    assert span["bbox"].bbox == [62.27, 89.2, 160.91, 95.23]
    assert get_lines(spans)[0]["bbox"].bbox == span["bbox"].bbox
    assert (span["char_start_idx"], span["char_end_idx"]) == (203, 207)
    if need_chars:
        assert span["chars"][3]["bbox"].bbox == boxes[3]
    else:
        assert "chars" not in span


def test_whitespace_only_span_has_a_box():
    span, = get_spans(page_chars("  ", [[1, 2, 3, 4], [3, 2, 5, 4]]))
    assert span["bbox"].bbox == [1, 2, 5, 4]


def test_leading_and_trailing_spaces_keep_text_and_indices():
    chars = page_chars("\tA\u00a0", [[-90, -20, 140, 50], [2, 1, 5, 6], [11, -55, 250, 60]])
    span, = get_spans(chars)
    assert span["bbox"].bbox == [2, 1, 5, 6]
    assert span["text"] == chars.text
    assert [c["char_idx"] for c in span["chars"]] == [203, 204, 205]


def test_bad_space_does_not_mask_superscript():
    chars = page_chars("A 2", [[0, 5, 14, 15], [15, -100, 210, 170], [18, 3, 22, 7]])
    spans = get_spans(chars)
    assert [s["text"] for s in spans] == ["A ", "2"]
    assign_scripts(get_lines(spans))
    assert spans[1]["superscript"]


def test_preserve_font_boundary_and_subscript():
    chars = page_chars("A 2", [[0, 5, 14, 15], [14, -100, 180, 190], [17, 12, 22, 18]])
    chars.fonts.append(dict(chars.fonts[0], size=6.0))
    chars.font_ids[2] = 1
    spans = get_spans(chars)
    assert [s["text"] for s in spans] == ["A ", "2"]
    assign_scripts(get_lines(spans))
    assert spans[1]["subscript"]


def test_rotated_span_with_an_oversized_space():
    chars = page_chars("A B", [[20, 0, 30, 5], [-90, 5, 180, 150], [20, 8, 30, 13]], math.pi / 2)
    span, = get_spans(chars)
    assert span["bbox"].bbox == [20, 0, 30, 13]
