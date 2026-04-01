import os
import pdfplumber
import pytesseract
from PIL import Image
import requests
from bs4 import BeautifulSoup
from werkzeug.utils import secure_filename

# If the user has explicitly defined a tesseract path in .env, use it
from dotenv import load_dotenv
load_dotenv()
if os.getenv("TESSERACT_CMD"):
    pytesseract.pytesseract.tesseract_cmd = os.getenv("TESSERACT_CMD")

def clean_text(text, max_chars=15000):
    """Clean and optionally truncate the text to prevent token explosion."""
    if not text:
        return ""
    text = " ".join(text.split())
    if len(text) > max_chars:
        # truncate safely appending an ellipsis
        text = text[:max_chars] + "... [Text truncated due to length]"
    return text

def extract_from_pdf(file_path):
    """Extracts text from a locally saved PDF file."""
    text_content = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                extracted = page.extract_text()
                if extracted:
                    text_content.append(extracted)
        return clean_text("\n".join(text_content))
    except Exception as e:
        print(f"Error parsing PDF: {e}")
        return None

def extract_from_image(file_path, lang_code='en'):
    """Extracts text from an image utilizing OCR via pytesseract."""
    
    # 1. Define all possible Tesseract codes for our supported regional languages
    tess_target_langs = {'eng', 'hin', 'mar', 'guj', 'pan', 'spa', 'fra'}
    
    try:
        # 2. Get the list of installed languages from the local Tesseract engine
        installed_langs = set(pytesseract.get_languages())
        available_targets = tess_target_langs.intersection(installed_langs)
        
        if not available_targets:
            tess_lang = 'eng'
        else:
            # Sort so 'eng' is primary/first, with the rest appended
            sorted_targets = sorted(list(available_targets), key=lambda x: (x != 'eng', x))
            tess_lang = "+".join(sorted_targets)
            
        print(f"Dynamically gathered OCR languages: {tess_lang}")
    except Exception as e:
        print("Warning: Could not fetch Tesseract languages. Defaulting to 'eng'. Error:", e)
        tess_lang = 'eng'

    try:
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image, lang=tess_lang)
        cleaned = clean_text(text)
        
        if not cleaned:
            tess_lang_map = {'en': 'eng', 'hi': 'hin', 'mr': 'mar', 'gu': 'guj', 'pa': 'pan', 'es': 'spa', 'fr': 'fra'}
            requested_tess_lang = tess_lang_map.get(lang_code, 'eng')
            if requested_tess_lang not in tess_lang:
                return f"ERROR: The '{requested_tess_lang}' language pack is missing from Tesseract. Please install '{requested_tess_lang}.traineddata' to scan this document."
            return "ERROR: No readable text was found. Tesseract OCR often struggles with handwriting or low-quality images."
            
        return cleaned
    except Exception as e:
        error_msg = str(e).lower()
        print(f"OCR Error with lang {tess_lang}: {str(e)}")
        
        # Absolute fallback to English if unexpected failure
        if "failed loading language" in error_msg and tess_lang != 'eng':
            try:
                print(f"Falling back to base English OCR...")
                text = pytesseract.image_to_string(image, lang='eng')
                return clean_text(text)
            except Exception as e2:
                pass

        if "tesseract is not installed" in error_msg:
            return "ERROR: Tesseract engine not found. Please follow the instructions in the implementation plan to set up Tesseract-OCR."
        return None

def extract_from_url(url):
    """Extracts body text from an arbitrary URL via BeautifulSoup."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        res = requests.get(url, headers=headers, timeout=10)
        res.raise_for_status()
        
        soup = BeautifulSoup(res.text, 'html.parser')
        
        # Kill all script and style elements
        for script in soup(["script", "style"]):
            script.extract()
            
        # Get text
        text = soup.get_text()
        
        return clean_text(text)
    except Exception as e:
        print(f"Error parsing URL: {e}")
        return None

def handle_upload(file=None, url=None, upload_folder='uploads'):
    """Unified handler to dispatch extraction based on input provided."""
    # Ensure upload folder exists
    os.makedirs(upload_folder, exist_ok=True)
    
    if url:
        return extract_from_url(url)
    
    if file and file.filename != '':
        filename = secure_filename(file.filename)
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)
        
        ext = os.path.splitext(filename)[1].lower()
        if ext == '.pdf':
            text = extract_from_pdf(file_path)
        elif ext in ['.png', '.jpg', '.jpeg']:
            text = extract_from_image(file_path)
        else:
            text = None
            
        # Optionally, delete the file after parsing if not needed to store persistently
        # if os.path.exists(file_path):
        #     os.remove(file_path)
            
        return text
        
    return None
