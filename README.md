# leadhunter.ai

> **Production AI Lead Intelligence & Multi-Channel Contact Extraction Platform**  
> Automated discovery of verified business leads, domain-prioritized emails, decision makers, and outreach intelligence.

---

## 🚀 Key Features

- **Multi-Email Extraction & Ranking**:
  - Automatically recovers all emails across websites, deep internal pages (`/contact`, `/about`, `/team`, `/staff`), and `mailto:` links.
  - **Cloudflare XOR Deobfuscation**: Decodes protected `data-cfemail` obfuscation dynamically.
  - **Domain Priority Hierarchy**: Always ranks company domain-matching emails (`owner@`, `drsmith@`, `office@`) above third-party agency or dev emails.
  - **Department Categorization**: Functional categorization for Executive & Leadership, Office & Front Desk, Sales & Quotes, and Support.
  - **Noise & Font Filtering**: Automatically filters out CSS font names (`Helvetica`, `Noto`, `Roboto`) and UI boilerplate (`Cookies Consent`, `Privacy Policy`).

- **Multi-Engine Search & Waterfall Failover**:
  - Google Maps (Local SMB Primary Engine), DuckDuckGo, Bing, Brave, and Google.
  - Automatic query variation generation by industry and location.
  - Strict aggregator & directory blacklist (excluding `zocdoc.com`, `yelp.com`, `healthgrades.com`, etc.).

- **Contact Intelligence & Decision Makers**:
  - Headless browser automation via Playwright with anti-bot recovery.
  - Social profile discovery (LinkedIn, Facebook, Instagram, Twitter, YouTube).
  - Multi-channel detection: WhatsApp, Contact Forms, Telegram, Online Booking Systems (Calendly, Acuity), and Live Chat widgets.
  - LinkedIn OSINT integration discovering executive decision makers and email permutations.

- **Outreach & Export Ready**:
  - Live DNS MX verification and deliverability scoring.
  - Direct export formats for standard CSV, Outreach CSV (pre-formatted for Instantly, Smartlead, Lemlist), and JSON.

---

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python 3.14+), Playwright, SQLAlchemy, aiosqlite, Pydantic, Structlog, BeautifulSoup4.
- **Frontend**: Next.js 14 (React 18), Tailwind CSS, Lucide Icons, TypeScript.

---

## ⚡ Quick Start

### 1. Backend Setup
```bash
cd backend
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
playwright install chromium

# Launch FastAPI Server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
API Documentation will be live at `http://127.0.0.1:8000/docs`.

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000` to access the LeadHunter Intelligence Console.

---

## 🧪 Running Tests

Run the comprehensive production test suite:
```bash
cd backend
python test_production_lead_hunter.py
```
