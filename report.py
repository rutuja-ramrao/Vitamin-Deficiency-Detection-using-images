from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from datetime import datetime
import os

def generate_report(file_path, prediction, confidence, suggestion, username):
    pdf_name = f"static/reports/report_{int(datetime.now().timestamp())}.pdf"
    os.makedirs("static/reports", exist_ok=True)

    c = canvas.Canvas(pdf_name, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 22)
    c.drawString(50, height - 60, "VitScan AI - Analysis Report")

    c.setFont("Helvetica", 14)
    c.drawString(50, height - 100, f"User: {username}")
    c.drawString(50, height - 120, f"Date: {datetime.now().strftime('%d-%m-%Y %H:%M')}")

    # Insert image
    try:
        img = ImageReader(file_path)
        c.drawImage(img, 50, height - 430, width=250, height=250, preserveAspectRatio=True)
    except:
        pass

    # Prediction Details
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, height - 470, f"Prediction: {prediction}")

    c.setFont("Helvetica", 14)
    c.drawString(50, height - 500, f"Confidence: {confidence}%")

    # Suggestion
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 540, "Dietary Suggestion:")
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 560, suggestion)

    c.save()
    return pdf_name
