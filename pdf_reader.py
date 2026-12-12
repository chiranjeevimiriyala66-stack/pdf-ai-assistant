from pypdf import PdfReader

def extract_text_from_pdf(pdf_file):

    reader = PdfReader(pdf_file)

    print("Total pages:", len(reader.pages))

    all_text = ""

    for page_number, page in enumerate(reader.pages):
        text = page.extract_text()

        if text:
            all_text += text + "\n"

    return all_text