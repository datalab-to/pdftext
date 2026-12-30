import pymupdf
import pypdfium2 as pdfium
import pytest

from pdftext.extraction import dictionary_output, plain_text_output
from pdftext.pdf.chars import get_chars


def _marked_pdf(left, right, separator="", matrix="1 0 0 1", font_size=12):
    # Like a Wikipedia export, paint two glyphs for one ActualText cluster.
    # Core fonts suffice: the text comes from the marked content.
    with pymupdf.open() as doc:
        page = doc.new_page(width=300, height=200)
        page.insert_font(fontname="helv")
        stream = doc.get_new_xref()
        doc.update_object(stream, "<<>>")
        doc.update_stream(stream, (
            f"BT /helv {font_size} Tf {matrix} 20 100 Tm "
            f"/Span << /ActualText <FEFF{left.encode('utf-16-be').hex()}> >> BDC "
            f"(A) Tj (B) Tj EMC {separator} "
            f"/Span << /ActualText <FEFF{right.encode('utf-16-be').hex()}> >> BDC "
            "(C) Tj EMC ET"
        ).encode("ascii"))
        page.set_contents(stream)
        return doc.tobytes()


@pytest.mark.parametrize("left,right", [("जि", "सका"), ("பா", "ணினி")])
def test_no_generated_space_after_split_cluster(left, right):
    pdf = _marked_pdf(left, right)
    assert plain_text_output(pdf, workers=1) == left + right


def test_get_chars_preserves_source_indices_when_removing_cluster_space():
    with pdfium.PdfDocument(_marked_pdf("जि", "सका")) as doc:
        page = doc.get_page(0)
        chars = get_chars(page.get_textpage(), page.get_bbox(), page.get_rotation())
        assert chars.text == "जिसका"
        assert chars.char_indices.tolist() == [0, 1, 3, 4, 5]


@pytest.mark.parametrize("disable_links", [False, True])
def test_cluster_keeps_original_pdfium_indices(disable_links):
    pdf = _marked_pdf("जि", "सका")
    page, = dictionary_output(pdf, keep_chars=True, disable_links=disable_links, workers=1)
    chars = [
        char for block in page["blocks"] for line in block["lines"]
        for span in line["spans"] for char in span["chars"]
    ]
    assert "".join(c["char"] for c in chars) == "जिसका"
    assert [c["char_idx"] for c in chars] == [0, 1, 3, 4, 5]


@pytest.mark.parametrize("separator", ["( ) Tj", "[( ) 278] TJ", "30 0 Td", "16 3 Td"])
def test_keep_word_boundary_after_split_cluster(separator):
    # PDFium calls these spaces generated too, both for a separate space
    # object and for a real gap introduced by positioning the next run.
    pdf = _marked_pdf("की", "बात", separator)
    assert plain_text_output(pdf, workers=1) == "की बात"


@pytest.mark.parametrize("left,right", [("की ", "बात"), ("की", " बात")])
def test_keep_space_in_actual_text(left, right):
    assert plain_text_output(_marked_pdf(left, right), workers=1) == "की बात"


def test_slanted_type_on_horizontal_baseline():
    pdf = _marked_pdf("जि", "सका", matrix="1 0 0.25 1")
    assert plain_text_output(pdf, workers=1) == "जिसका"


def test_cluster_gap_scales_with_the_text_matrix():
    pdf = _marked_pdf("जि", "सका", matrix="12 0 0 12", font_size=1)
    assert plain_text_output(pdf, workers=1) == "जिसका"


def test_keep_word_gap_under_reduced_scale():
    pdf = _marked_pdf("की", "बात", "22 0 Td", matrix="0.25 0 0 0.25")
    assert plain_text_output(pdf, workers=1) == "की बात"


@pytest.mark.parametrize("left,right", [("hi", "me"), ("की", "பா"), ("की", "१")])
def test_leave_other_generated_spaces_alone(left, right):
    assert plain_text_output(_marked_pdf(left, right), workers=1) == left + " " + right
