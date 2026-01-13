import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile
from fastapi import UploadFile
import uuid
# Library imports
import pypdf
from docx import Document
from pptx import Presentation

UPLOAD_DIR = Path("uploads")

def save_upload_file(upload_file: UploadFile) -> Path:
    file_id = str(uuid.uuid4())
    # Create a safe filename
    suffix = Path(upload_file.filename).suffix
    file_path = UPLOAD_DIR / f"{file_id}{suffix}"
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
        
    return file_path

def extract_text_from_pdf(path: Path) -> str:
    text = ""
    try:
        reader = pypdf.PdfReader(path)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    except Exception as e:
        print(f"Error reading PDF {path}: {e}")
        return "[Error reading PDF]"
    return text

def extract_text_from_docx(path: Path) -> str:
    text = ""
    try:
        doc = Document(path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error reading DOCX {path}: {e}")
        return "[Error reading DOCX]"
    return text

def extract_text_from_pptx(path: Path) -> str:
    text = ""
    try:
        prs = Presentation(path)
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + "\n"
    except Exception as e:
        print(f"Error reading PPTX {path}: {e}")
        return "[Error reading PPTX]"
    return text

def process_file_content(path: Path, content_type: str) -> str:
    # Basic mime type check or extension check
    ext = path.suffix.lower()
    
    if "pdf" in content_type or ext == ".pdf":
        return extract_text_from_pdf(path)
    if "word" in content_type or "officedocument" in content_type or ext == ".docx":
        return extract_text_from_docx(path)
    if "presentation" in content_type or "powerpoint" in content_type or ext == ".pptx":
        return extract_text_from_pptx(path)
    
    # Text file fallback
    if ext in [".txt", ".md", ".json"]:
        try:
            return path.read_text(encoding="utf-8")
        except:
             pass
             
    return "[Unsupported file type for text extraction]"
