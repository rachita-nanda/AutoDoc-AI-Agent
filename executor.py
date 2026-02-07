import os
import re
import pdfplumber
import pytesseract
from pdf2image import convert_from_path
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

#path to poppler binaries are req for pdf2image on windows
POPPLER_PATH = r"C:\Users\RACHITA\Downloads\Release-25.12.0-0\poppler-25.12.0\Library\bin"

#tesseract path-for ocr on scanned pdfs
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

class Executor:
    def __init__(self, max_retries=2):
        self.max_retries = max_retries

        #loading flan-t5 model for summarization and polishing our stuff
        try:
            self.tokenizer = AutoTokenizer.from_pretrained("google/flan-t5-base")
            self.model = AutoModelForSeq2SeqLM.from_pretrained("google/flan-t5-base")
            print("✅ llm model loaded successfully")
        except Exception as e:
            # if model fails to load, keep it as none so app doesn't crash
            print("❌ llm load failed:", e)
            self.tokenizer = None
            self.model = None

    #ocr pdf
    #this will be usen whn normal text extraction fails
    def ocr_pdf(self, pdf_path):
        text = ""

        #convert pdf pages into images using poppler
        images = convert_from_path(
            pdf_path,
            poppler_path=POPPLER_PATH
        )

        #running tesseract ocr on each img
        for img in images:
            text += pytesseract.image_to_string(img) + "\n"

        return text

    #clean text 
    #removes extra dots, underscores nd spacing
    def clean_text(self, text):
        text = re.sub(r'[\.\_]{3,}', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    #summarize our pdfs
    def summarize_pdf(self, pdf_name):
        path = os.path.join("data", pdf_name)
        text = ""

        #first try to extract text normally using pdfplumber
        try:
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            print(f" pdf read error for {pdf_name}: {e}")

        #if very little text found fallback to ocr
        if len(text.strip().split()) < 50:
            print(f"📷 using ocr for {pdf_name}")
            text = self.ocr_pdf(path)

        #cln nd trim text to avoid model overloading
        text = self.clean_text(text)
        text = text[:2000]  # safety limit

        #if model is not loaded will just return warning
        if not self.tokenizer or not self.model:
            return f" llm not loaded."

        #will try summarization with retry logic
        for attempt in range(1, self.max_retries + 1):
            try:
                prompt = f"Summarize the following document:\n{text}"
                inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True)
                outputs = self.model.generate(**inputs, max_new_tokens=150)
                summary = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

                # only accept summary if it's not too short
                if len(summary.split()) > 20:
                    return summary
            except Exception as e:
                print(f" llm error on attempt {attempt}:", e)

        return f"could not summarize {pdf_name} properly."

    #execute step-for app.py
    #this decides what function to run for each step
    def execute(self, step):
        if "summarize" in step.lower():
            pdf_name = step.replace("Summarize", "").strip()
            return self.summarize_pdf(pdf_name)
        elif "combine" in step.lower():
            return "All summaries combined into final report."
        return "Step completed."

    #polishing report
    #will improves the raw combined report into structured format
    def polish_report(self, raw_text):
        if not self.tokenizer or not self.model:
            return raw_text

        #split sections using markdown style headings
        sections = raw_text.split("### ")
        polished_sections = []

        for section in sections:
            if not section.strip():
                continue

            lines = section.strip().split("\n", 1)
            title = lines[0].strip()
            body = lines[1] if len(lines) > 1 else ""

            # prompt for making report clean and readable
            prompt = f"""
You are a professional technical report writer.

Rewrite the following content into a clean, structured summary.

Rules:
- Start with heading: "{title} – Summary"
- Use bullet points
- Group related topics
- Keep key technical concepts
- Remove noise and repetition
- Be concise and readable

CONTENT:
{body}
"""
            try:
                inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024)
                outputs = self.model.generate(**inputs, max_new_tokens=300)
                polished = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
                polished_sections.append(polished)
            except Exception as e:
                print(" polishing failed:", e)
                polished_sections.append(f"{title} – Summary\n{body}")

        return "\n\n".join(polished_sections)

    #draft email
    #creating a professional email body using the report content
    def draft_email(self, report_text):
        if not self.tokenizer or not self.model:
            return f"Email draft:\n{report_text[:500]}..."

        prompt = f"""
Write a professional email to share the following report with stakeholders.
Keep it concise, polite, and highlight key points:

{report_text}
"""
        try:
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024)
            outputs = self.model.generate(**inputs, max_new_tokens=200)
            email_body = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            return email_body
        except Exception as e:
            print(" failed to draft email:", e)
            return report_text[:500] + "..."
