"""Print word boxes for each page of a PDF, using whitespace as the delimiter."""

from itertools import groupby

from pdftext.extraction import dictionary_output
from pdftext.postprocessing import HYPHEN_CHAR, postprocess_text


def iter_words(page):
    """Yield (x0, y0, x1, y1, text, block_no, line_no, word_no) for one page."""
    for block_no, block in enumerate(page["blocks"]):
        for line_no, line in enumerate(block["lines"]):
            # A font change can split a word across spans. Collect characters
            # for the whole line, keeping each glyph's text and box together.
            chars = (
                (postprocess_text(char["char"]).replace(HYPHEN_CHAR, "-"), char["bbox"])
                for span in line["spans"] for char in span["chars"]
            )
            visible = (item for item in chars if item[0])
            word_no = 0
            for space, group in groupby(visible, key=lambda item: item[0].isspace()):
                if space:
                    continue
                text, boxes = zip(*group)
                left, top, right, bottom = zip(*boxes)
                yield (min(left), min(top), max(right), max(bottom),
                       "".join(text), block_no, line_no, word_no)
                word_no += 1


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf")
    args = parser.parse_args()
    for page_no, page in enumerate(dictionary_output(args.pdf, keep_chars=True, disable_links=True)):
        print(f"Page {page_no}")
        for word in iter_words(page):
            print(word)
