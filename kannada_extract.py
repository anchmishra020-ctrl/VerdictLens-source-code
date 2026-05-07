
import os
import fitz
import cv2
import numpy as np
import pytesseract
import re

# -----------------------------------
# TESSERACT PATH
# -----------------------------------

import platform
if platform.system() == "Windows":
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
else:
    pytesseract.pytesseract.tesseract_cmd = "tesseract"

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

    # Remove extra spaces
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

    # Remove weird symbols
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

def extract_kannada_text(image_paths, output_dir, status_dict=None, file_key=None):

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

        # Kannada OCR
        text = pytesseract.image_to_string(
            processed,
            lang='kan'
        )

        # PAGE HEADER
        page_header = f"[START_OF_PAGE_{idx+1}]\n"

        full_text += page_header

        # PAGE CONTENT
        full_text += text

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
        "\nSTEP 2: Running Kannada OCR..."
    )

    raw_text = extract_kannada_text(image_paths, pages_dir, status_dict, file_key)

    print(
        "\nSTEP 3: Cleaning extracted text..."
    )

    cleaned_text = clean_text(raw_text)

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
        "\nKANNADA EXTRACTION COMPLETED SUCCESSFULLY"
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
    run_extraction("kanaa.pdf", "output/kanaa")


















# import fitz
# import cv2
# import numpy as np
# import pytesseract
# import os
# import re

# # -----------------------------------
# # TESSERACT PATH
# # -----------------------------------

# pytesseract.pytesseract.tesseract_cmd = (
#     r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# )

# PDF_PATH = "kanaa.pdf"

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

#     # Noise removal
#     denoise = cv2.fastNlMeansDenoising(gray)

#     # Sharpening
#     kernel = np.array([
#         [-1,-1,-1],
#         [-1, 9,-1],
#         [-1,-1,-1]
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

#     # Remove extra spaces
#     text = re.sub(r'[ \t]+', ' ', text)

#     # Remove multiple new lines
#     text = re.sub(r'\n+', '\n', text)

#     # Remove weird bullets
#     text = re.sub(r'[•●▪]', '', text)

#     return text.strip()

# # -----------------------------------
# # PDF TO IMAGES
# # -----------------------------------

# def pdf_to_images(pdf_path):

#     doc = fitz.open(pdf_path)

#     image_paths = []

#     for page_num in range(len(doc)):

#         page = doc.load_page(page_num)

#         # High quality rendering
#         pix = page.get_pixmap(matrix=fitz.Matrix(3, 3))

#         img_path = (
#             f"output/pages/page_{page_num+1}.png"
#         )

#         pix.save(img_path)

#         image_paths.append(img_path)

#     return image_paths

# # -----------------------------------
# # OCR EXTRACTION
# # -----------------------------------

# def extract_kannada_text(image_paths):

#     full_text = ""

#     for idx, img_path in enumerate(image_paths):

#         print(f"\nProcessing Page {idx+1}")

#         image = cv2.imread(img_path)

#         processed = preprocess_image(image)

#         temp_path = (
#             f"output/pages/temp_{idx}.png"
#         )

#         cv2.imwrite(temp_path, processed)

#         text = pytesseract.image_to_string(
#             processed,
#             lang='kan'
#         )

#         full_text += (
#         "\n\n"
#         + "=" * 60
#         + f"\nPAGE {idx+1}\n"
#         + "=" * 60
#         + "\n\n"
#     )

#         full_text += text

#         full_text += "\n\n"

#     return full_text

# # -----------------------------------
# # MAIN FUNCTION
# # -----------------------------------

# def main():

#     print("\nSTEP 1: Converting PDF pages to images...")

#     image_paths = pdf_to_images(PDF_PATH)

#     print("\nSTEP 2: Running Kannada OCR...")

#     raw_text = extract_kannada_text(image_paths)

#     print("\nSTEP 3: Cleaning extracted text...")

#     cleaned_text = clean_text(raw_text)

#     output_path = "output/kannada_text.txt"

#     with open(
#         output_path,
#         "w",
#         encoding="utf-8"
#     ) as file:

#         file.write(cleaned_text)

#     print("\nKANNADA EXTRACTION COMPLETED")

#     print(f"\nSaved at:\n{output_path}")

# # -----------------------------------

# if __name__ == "__main__":
#     main()