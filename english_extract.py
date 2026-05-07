import os

# Disable problematic MKLDNN optimization
os.environ["FLAGS_use_mkldnn"] = "0"

import fitz
import cv2
import numpy as np
import re

from paddleocr import PaddleOCR

# -----------------------------------
# LOAD OCR MODEL
# -----------------------------------

ocr = PaddleOCR(
    lang='en',
    use_angle_cls=True
)

# Output folders will be created dynamically in run_extraction

# -----------------------------------
# IMAGE PREPROCESSING
# -----------------------------------

def preprocess_image(image):

    # Convert to grayscale
    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    # Remove noise
    denoise = cv2.fastNlMeansDenoising(gray)

    # Sharpen image
    kernel = np.array([
        [-1, -1, -1],
        [-1,  9, -1],
        [-1, -1, -1]
    ])

    sharpen = cv2.filter2D(
        denoise,
        -1,
        kernel
    )

    # Adaptive threshold
    thresh = cv2.adaptiveThreshold(
        sharpen,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,
        2
    )

    return thresh

# -----------------------------------
# CLEAN TEXT
# -----------------------------------

def clean_text(text):

    # Remove extra spaces/tabs
    text = re.sub(
        r'[ \t]+',
        ' ',
        text
    )

    # Preserve page formatting
    text = re.sub(
        r'\n{3,}',
        '\n\n',
        text
    )

    # Remove OCR page numbers
    text = re.sub(
        r'Page\s+\d+',
        '',
        text,
        flags=re.IGNORECASE
    )

    # Remove unwanted symbols
    text = re.sub(
        r'[•●▪]',
        '',
        text
    )

    return text.strip()

# -----------------------------------
# PDF TO IMAGE CONVERSION
# -----------------------------------

def pdf_to_images(pdf_path, output_dir, status_dict=None, file_key=None):

    doc = fitz.open(pdf_path)

    image_paths = []

    for page_num in range(len(doc)):

        page = doc.load_page(page_num)

        # High-resolution rendering
        pix = page.get_pixmap(
            matrix=fitz.Matrix(3, 3)
        )

        img_path = os.path.join(output_dir, f"page_{page_num+1}.png")

        pix.save(img_path)

        image_paths.append(img_path)

    if status_dict and file_key and file_key in status_dict:
        status_dict[file_key]["total_pages"] = len(image_paths)

    return image_paths

# -----------------------------------
# OCR EXTRACTION
# -----------------------------------

def extract_text(image_paths, output_dir, status_dict=None, file_key=None):

    full_text = ""

    for idx, img_path in enumerate(image_paths):

        if status_dict and file_key and file_key in status_dict:
            status_dict[file_key]["current_page"] = idx + 1
            status_dict[file_key]["status"] = "processing"

        print(f"\nProcessing Page {idx+1}")

        image = cv2.imread(img_path)

        processed = preprocess_image(image)

        temp_path = os.path.join(output_dir, f"temp_{idx}.png")

        cv2.imwrite(temp_path, processed)

        # OCR
        result = ocr.ocr(
            temp_path,
            cls=True
        )

        page_text = ""

        # Extract OCR text
        if result and result[0]:

            for line in result[0]:

                text = line[1][0]

                page_text += text + "\n"

        # PAGE HEADER
        page_header = f"[START_OF_PAGE_{idx+1}]\n"

        full_text += page_header

        # PAGE CONTENT
        full_text += page_text

        # EXTRA SPACING
        full_text += f"\n[END_OF_PAGE_{idx+1}]\n\n"

    return full_text

# -----------------------------------
# MAIN FUNCTION
# -----------------------------------

def run_extraction(pdf_path, output_base_dir, status_dict=None, file_key=None):
    pages_dir = os.path.join(output_base_dir, "pages")
    os.makedirs(pages_dir, exist_ok=True)

    print(
        f"\nSTEP 1: Converting PDF pages to images for {pdf_path}..."
    )

    image_paths = pdf_to_images(pdf_path, pages_dir, status_dict, file_key)

    print(
        "\nSTEP 2: Running OCR extraction..."
    )

    raw_text = extract_text(image_paths, pages_dir, status_dict, file_key)

    print(
        "\nSTEP 3: Cleaning extracted text..."
    )

    cleaned_text = clean_text(raw_text)

    # Use the filename of the PDF for the text file
    base_name = os.path.basename(pdf_path)
    text_filename = os.path.splitext(base_name)[0] + ".txt"
    output_path = os.path.join(output_base_dir, text_filename)

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(cleaned_text)

    print(
        "\nEXTRACTION COMPLETED SUCCESSFULLY"
    )

    print(
        f"\nSaved at:\n{output_path}"
    )

    from processor import analyze_judgment
    final_json = analyze_judgment(cleaned_text)

    if status_dict and file_key and file_key in status_dict:
        status_dict[file_key]["status"] = "completed"

    if file_key:
        try:
            from database import SessionLocal, UploadedPDF
            import json
            db = SessionLocal()
            db_pdf = db.query(UploadedPDF).filter(UploadedPDF.filename == file_key).first()
            if db_pdf:
                db_pdf.extraction_data = json.dumps(final_json)
                db.commit()
            db.close()
        except Exception as e:
            print(f"Error saving to database: {e}")

    if status_dict and file_key and file_key in status_dict:
        status_dict[file_key]["status"] = "completed"

