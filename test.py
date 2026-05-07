import fitz
import cv2
import numpy as np
import os
import re

from paddleocr import PaddleOCR

# -----------------------------------
# LOAD OCR MODEL
# -----------------------------------

ocr = PaddleOCR(lang='en')

PDF_PATH = "s2.pdf"

# -----------------------------------
# CREATE OUTPUT FOLDERS
# -----------------------------------

os.makedirs("output", exist_ok=True)
os.makedirs("output/pages", exist_ok=True)

# -----------------------------------
# IMAGE PREPROCESSING
# -----------------------------------

def preprocess_image(image):

    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Remove noise
    denoise = cv2.fastNlMeansDenoising(gray)

    # Sharpen image
    kernel = np.array([
        [-1,-1,-1],
        [-1, 9,-1],
        [-1,-1,-1]
    ])

    sharpen = cv2.filter2D(denoise, -1, kernel)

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
    text = re.sub(r'[ \t]+', ' ', text)

    # Remove multiple blank lines
    text = re.sub(r'\n+', '\n', text)

    # Remove page numbers
    text = re.sub(r'Page\s+\d+', '', text, flags=re.IGNORECASE)

    # Remove symbols
    text = re.sub(r'[•●▪]', '', text)

    # Join broken lines
    text = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)

    return text.strip()

# -----------------------------------
# PDF TO IMAGE CONVERSION
# -----------------------------------

def pdf_to_images(pdf_path):

    doc = fitz.open(pdf_path)

    image_paths = []

    for page_num in range(len(doc)):

        page = doc.load_page(page_num)

        # High resolution rendering
        pix = page.get_pixmap(matrix=fitz.Matrix(3, 3))

        img_path = f"output/pages/page_{page_num+1}.png"

        pix.save(img_path)

        image_paths.append(img_path)

    return image_paths

# -----------------------------------
# OCR EXTRACTION
# -----------------------------------

def extract_text(image_paths):

    full_text = ""

    for idx, img_path in enumerate(image_paths):

        print(f"\nProcessing Page {idx+1}")

        image = cv2.imread(img_path)

        processed = preprocess_image(image)

        temp_path = f"output/pages/temp_{idx}.png"

        cv2.imwrite(temp_path, processed)

        result = ocr.predict(temp_path)

        page_text = ""

        for item in result:

            texts = item.get('rec_texts', [])

            for text in texts:

                page_text += text + "\n"

        # CLEAR PAGE HEADER
        page_header = f"""\n
############################################################
########################\n PAGE {idx+1} \n########################
############################################################
\n
"""

        full_text += page_header

        full_text += page_text

        full_text += "\n\n"

    return full_text
# -----------------------------------
# MAIN FUNCTION
# -----------------------------------

def main():

    print("\nSTEP 1: Converting PDF pages to images...")

    image_paths = pdf_to_images(PDF_PATH)

    print("\nSTEP 2: Running OCR extraction...")

    raw_text = extract_text(image_paths)

    print("\nSTEP 3: Cleaning extracted text...")

    cleaned_text = clean_text(raw_text)

    output_path = "output/extracted_text.txt"

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(cleaned_text)

    print("\nEXTRACTION COMPLETED SUCCESSFULLY")

    print(f"\nSaved at:\n{output_path}")

# -----------------------------------

if __name__ == "__main__":
    main()