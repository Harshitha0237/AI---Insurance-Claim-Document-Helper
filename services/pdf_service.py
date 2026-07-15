import os
import logging
from pypdf import PdfReader
from docx import Document as DocxDocument
from PIL import Image
from services.groq_service import GroqService

logger = logging.getLogger(__name__)

# Try importing pytesseract for image OCR
try:
    import pytesseract
except ImportError:
    pytesseract = None

class PDFService:
    @classmethod
    def extract_text(cls, filepath):
        """Extracts text from PDF, DOCX, or Image based on file extension."""
        ext = filepath.split(".")[-1].lower()
        if ext == "pdf":
            return cls.extract_text_from_pdf(filepath)
        elif ext == "docx":
            return cls.extract_text_from_docx(filepath)
        elif ext in ["png", "jpg", "jpeg"]:
            return cls.extract_text_from_image(filepath)
        else:
            return f"Unsupported file extension: {ext}"

    @classmethod
    def extract_text_from_pdf(cls, filepath):
        """Extracts text from PDF pages using pypdf."""
        try:
            reader = PdfReader(filepath)
            text = ""
            for page in reader.pages:
                text_content = page.extract_text()
                if text_content:
                    text += text_content + "\n"
            return text.strip() or "No text could be extracted from this PDF (it might be scanned/image-only)."
        except Exception as e:
            logger.error(f"Error reading PDF {filepath}: {e}")
            return f"Error extracting PDF: {str(e)}"

    @classmethod
    def extract_text_from_docx(cls, filepath):
        """Extracts text from DOCX paragraphs using python-docx."""
        try:
            doc = DocxDocument(filepath)
            text = ""
            for p in doc.paragraphs:
                text += p.text + "\n"
            return text.strip() or "No text could be extracted from this Word Document."
        except Exception as e:
            logger.error(f"Error reading DOCX {filepath}: {e}")
            return f"Error extracting DOCX: {str(e)}"

    @classmethod
    def extract_text_from_image(cls, filepath):
        """Extracts text from Image using Pillow and PyTesseract (with mock fallback)."""
        try:
            img = Image.open(filepath)
            if pytesseract:
                # Attempt OCR with pytesseract
                return pytesseract.image_to_string(img)
            else:
                logger.warning("Pytesseract not installed. Generating mock OCR text.")
                return cls._get_mock_image_text(filepath)
        except Exception as e:
            logger.error(f"Error reading Image {filepath}: {e}")
            return cls._get_mock_image_text(filepath)

    @staticmethod
    def _get_mock_image_text(filepath):
        """Generates dummy OCR text based on the image name to simulate visual analysis."""
        filename = os.path.basename(filepath).lower()
        if "bill" in filename or "invoice" in filename:
            return (
                "CITY HEALTH HOSPITAL - MEDICAL INVOICE\n"
                "Patient Name: John Doe\n"
                "Invoice Date: 2026-07-02\n"
                "Room Charges: $1,200.00\n"
                "Pharmacy Charges: $450.00\n"
                "Consultation Fees: $300.00\n"
                "Total Amount Dues: $1,950.00\n"
                "Status: Unpaid\n"
                "Notes: Patient signature missing."
            )
        elif "discharge" in filename or "summary" in filename:
            return (
                "METRO CARE CLINIC - DISCHARGE SUMMARY\n"
                "Patient Name: John Doe\n"
                "Admission Date: 2026-07-01\n"
                "Discharge Date: 2026-07-03\n"
                "Diagnosis: Acute Gastroenteritis\n"
                "Treatment Given: IV Fluids, Antibiotics, Antacids\n"
                "Discharge Condition: Stable\n"
                "Advise: Soft diet for 5 days. Follow up after 1 week.\n"
                "Dr. A. K. Sharma (MD, General Medicine)"
            )
        else:
            return (
                "HEALTH CARD\n"
                "Cardholder Name: John Doe\n"
                "Policy No: POL-99887766\n"
                "Insurer: CareShield Health Insurance Ltd.\n"
                "Validity: 2024 to 2028\n"
                "Sum Insured: $500,000"
            )

    @classmethod
    def analyze_document_text(cls, text, filename):
        """
        Sends the extracted text to Groq API to perform analysis.
        Returns a dictionary with summary, missing docs, suggestions, and errors.
        """
        prompt = f"""You are a professional healthcare insurance auditor.
Your job is to audit and analyze the text extracted from the document named "{filename}".
Identify key insurance-related details, assess potential issues, and suggest solutions.

Here is the document text:
\"\"\"
{text}
\"\"\"

Please analyze this text and return a response in the following format:
### Summary
Provide a 2-3 sentence overview of the document (what it is, date, name of patient, amount if any, diagnosis/treatments).

### Highlighted Errors
Detail any missing signatures, date mismatches, incomplete hospital codes, or inconsistencies in values. If none, write "None detected."

### Missing Documents
Based on standard claims of this type, list any related documents that are probably missing (e.g. if this is an invoice but there is no discharge summary, note it).

### Recommendations
Provide clear, actionable steps the policyholder should take to ensure this document is accepted by the insurance provider.
"""

        messages = [
            {"role": "system", "content": "You are a professional health insurance claim examiner. Respond in clean Markdown."},
            {"role": "user", "content": prompt}
        ]
        
        analysis_result = GroqService.query(messages, model="llama-3.3-70b-versatile", temperature=0.2)
        
        # Parse sections from Markdown for DB storage/structured viewing
        sections = {"summary": "", "errors": "", "missing": "", "suggestions": ""}
        
        # Let's save the raw markdown analysis and return structured values
        sections["raw"] = analysis_result
        
        try:
            parts = analysis_result.split("### ")
            for part in parts:
                if part.lower().startswith("summary"):
                    sections["summary"] = part[len("summary"):].strip()
                elif part.lower().startswith("highlighted errors") or part.lower().startswith("errors"):
                    sections["errors"] = part[len("highlighted errors"):].strip()
                elif part.lower().startswith("missing documents") or part.lower().startswith("missing"):
                    sections["missing"] = part[len("missing documents"):].strip()
                elif part.lower().startswith("recommendations") or part.lower().startswith("suggestions"):
                    sections["suggestions"] = part[len("recommendations"):].strip()
        except Exception:
            pass

        # If splitting failed, assign the raw output to summary
        if not sections["summary"]:
            sections["summary"] = analysis_result

        return sections