# -----------------------------------

if __name__ == "__main__":
    run_extraction("s2.pdf", "output/s2")














# import fitz
# import cv2
# import numpy as np
# import os
# import re

# from paddleocr import PaddleOCR

# # -----------------------------------
# # LOAD OCR MODEL
# # -----------------------------------

# ocr = PaddleOCR(lang='en')

# PDF_PATH = "s2.pdf"

# # -----------------------------------
# # CREATE OUTPUT FOLDERS
# # -----------------------------------

# os.makedirs("output", exist_ok=True)
# os.makedirs("output/pages", exist_ok=True)

# # -----------------------------------
# # IMAGE PREPROCESSING
# # -----------------------------------

# def preprocess_image(image):

#     # Convert to grayscale
#     gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

#     # Remove noise
#     denoise = cv2.fastNlMeansDenoising(gray)

#     # Sharpen image
#     kernel = np.array([
#         [-1, -1, -1],
#         [-1,  9, -1],
#         [-1, -1, -1]
#     ])

#     sharpen = cv2.filter2D(denoise, -1, kernel)

#     # Adaptive threshold
#     thresh = cv2.adaptiveThreshold(
#         sharpen,
#         255,
#         cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
#         cv2.THRESH_BINARY,
#         11,
#         2
#     )

#     return thresh

# # -----------------------------------
# # CLEAN TEXT
# # -----------------------------------

# def clean_text(text):

#     # Remove extra spaces/tabs
#     text = re.sub(r'[ \t]+', ' ', text)

#     # Preserve page formatting
#     text = re.sub(r'\n{3,}', '\n\n', text)

#     # Remove OCR page numbers
#     text = re.sub(
#         r'Page\s+\d+',
#         '',
#         text,
#         flags=re.IGNORECASE
#     )

#     # Remove unwanted symbols
#     text = re.sub(r'[•●▪]', '', text)

#     return text.strip()

# # -----------------------------------
# # PDF TO IMAGE CONVERSION
# # -----------------------------------

# def pdf_to_images(pdf_path):

#     doc = fitz.open(pdf_path)

#     image_paths = []

#     for page_num in range(len(doc)):

#         page = doc.load_page(page_num)

#         # High-resolution rendering
#         pix = page.get_pixmap(
#             matrix=fitz.Matrix(3, 3)
#         )

#         img_path = (
#             f"output/pages/page_{page_num+1}.png"
#         )

#         pix.save(img_path)

#         image_paths.append(img_path)

#     return image_paths

# # -----------------------------------
# # OCR EXTRACTION
# # -----------------------------------

# def extract_text(image_paths):

#     full_text = ""

#     for idx, img_path in enumerate(image_paths):

#         print(f"\nProcessing Page {idx+1}")

#         image = cv2.imread(img_path)

#         processed = preprocess_image(image)

#         temp_path = (
#             f"output/pages/temp_{idx}.png"
#         )

#         cv2.imwrite(temp_path, processed)

#         result = ocr.ocr(temp_path)

#         page_text = ""

#         # Extract OCR text
#         for item in result:

#             texts = item.get('rec_texts', [])

#             for text in texts:

#                 page_text += text + "\n"

#         # PAGE HEADER
#         page_header = f"""

# ============================================================
# PAGE {idx+1}
# ============================================================

# """

#         full_text += page_header

#         # PAGE CONTENT
#         full_text += page_text

#         # EXTRA SPACING
#         full_text += "\n\n"

#     return full_text

# # -----------------------------------
# # MAIN FUNCTION
# # -----------------------------------

# def main():

#     print("\nSTEP 1: Converting PDF pages to images...")

#     image_paths = pdf_to_images(PDF_PATH)

#     print("\nSTEP 2: Running OCR extraction...")

#     raw_text = extract_text(image_paths)

#     print("\nSTEP 3: Cleaning extracted text...")

#     cleaned_text = clean_text(raw_text)

#     output_path = "output/extracted_text.txt"

#     with open(
#         output_path,
#         "w",
#         encoding="utf-8"
#     ) as file:

#         file.write(cleaned_text)

#     print("\nEXTRACTION COMPLETED SUCCESSFULLY")

#     print(f"\nSaved at:\n{output_path}")

# # -----------------------------------

# if __name__ == "__main__":
#     main()