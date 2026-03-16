from io import BytesIO
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import os


def draw_certificate_background(c, width, height):
    """Draw decorative border and background."""
    # Background gradient simulation
    c.setFillColor(colors.HexColor('#FAFAF8'))
    c.rect(0, 0, width, height, fill=1, stroke=0)

    # Outer gold border
    c.setStrokeColor(colors.HexColor('#C9A84C'))
    c.setLineWidth(6)
    c.rect(15 * mm, 15 * mm, width - 30 * mm, height - 30 * mm, fill=0, stroke=1)

    # Inner thin border
    c.setStrokeColor(colors.HexColor('#E8D5A3'))
    c.setLineWidth(1.5)
    c.rect(20 * mm, 20 * mm, width - 40 * mm, height - 40 * mm, fill=0, stroke=1)

    # Decorative corner dots
    c.setFillColor(colors.HexColor('#C9A84C'))
    corners = [
        (15 * mm, 15 * mm),
        (width - 15 * mm, 15 * mm),
        (15 * mm, height - 15 * mm),
        (width - 15 * mm, height - 15 * mm),
    ]
    for cx, cy in corners:
        c.circle(cx, cy, 3 * mm, fill=1, stroke=0)


def generate_certificate_pdf(certificate) -> bytes:
    """Generate a PDF certificate and return bytes."""
    buffer = BytesIO()
    width, height = landscape(A4)

    c = canvas.Canvas(buffer, pagesize=(width, height))
    draw_certificate_background(c, width, height)

    student = certificate.student
    course = certificate.course
    issued = certificate.issued_at.strftime('%d.%m.%Y')

    # ── Logo / Brand ─────────────────────────────────────────────────────────
    c.setFillColor(colors.HexColor('#1A3C5E'))
    c.setFont('Helvetica-Bold', 22)
    c.drawCentredString(width / 2, height - 45 * mm, 'EduFlow')

    c.setFont('Helvetica', 11)
    c.setFillColor(colors.HexColor('#6B7280'))
    c.drawCentredString(width / 2, height - 53 * mm, 'Онлайн-платформа для обучения')

    # ── Divider ───────────────────────────────────────────────────────────────
    c.setStrokeColor(colors.HexColor('#C9A84C'))
    c.setLineWidth(1)
    c.line(60 * mm, height - 58 * mm, width - 60 * mm, height - 58 * mm)

    # ── Certificate label ─────────────────────────────────────────────────────
    c.setFillColor(colors.HexColor('#C9A84C'))
    c.setFont('Helvetica-Bold', 13)
    c.drawCentredString(width / 2, height - 70 * mm, 'СЕРТИФИКАТ ОБ ОКОНЧАНИИ КУРСА')

    # ── "This certifies that" text ────────────────────────────────────────────
    c.setFillColor(colors.HexColor('#6B7280'))
    c.setFont('Helvetica', 12)
    c.drawCentredString(width / 2, height - 85 * mm, 'Настоящим подтверждается, что')

    # ── Student name ──────────────────────────────────────────────────────────
    full_name = student.get_full_name() or student.username
    c.setFillColor(colors.HexColor('#1A3C5E'))
    c.setFont('Helvetica-Bold', 32)
    c.drawCentredString(width / 2, height - 103 * mm, full_name)

    # Name underline
    name_width = c.stringWidth(full_name, 'Helvetica-Bold', 32)
    line_x1 = (width - name_width) / 2 - 10 * mm
    line_x2 = (width + name_width) / 2 + 10 * mm
    c.setStrokeColor(colors.HexColor('#1A3C5E'))
    c.setLineWidth(0.8)
    c.line(line_x1, height - 107 * mm, line_x2, height - 107 * mm)

    # ── Course completion text ────────────────────────────────────────────────
    c.setFillColor(colors.HexColor('#6B7280'))
    c.setFont('Helvetica', 12)
    c.drawCentredString(width / 2, height - 118 * mm, 'успешно завершил(а) курс')

    # ── Course title ──────────────────────────────────────────────────────────
    c.setFillColor(colors.HexColor('#1A3C5E'))
    c.setFont('Helvetica-Bold', 20)
    c.drawCentredString(width / 2, height - 132 * mm, f'«{course.title}»')

    # Teacher
    teacher_name = course.teacher.get_full_name() or course.teacher.username
    c.setFillColor(colors.HexColor('#6B7280'))
    c.setFont('Helvetica', 11)
    c.drawCentredString(width / 2, height - 143 * mm, f'Преподаватель: {teacher_name}')

    # ── Bottom row: date | UID | signature ────────────────────────────────────
    y_bottom = 38 * mm

    # Date
    c.setFillColor(colors.HexColor('#1A3C5E'))
    c.setFont('Helvetica-Bold', 11)
    c.drawString(35 * mm, y_bottom + 6 * mm, 'Дата выдачи:')
    c.setFont('Helvetica', 11)
    c.drawString(35 * mm, y_bottom, issued)

    # Certificate ID
    c.setFont('Helvetica', 8)
    c.setFillColor(colors.HexColor('#9CA3AF'))
    c.drawCentredString(width / 2, y_bottom, f'ID: {certificate.uid}')

    # Signature line
    c.setStrokeColor(colors.HexColor('#1A3C5E'))
    c.setLineWidth(0.8)
    sig_x = width - 35 * mm
    c.line(sig_x - 45 * mm, y_bottom + 8 * mm, sig_x, y_bottom + 8 * mm)
    c.setFont('Helvetica', 9)
    c.setFillColor(colors.HexColor('#6B7280'))
    c.drawRightString(sig_x, y_bottom, 'Подпись преподавателя')

    c.save()
    return buffer.getvalue()
