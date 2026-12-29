import pymupdf

from examples.words import iter_words
from pdftext.extraction import dictionary_output


def test_words_in_a_span():
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_text((20, 40), "Hello  world!")
        pdf = doc.tobytes()

    page, = dictionary_output(pdf, keep_chars=True, disable_links=True)
    first, second = iter_words(page)
    assert first[4:] == ("Hello", 0, 0, 0)
    assert second[4:] == ("world!", 0, 0, 1)
    assert first[2] < second[0]


def test_words_across_spans_and_lines():
    def span(text, x):
        return {"chars": [
            {"char": c, "bbox": [x + i, 1, x + i + 1, 4]} for i, c in enumerate(text)
        ]}

    page = {"blocks": [
        {"lines": [
            {"spans": [span(" oﬃ", 0), span("ce", 3), span("\xa0\tcat", 5)]},
            {"spans": [span(" \n", 0)]},
            {"spans": [span("new", 2)]},
        ]},
        {"lines": [{"spans": [span("box", 1)]}]},
    ]}
    assert list(iter_words(page)) == [
        (1, 1, 5, 4, "office", 0, 0, 0),
        (7, 1, 10, 4, "cat", 0, 0, 1),
        (2, 1, 5, 4, "new", 0, 2, 0),
        (1, 1, 4, 4, "box", 1, 0, 0),
    ]
