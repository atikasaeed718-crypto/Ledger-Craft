# LedgerCraft Studio — Freelancer Invoice & QR Code PDF Generator

**LedgerCraft Studio** is a full-stack Python & Flask web application designed for freelancers, creative studios, and independent consultants to create, customize, and export print-ready A4 PDF invoices with embedded payment QR codes.

---

## Key Features

- **Real-Time A4 Live Preview:** Instant side-by-side editing with live updates for line items, currencies (`USD`, `PKR`, `EUR`, `GBP`, `AED`), taxes, and discounts.
- **4 Executive Invoice Layouts:** Switch between *Clean Minimal*, *Executive Header*, *Modern Left Accent*, and *Classic Editorial* themes with custom accent color swatches.
- **Embedded Payment QR Codes:** Automatically generates scannable QR codes from any payment link (Wise, Payoneer, Stripe, bank link) both live on screen and inside the exported PDF.
- **Freelancer Smart Tools:**
  - **Platform Fee Protection:** Built-in buffers for direct clients (`0%`), Upwork (`+10%`), and Fiverr (`+20%`).
  - **50% Deposit Split:** One-click calculation to split project milestones into a 50% upfront deposit.
  - **One-Click Client Message:** Copies a ready-to-send email/WhatsApp message with the invoice total, due date, and payment link.
- **Saved Client Address Book & Invoice History:** Stores repeat clients, studio branding, and past invoices locally in the browser with a live `Total Billed` tracker.
- **Dark Mode Workspace:** High-contrast dark slate editor that keeps the A4 document sheet crisp white.

---

## Tech Stack

- **Backend:** Python 3, Flask, Gunicorn
- **PDF & QR Generation:** ReportLab, `qrcode`, Pillow
- **Frontend:** Semantic HTML5, Modular CSS3, Vanilla JavaScript (`localStorage` state persistence)

---

## Project Structure

```text
Ledger-Craft/
├── app.py              # Flask routes (/ , /qr-preview , /generate-pdf)
├── models.py           # OOP domain models (Freelancer, Client, Invoice, Fee Strategies)
├── pdf_service.py      # ReportLab A4 PDF rendering & QR code embedding
├── requirements.txt    # Python dependencies
├── Procfile            # Production Gunicorn server config
├── static/
│   ├── style.css       # Core layout & A4 print styles
│   ├── extras.css      # Dark mode & notification styles
│   ├── app.js          # Live sync, QR preview, client book & history logic
│   └── logo.jpg        # Default brand emblem
└── templates/
    └── index.html      # Split-screen studio workspace UI
```

---

## Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd Ledger-Craft
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the application:**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.
