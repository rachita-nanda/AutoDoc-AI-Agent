import os
from fpdf import FPDF
from docx import Document
from pptx import Presentation

#this class is used to export the final report in pdf, docx and pptx
class Aggregator:
    def __init__(self):
        pass

    #pdf export step
    def export_pdf(self, memory_data, filename="final_report.pdf"):
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font("Arial", size=12)

        #add each step title and content into pdf
        for key, value in memory_data.items():
            pdf.set_font("Arial", 'B', 14)
            pdf.multi_cell(0, 8, key.upper())
            pdf.set_font("Arial", size=12)
            pdf.multi_cell(0, 6, value)
            pdf.ln(5)

        pdf.output(filename)
        print(f" pdf report saved as {filename}")

    #docx export will hppn here
    def export_docx(self, memory_data, filename="final_report.docx"):
        doc = Document()

        #add each step as heading and content as paragraph
        for key, value in memory_data.items():
            doc.add_heading(key.upper(), level=1)
            doc.add_paragraph(value)

        doc.save(filename)
        print(f" docx report saved as {filename}")

    #pptx export
    def export_pptx(self, memory_data, filename="final_report.pptx"):
        prs = Presentation()

        #add each step as a new slide with title and content
        for key, value in memory_data.items():
            slide = prs.slides.add_slide(prs.slide_layouts[1])  #title + content layout
            slide.shapes.title.text = key.upper()
            slide.placeholders[1].text = value[:800]  #limiting text so slide will look minimal nd clean
        prs.save(filename)
        print(f" pptx report saved as {filename}")
