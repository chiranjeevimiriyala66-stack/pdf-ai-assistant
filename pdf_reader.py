
from io import BytesIO
import time
import re

import pymupdf
from pypdf import PdfReader
from google.genai import types


# Keep track of Gemini request timing
_last_request_time = 0


# 1. Control Gemini API request rate
def wait_for_rate_limit():

    global _last_request_time

    elapsed = time.monotonic() - _last_request_time

    wait_time = 4.5 - elapsed

    if wait_time > 0:
        time.sleep(wait_time)

    _last_request_time = time.monotonic()


# 2. Gemini Vision with automatic retry
def generate_with_retry(gemini_client, prompt, image_bytes):

    for attempt in range(3):

        try:

            # Stay below the free-tier requests-per-minute limit
            wait_for_rate_limit()

            response = gemini_client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=[
                    prompt,
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type="image/png"
                    )
                ]
            )

            return response.text or ""

        except Exception as e:

            error_message = str(e)

            # Handle temporary quota/rate-limit errors
            if "429" in error_message or "RESOURCE_EXHAUSTED" in error_message:

                if attempt < 2:

                    # Read retry delay from API error if available
                    match = re.search(
                        r"retry in ([\d.]+)s",
                        error_message,
                        re.IGNORECASE
                    )

                    wait_time = (
                        float(match.group(1))
                        if match
                        else 45
                    )

                    print(
                        f"Rate limit reached. "
                        f"Retrying in {wait_time:.1f} seconds..."
                    )

                    time.sleep(wait_time)

                else:
                    raise

            # Handle temporary server errors
            elif "503" in error_message or "UNAVAILABLE" in error_message:

                if attempt < 2:

                    wait_time = 2 ** (attempt + 1)

                    print(
                        f"Gemini unavailable. "
                        f"Retrying in {wait_time} seconds..."
                    )

                    time.sleep(wait_time)

                else:
                    raise

            else:
                raise


# 3. Extract handwritten content using Gemini
def extract_handwritten_text(gemini_client, image_bytes):

    prompt = """
    Read this PDF page carefully.

    This page contains scanned or handwritten content.

    Extract all readable information.

    Preserve:
    - Headings and paragraphs
    - Handwritten notes
    - Mathematical equations
    - Lists and numbering
    - Important diagram labels

    Do not invent missing information.

    If handwriting is unclear, mark it as [unclear].

    Return only the extracted content.
    """

    return generate_with_retry(
        gemini_client,
        prompt,
        image_bytes
    )


# 4. Main PDF extraction function
def extract_text_from_pdf(pdf_file, gemini_client):

    # Read PDF bytes
    pdf_bytes = pdf_file.getvalue()

    # Open PDF using PyPDF
    reader = PdfReader(BytesIO(pdf_bytes))

    # Open PDF using PyMuPDF
    pdf_document = pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    )

    print("Total pages:", len(reader.pages))

    all_text = ""

    try:

        # Process each page
        for page_number, page in enumerate(reader.pages):

            page_number += 1

            print(f"\nProcessing page {page_number}...")

            # STEP 1: Extract digital text
            digital_text = page.extract_text() or ""

            # STEP 2: If digital text exists, use PyPDF only
            if digital_text.strip():

                print("Digital text detected. Using PyPDF.")

                all_text += (
                    f"\n\n--- PAGE {page_number} ---\n"
                )

                all_text += digital_text

                continue

            # STEP 3: No selectable text - use Gemini Vision
            print("Scanned/handwritten page detected.")

            image_page = pdf_document[page_number - 1]

            pixmap = image_page.get_pixmap(
                matrix=pymupdf.Matrix(2, 2),
                alpha=False
            )

            image_bytes = pixmap.tobytes("png")

            # STEP 4: Extract handwriting
            handwritten_text = extract_handwritten_text(
                gemini_client,
                image_bytes
            )

            # STEP 5: Store extracted content
            all_text += (
                f"\n\n--- PAGE {page_number} ---\n"
            )

            all_text += (
                "\nHANDWRITTEN / SCANNED CONTENT:\n"
            )

            all_text += handwritten_text

    finally:

        pdf_document.close()

    return all_text
