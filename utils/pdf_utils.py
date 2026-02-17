from fpdf import FPDF
import os

class AttendanceReportPDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'SmartAttend.AI - Attendance Report', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def generate_student_report_pdf(student_name, usn, report_data, output_path):
    pdf = AttendanceReportPDF()
    pdf.add_page()
    
    # Student Info
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, f'Student Name: {student_name}', 0, 1)
    pdf.cell(0, 10, f'USN: {usn}', 0, 1)
    pdf.ln(5)
    
    # Table Header
    pdf.set_fill_color(139, 92, 246) # Primary color
    pdf.set_text_color(255, 255, 255)
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(80, 10, 'Subject', 1, 0, 'C', True)
    pdf.cell(40, 10, 'Attendance (%)', 1, 0, 'C', True)
    pdf.cell(40, 10, 'Status', 1, 1, 'C', True)
    
    # Table Content
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Arial', '', 10)
    for row in report_data:
        pdf.cell(80, 10, str(row['subject']), 1)
        pdf.cell(40, 10, f"{row['percentage']}%", 1, 0, 'C')
        
        status_color = (16, 185, 129) if row['status'] == 'Good' else (244, 63, 94)
        pdf.set_text_color(*status_color)
        pdf.cell(40, 10, str(row['status']), 1, 1, 'C')
        pdf.set_text_color(0, 0, 0)
        
    pdf.output(output_path)
    return output_path
