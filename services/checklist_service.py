import io
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

class ChecklistService:
    CHECKLIST_TEMPLATES = {
        "cashless": {
            "title": "Cashless Claim Document Checklist",
            "items": [
                {"name": "Insurance Health Card / Policy Copy", "description": "Mandatory to verify coverage eligibility at the network desk."},
                {"name": "Govt Photo ID Proof", "description": "Aadhar Card, PAN Card, Passport, or Driving License of the patient."},
                {"name": "Doctor's Prescription & Consultation Notes", "description": "Written recommendation suggesting hospitalization or specific treatment."},
                {"name": "Pre-Authorization Request Form", "description": "Form filled and signed by both the policyholder and treating doctor/hospital desk."},
                {"name": "Diagnostic Reports", "description": "X-rays, blood reports, or MRI scans confirming the illness diagnosis."}
            ]
        },
        "reimbursement": {
            "title": "Reimbursement Claim Document Checklist",
            "items": [
                {"name": "Claim Form Part A & B", "description": "Part A filled by user, Part B signed and stamped by the hospital administration."},
                {"name": "Original Discharge Summary", "description": "Must outline patient history, diagnosis, treatment, and condition at discharge."},
                {"name": "Original Hospital Main Bills & Receipts", "description": "Itemized hospital final bill with official payment receipts/stamps."},
                {"name": "Original Pharmacy Bills & Prescriptions", "description": "Bills matching the medicine listings in the discharge summary/prescriptions."},
                {"name": "All Original Diagnostic Reports & Film scans", "description": "Pathology, radiology, and ECG reports confirming medical diagnosis."},
                {"name": "Cancelled Cheque or Bank Passbook copy", "description": "Required to transfer the approved claim directly to your bank account."}
            ]
        },
        "hospitalization": {
            "title": "General Hospitalization Document Checklist",
            "items": [
                {"name": "Doctor's Consultation Slip", "description": "Advising admission for observation or active medical management."},
                {"name": "Insurance Card & Premium Receipt", "description": "Ensures the policy is currently active with active benefits."},
                {"name": "Patient ID and Address Proof", "description": "Necessary for hospital KYC registry."},
                {"name": "Prior Medical Treatment Logs", "description": "Medical files of past illnesses/treatments to trace pre-existing factors."}
            ]
        },
        "surgery": {
            "title": "Surgical Claims Document Checklist",
            "items": [
                {"name": "Surgeon Consultation & Advice Note", "description": "Recommending surgical intervention with details of the surgical procedure."},
                {"name": "Diagnostic Scans and Reports", "description": "MRI, CT Scans, Ultrasounds, or X-rays justifying the surgical procedure."},
                {"name": "Anesthesia Pre-Operative Checkup (PAC) Form", "description": "Clearance document from the anesthesiologist prior to operation."},
                {"name": "Operation Theatre (OT) Notes Summary", "description": "Signed summary of surgical actions taken, issued post-surgery."},
                {"name": "Implants Invoice & Sticker", "description": "Sticker/invoice of implants like stents, mesh, or pacemakers if used."}
            ]
        },
        "emergency": {
            "title": "Emergency Claim Document Checklist",
            "items": [
                {"name": "Emergency Admission Note / MLC", "description": "Medico-Legal Case (MLC) report if admission is due to a road accident."},
                {"name": "Govt Photo ID", "description": "Aadhar Card or PAN Card for immediate record entry."},
                {"name": "Immediate First Aid and Treatment Summary", "description": "Summary of actions taken in casualty ward prior to admission."},
                {"name": "Active Health Insurance Card", "description": "For immediate cashless admission request in emergency network ICU."}
            ]
        }
    }

    @classmethod
    def get_checklist(cls, category):
        """Retrieves checklist title and items for a given category."""
        return cls.CHECKLIST_TEMPLATES.get(category, cls.CHECKLIST_TEMPLATES["cashless"])

    @classmethod
    def generate_pdf(cls, category):
        """
        Generates a beautiful ReportLab PDF stream for the document checklist.
        Returns bytes of the PDF.
        """
        checklist = cls.get_checklist(category)
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )
        
        styles = getSampleStyleSheet()
        
        # Custom styles to fit the project's aesthetics
        title_style = ParagraphStyle(
            name='DocTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=20,
            leading=24,
            textColor=colors.HexColor('#0d6efd'), # Bootstrap primary blue
            spaceAfter=15
        )
        
        item_title_style = ParagraphStyle(
            name='ItemTitle',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=11,
            leading=14,
            textColor=colors.HexColor('#1f2937')
        )
        
        item_desc_style = ParagraphStyle(
            name='ItemDesc',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor('#4b5563')
        )
        
        story = []
        
        # Header title
        story.append(Paragraph(checklist["title"], title_style))
        story.append(Spacer(1, 10))
        
        # Intro paragraph
        intro_text = (
            "Please ensure you gather the following documents before submitting your claim. "
            "Having these items ready minimizes claim rejections and delays in processing."
        )
        story.append(Paragraph(intro_text, item_desc_style))
        story.append(Spacer(1, 20))
        
        # Table of items
        table_data = []
        # Header Row
        table_data.append([
            Paragraph("<b>Document Name</b>", item_title_style),
            Paragraph("<b>Requirements / Description</b>", item_title_style)
        ])
        
        for idx, item in enumerate(checklist["items"], 1):
            doc_name = f" {idx}. {item['name']}"
            table_data.append([
                Paragraph(doc_name, item_title_style),
                Paragraph(item["description"], item_desc_style)
            ])
            
        t = Table(table_data, colWidths=[200, 320])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f3f4f6')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e7eb')),
        ]))
        
        story.append(t)
        
        # Footer notice
        story.append(Spacer(1, 30))
        notice_style = ParagraphStyle(
            name='Notice',
            parent=item_desc_style,
            fontName='Helvetica-Oblique',
            textColor=colors.HexColor('#9ca3af')
        )
        story.append(Paragraph("Disclaimer: This checklist is generated as an assistance tool. Specific insurance policies might request extra documentation depending on individual cases.", notice_style))
        
        doc.build(story)
        pdf_data = buffer.getvalue()
        buffer.close()
        
        return pdf_data
