import io
import qrcode
from abc import ABC, abstractmethod
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader


class BasePDFTemplate(ABC):
    def __init__(self, accent_hex="#2563EB"):
        self.accent = colors.HexColor(accent_hex)

    def _draw_qr(self, pdf, url, x, y, size=75):
        if not url:
            return
        qr = qrcode.QRCode(box_size=4, border=1)
        qr.add_data(url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        pdf.drawImage(ImageReader(buf), x, y, width=size, height=size)
        pdf.setFont("Helvetica", 7)
        pdf.setFillColor(colors.grey)
        pdf.drawCentredString(x + size / 2, y - 10, "Scan to Pay")

    @abstractmethod
    def build(self, invoice) -> io.BytesIO:
        pass


class MinimalTemplate(BasePDFTemplate):
    def build(self, invoice) -> io.BytesIO:
        buffer = io.BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4

        # Header
        pdf.setFont("Helvetica-Bold", 22)
        pdf.setFillColor(self.accent)
        pdf.drawString(50, height - 60, "INVOICE")

        pdf.setFont("Helvetica-Bold", 11)
        pdf.setFillColor(colors.black)
        pdf.drawRightString(width - 50, height - 55, invoice.freelancer.name)
        pdf.setFont("Helvetica", 9)
        pdf.setFillColor(colors.grey)
        pdf.drawRightString(width - 50, height - 70, invoice.freelancer.email)
        pdf.drawRightString(width - 50, height - 83, invoice.freelancer.address)

        # Metadata & Client Info
        y = height - 130
        pdf.setFillColor(colors.black)
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(50, y, "BILL TO:")
        pdf.setFont("Helvetica", 10)
        pdf.drawString(50, y - 15, invoice.client.name)
        if invoice.client.company:
            pdf.drawString(50, y - 29, invoice.client.company)
        pdf.setFillColor(colors.grey)
        pdf.drawString(50, y - 43, invoice.client.email)

        pdf.setFillColor(colors.black)
        pdf.drawRightString(width - 50, y, f"Invoice #: {invoice.invoice_number}")
        pdf.drawRightString(width - 50, y - 15, f"Issue Date: {invoice.issue_date}")
        pdf.drawRightString(width - 50, y - 30, f"Due Date: {invoice.due_date}")

        # Table Header
        y -= 85
        pdf.setFillColor(self.accent)
        pdf.rect(50, y, width - 100, 24, fill=1, stroke=0)
        pdf.setFillColor(colors.white)
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(60, y + 8, "DESCRIPTION")
        pdf.drawRightString(360, y + 8, "QTY / HRS")
        pdf.drawRightString(445, y + 8, "RATE")
        pdf.drawRightString(width - 60, y + 8, "AMOUNT")

        # Line Items
        y -= 22
        pdf.setFillColor(colors.black)
        pdf.setFont("Helvetica", 9)
        cur = invoice.currency
        for item in invoice.items:
            pdf.drawString(60, y, item.description[:52])
            pdf.drawRightString(360, y, f"{item.quantity:g}")
            pdf.drawRightString(445, y, f"{cur} {item.rate:,.2f}")
            pdf.drawRightString(width - 60, y, f"{cur} {item.total():,.2f}")
            pdf.setStrokeColor(colors.lightgrey)
            pdf.line(50, y - 6, width - 50, y - 6)
            y -= 22

        # Totals Block
        y -= 15
        pdf.setFont("Helvetica", 9)
        pdf.drawRightString(445, y, "Subtotal:")
        pdf.drawRightString(width - 60, y, f"{cur} {invoice.subtotal():,.2f}")

        if invoice.discount_amount() > 0:
            y -= 16
            pdf.drawRightString(445, y, "Discount:")
            pdf.drawRightString(width - 60, y, f"- {cur} {invoice.discount_amount():,.2f}")

        if invoice.tax_amount() > 0:
            y -= 16
            pdf.drawRightString(445, y, "Tax:")
            pdf.drawRightString(width - 60, y, f"+ {cur} {invoice.tax_amount():,.2f}")

        if invoice.platform_fee_buffer() > 0:
            y -= 16
            pdf.drawRightString(445, y, f"{invoice.fee_strategy.label()}:")
            pdf.drawRightString(width - 60, y, f"+ {cur} {invoice.platform_fee_buffer():,.2f}")

        y -= 24
        pdf.setFont("Helvetica-Bold", 12)
        pdf.setFillColor(self.accent)
        pdf.drawRightString(445, y, "TOTAL DUE:")
        pdf.drawRightString(width - 60, y, f"{cur} {invoice.grand_total():,.2f}")

        # Payment Details + QR Code
        pdf.setFillColor(colors.black)
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(50, 140, "PAYMENT INSTRUCTIONS:")
        pdf.setFont("Helvetica", 9)
        pdf.setFillColor(colors.darkgrey)
        pdf.drawString(50, 125, invoice.freelancer.payment_info or "Please settle before the due date.")
        if invoice.notes:
            pdf.drawString(50, 105, f"Notes: {invoice.notes[:85]}")

        self._draw_qr(pdf, invoice.freelancer.payment_link, width - 130, 85)

        # Growth Watermark Footer
        pdf.setFont("Helvetica", 8)
        pdf.setFillColor(colors.grey)
        pdf.drawCentredString(width / 2, 30, "Generated free with InvoiceCraft • Fast Invoicing for Freelancers")

        pdf.showPage()
        pdf.save()
        buffer.seek(0)
        return buffer


class ExecutiveTemplate(MinimalTemplate):
    """Inherits MinimalTemplate and adds a bold top banner header."""
    def build(self, invoice) -> io.BytesIO:
        buffer = io.BytesIO()
        pdf = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4

        # Full-width Executive Banner
        pdf.setFillColor(self.accent)
        pdf.rect(0, height - 105, width, 105, fill=1, stroke=0)

        pdf.setFillColor(colors.white)
        pdf.setFont("Helvetica-Bold", 24)
        pdf.drawString(50, height - 55, "INVOICE")
        pdf.setFont("Helvetica", 10)
        pdf.drawString(50, height - 75, f"#{invoice.invoice_number}  |  Due: {invoice.due_date}")

        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawRightString(width - 50, height - 50, invoice.freelancer.name)
        pdf.setFont("Helvetica", 9)
        pdf.drawRightString(width - 50, height - 66, invoice.freelancer.email)
        pdf.drawRightString(width - 50, height - 80, invoice.freelancer.address)

        # Reuse clean body logic below banner
        y = height - 140
        pdf.setFillColor(colors.black)
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(50, y, "BILLED TO:")
        pdf.setFont("Helvetica", 10)
        pdf.drawString(50, y - 16, f"{invoice.client.name} ({invoice.client.company})" if invoice.client.company else invoice.client.name)
        pdf.setFillColor(colors.grey)
        pdf.drawString(50, y - 31, invoice.client.email)

        y -= 70
        pdf.setFillColor(colors.HexColor("#1E293B"))
        pdf.rect(50, y, width - 100, 24, fill=1, stroke=0)
        pdf.setFillColor(colors.white)
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(60, y + 8, "SERVICE / ITEM")
        pdf.drawRightString(360, y + 8, "QTY")
        pdf.drawRightString(445, y + 8, "RATE")
        pdf.drawRightString(width - 60, y + 8, "TOTAL")

        y -= 22
        pdf.setFillColor(colors.black)
        pdf.setFont("Helvetica", 9)
        cur = invoice.currency
        for item in invoice.items:
            pdf.drawString(60, y, item.description[:52])
            pdf.drawRightString(360, y, f"{item.quantity:g}")
            pdf.drawRightString(445, y, f"{cur} {item.rate:,.2f}")
            pdf.drawRightString(width - 60, y, f"{cur} {item.total():,.2f}")
            pdf.setStrokeColor(colors.lightgrey)
            pdf.line(50, y - 6, width - 50, y - 6)
            y -= 22

        y -= 20
        pdf.setFont("Helvetica-Bold", 12)
        pdf.setFillColor(self.accent)
        pdf.drawRightString(445, y, "GRAND TOTAL:")
        pdf.drawRightString(width - 60, y, f"{cur} {invoice.grand_total():,.2f}")

        pdf.setFillColor(colors.black)
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(50, 140, "PAYMENT INSTRUCTIONS:")
        pdf.setFont("Helvetica", 9)
        pdf.setFillColor(colors.darkgrey)
        pdf.drawString(50, 125, invoice.freelancer.payment_info or "Thank you for your business.")
        self._draw_qr(pdf, invoice.freelancer.payment_link, width - 130, 85)

        pdf.setFont("Helvetica", 8)
        pdf.setFillColor(colors.grey)
        pdf.drawCentredString(width / 2, 30, "Generated free with InvoiceCraft • Fast Invoicing for Freelancers")

        pdf.showPage()
        pdf.save()
        buffer.seek(0)
        return buffer
