from markdown_pdf import MarkdownPdf
from markdown_pdf import Section
from docx import Document
from config.settings import OUTPUT_DIR
import os

def create_pdf(text, user_id):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filename = os.path.join(OUTPUT_DIR, f"{user_id}_updated_resume.pdf")

    pdf = MarkdownPdf(toc_level=0)
    pdf.add_section(Section(text, toc=False))
    pdf.save(filename)
    return filename

def create_docx(text, user_id):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filename = os.path.join(OUTPUT_DIR, f"{user_id}_updated_resume.docx")

    doc = Document()
    for line in text.split("\n"):
        doc.add_paragraph(line)

    doc.save(filename)
    return filename