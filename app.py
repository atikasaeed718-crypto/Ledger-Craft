import io
import base64
import qrcode
from flask import Flask, render_template, request, send_file, jsonify
from models import (
    Freelancer, Client, LineItem, Invoice,
    DirectFee, UpworkFee, FiverrFee
)
from pdf_service import MinimalTemplate, ExecutiveTemplate

app = Flask(__name__)

FEE_STRATEGIES = {
    "direct": DirectFee(),
    "upwork": UpworkFee(),
    "fiverr": FiverrFee(),
}

TEMPLATES = {
    "minimal": MinimalTemplate,
    "executive": ExecutiveTemplate,
    "sidebar": MinimalTemplate,
    "editorial": MinimalTemplate,
}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/qr-preview")
def qr_preview():
    link = request.args.get("link", "").strip()
    if not link:
        return jsonify({"qr": ""})
    img = qrcode.make(link)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    return jsonify({"qr": f"data:image/png;base64,{b64}"})


@app.route("/generate-pdf", methods=["POST"])
def generate_pdf():
    data = request.get_json()

    freelancer = Freelancer(
        name=data.get("sender_name", ""),
        email=data.get("sender_email", ""),
        address=data.get("sender_address", ""),
        payment_info=data.get("payment_info", ""),
        payment_link=data.get("payment_link", ""),
    )

    client = Client(
        name=data.get("client_name", ""),
        company=data.get("client_company", ""),
        email=data.get("client_email", ""),
    )

    invoice = Invoice(
        invoice_number=data.get("invoice_number", "INV-101"),
        issue_date=data.get("issue_date", ""),
        due_date=data.get("due_date", ""),
        currency=data.get("currency", "USD"),
        freelancer=freelancer,
        client=client,
    )

    for row in data.get("items", []):
        qty = row.get("quantity", row.get("qty", 1))
        invoice.add_item(LineItem(row["description"], qty, row["rate"]))

    invoice.set_adjustments(
        tax_percent=data.get("tax", 0),
        discount_percent=data.get("discount", 0),
    )

    fee_key = data.get("fee_mode", "direct")
    invoice.fee_strategy = FEE_STRATEGIES.get(fee_key, DirectFee())
    invoice.notes = data.get("notes", "")

    template_key = data.get("template", "minimal")
    accent_color = data.get("accent_color", "#2563EB")
    renderer = TEMPLATES.get(template_key, MinimalTemplate)(accent_hex=accent_color)

    pdf_buffer = renderer.build(invoice)
    filename = f"{invoice.invoice_number}.pdf"
    return send_file(pdf_buffer, as_attachment=True, download_name=filename, mimetype="application/pdf")


if __name__ == "__main__":
    app.run(debug=True)
