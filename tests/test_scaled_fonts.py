import math

import pymupdf
import pypdfium2.raw as pdfium_c
import pytest

from pdftext.extraction import dictionary_output
from pdftext.settings import settings


def _pdf(*streams):
    with pymupdf.open() as doc:
        for stream in streams:
            page = doc.new_page(width=300, height=220)
            page.insert_font(fontname="helv")
            xref = doc.get_new_xref()
            doc.update_object(xref, "<<>>")
            doc.update_stream(xref, stream.encode("ascii"))
            page.set_contents(xref)
        return doc.tobytes()


def _spans(page):
    return [span for block in page["blocks"] for line in block["lines"] for span in line["spans"]]


@pytest.mark.parametrize("size,matrix,expected", [
    (1, "12 0 0 12", 12),        # Unit font scaled in the text matrix
    (1, "1 0 0 1", 1),           # Actual one-point text
    (12, "1 0 0 1", 12),
    (1, "0 16 -16 0", 16),       # Rotation
    (1, "12 0 3 12", 12),        # Shear
    (1, "10 0 0 14", math.sqrt(140)),
    (0.5, "20 0 0 20", 10),
    (4, "-2 0 0 2", 8),          # Reflection
])
def test_scaled_font_sizes(size, matrix, expected):
    pdf = _pdf(f"BT /helv {size} Tf {matrix} 70 80 Tm (A) Tj ET")
    original, = dictionary_output(pdf, keep_chars=True)
    scaled, = dictionary_output(pdf, keep_chars=True, scaled_font_sizes=True)
    raw_span, = _spans(original)
    scaled_span, = _spans(scaled)
    assert raw_span["font"]["size"] == size
    assert scaled_span["font"]["size"] == pytest.approx(expected)
    assert scaled_span["chars"][0]["font"]["size"] == pytest.approx(expected)
    assert scaled_span["bbox"] == raw_span["bbox"]


def test_distinct_scales_on_one_line():
    pdf = _pdf("BT /helv 1 Tf 10 0 0 10 20 80 Tm (A) Tj 14 0 0 14 27 80 Tm (B) Tj ET")
    page, = dictionary_output(pdf, scaled_font_sizes=True, disable_links=True)
    assert [(s["text"], s["font"]["size"]) for s in _spans(page)] == [("A", 10), ("B", 14)]


@pytest.mark.parametrize("operators", ["[(A) -333 (B)] TJ", "(A) Tj 12 0 0 12 32 80 Tm (B) Tj"])
def test_generated_space_inherits_scaled_size(operators):
    pdf = _pdf(f"BT /helv 1 Tf 12 0 0 12 20 80 Tm {operators} ET")
    original, = dictionary_output(pdf, keep_chars=True)
    page, = dictionary_output(pdf, scaled_font_sizes=True, keep_chars=True)
    assert [s["text"] for s in _spans(page)] == [s["text"] for s in _spans(original)]
    chars = [char for span in _spans(page) for char in span["chars"]]
    assert "".join(char["char"] for char in chars) == "A B"
    assert [char["font"]["size"] for char in chars] == [12, 12, 12]


@pytest.mark.parametrize("scale", [None, 0, float("nan")])
def test_unusable_matrix_preserves_font_size(monkeypatch, scale):
    def get_matrix(textpage, index, matrix):
        if scale is None:
            return False
        matrix.a, matrix.d = scale, 1
        return True

    monkeypatch.setattr(pdfium_c, "FPDFText_GetMatrix", get_matrix)
    pdf = _pdf("BT /helv 9 Tf 20 80 Td (A) Tj ET")
    page, = dictionary_output(pdf, scaled_font_sizes=True)
    assert _spans(page)[0]["font"]["size"] == 9


def test_scaled_font_sizes_in_workers(monkeypatch):
    monkeypatch.setattr(settings, "WORKER_PAGE_THRESHOLD", 1)
    pdf = _pdf("q 2 0 0 2 0 0 cm BT /helv 9 Tf 30 40 Td (A) Tj ET Q",
               "BT /helv 1 Tf 11 0 0 11 30 40 Tm (B) Tj ET")
    pages = dictionary_output(pdf, scaled_font_sizes=True, workers=2)
    assert [_spans(page)[0]["font"]["size"] for page in pages] == [18, 11]
