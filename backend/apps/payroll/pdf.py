"""PDF payslip generation utility using ReportLab."""

import calendar
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from apps.payroll.models import PayrollRecord


def build_payslip_pdf(record: PayrollRecord) -> bytes:
    """Render an A4 PDF payslip for a PayrollRecord and return raw PDF bytes."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )
    styles = getSampleStyleSheet()
    month_label = f"{calendar.month_name[record.pay_period_month]} {record.pay_period_year}"
    currency = record.salary_structure.currency

    elements = [
        Paragraph("Smart HR & Employee Management System", styles["Title"]),
        Paragraph(f"Employee Payslip — {month_label}", styles["Heading2"]),
        Spacer(1, 12),
    ]

    info_table = Table(
        [
            ["Employee Name", record.employee.full_name, "Employee ID", record.employee.employee_code],
            ["Department", record.employee.department.name, "Designation", record.employee.designation.title],
            ["Pay Period", month_label, "Status", record.get_payment_status_display()],
            ["Working Days", str(record.working_days), "Payable Days", str(record.payable_days)],
        ],
        colWidths=[35 * mm, 50 * mm, 35 * mm, 50 * mm],
    )
    info_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f1f5f9")),
                ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#f1f5f9")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.extend([info_table, Spacer(1, 18)])

    salary_table = Table(
        [
            ["Component", f"Amount ({currency})"],
            ["Basic Salary", f"{record.basic_salary:,.2f}"],
            ["Allowances", f"{record.allowances:,.2f}"],
            ["Gross Salary", f"{record.gross_salary:,.2f}"],
            ["Deductions", f"{record.total_deductions:,.2f}"],
            ["Net Salary", f"{record.net_salary:,.2f}"],
        ],
        colWidths=[110 * mm, 60 * mm],
    )
    salary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563eb")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#eff6ff")),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("ALIGN", (1, 1), (1, -1), "RIGHT"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("PADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elements.append(salary_table)

    doc.build(elements)
    return buffer.getvalue()
