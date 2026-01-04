import os
import json
import time
from google.api_core import exceptions
import docx2txt
from pdfminer.high_level import extract_text, extract_pages
from pdfminer.layout import LTImage, LTFigure
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Gemini
try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY not found in environment variables.")
        model = None
    else:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
except Exception as e:
    print(f"Error initializing Gemini: {e}")
    model = None

def extract_text_from_pdf(pdf_path):
    try:
        return extract_text(pdf_path)
    except Exception as e:
        print(f"Error reading PDF {pdf_path}: {e}")
        return ""

def pdf_contains_images(pdf_path):
    try:
        for page_layout in extract_pages(pdf_path):
            for element in page_layout:
                if isinstance(element, LTImage):
                    return True
                if isinstance(element, LTFigure):
                    for child in element:
                        if isinstance(child, LTImage):
                            return True
    except Exception as e:
        print(f"Error checking images in {pdf_path}: {e}")
    return False

def extract_text_from_docx(docx_path):
    try:
        return docx2txt.process(docx_path)
    except Exception as e:
        print(f"Error reading DOCX {docx_path}: {e}")
        return ""

def get_text_from_file(file_path):
    if not os.path.exists(file_path):
        return None
        
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    
    if ext == ".pdf":
        if pdf_contains_images(file_path):
            print(f"Skipping {file_path}: Contains images (as per policy).")
            return None
        text = extract_text_from_pdf(file_path)
    elif ext == ".docx":
        text = extract_text_from_docx(file_path)
    elif ext == ".txt":
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
        except Exception as e:
            print(f"Error reading text file: {e}")
            return None
    
    return text

def parse_resume(file_path):
    """
    Extracts structured data from a resume using OpenAI.
    """
    text = get_text_from_file(file_path)
    if not text:
        return None

    if not model:
        print("Gemini model not initialized.")
        return None

    print(f"Parsing {os.path.basename(file_path)} with Gemini...")

    system_prompt = """
    You are an expert resume parser. Extract the following information from the resume text provided.
    Return a valid JSON object with the following keys:
    - name: (string) Candidate's full name
    - email: (string) Email address
    - skills: (list of strings) Technical and professional skills
    - education: (list of objects) { degree, institution, year }
    - internships: (list of objects) { role, company, duration, description }
    - courses_completed: (list of strings) Certifications or courses
    - experience: (list of objects) { role, company, duration, description }
    - summary: (string) A brief professional summary
    
    If a field is not found, leave it as null or empty list.
    """

    retries = 3
    for attempt in range(retries):
        try:
            # Gemini 1.5 supports system instructions usually via the model init or just prepending.
            # For simplicity and compatibility, we'll combine system prompt and user content, 
            # or use system_instruction if initializing a new model instance.
            # But here we initialized global model. We can just prepend instructions.
            
            full_prompt = f"{system_prompt}\n\nRESUME TEXT:\n{text}"

            response = model.generate_content(
                full_prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            
            content = response.text
            data = json.loads(content)
            data['raw_text'] = text # Keep raw text for reference
            return data

        except exceptions.ResourceExhausted as e:
            wait_time = (attempt + 1) * 20
            print(f"Quota exceeded, waiting {wait_time}s... (Attempt {attempt+1}/{retries})")
            time.sleep(wait_time)
        except Exception as e:
            if "429" in str(e):
                 wait_time = (attempt + 1) * 10
                 print(f"Quota exceeded (429), waiting {wait_time}s... (Attempt {attempt+1}/{retries})")
                 time.sleep(wait_time)
            else:
                print(f"Error calling Gemini API for parsing: {e}")
                return None
    
    return None

