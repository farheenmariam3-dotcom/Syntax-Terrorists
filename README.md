# ⚙️ Intelligent Supplier Due Diligence & Risk Assessment System

**Team Syntax Terrorists** · Mariam · Monali · Ritika

🔗 **Live app:** https://syntax-terrorists-neural-grid.streamlit.app/
🔑 **Demo logins:** `manager` / `manager123` (Procurement Manager) · `admin` / `admin123` (Administrator)

---

## The problem

A leading automobile manufacturer works with **200+ suppliers** of raw materials, spare parts and electronic components. Today, the procurement team checks each supplier by hand across many Excel sheets. It is slow, and important risks get missed.

## Our solution

One web app where a procurement manager can **register a supplier → assess it → get an automatic, explained risk rating → approve or reject it**.

## Features

| # | Feature | What it does |
|---|---|---|
| 1 | Secure login | Separate access for Procurement Managers and Administrators. Passwords are stored hashed (SHA-256). |
| 2 | Supplier registration | Name, contact details, registration number, business category and location. |
| 3 | Document verification | Records whether GST registration, business licence and required certifications were submitted. |
| 4 | Supplier assessment | Captures on-time delivery %, quality rating, quality complaints, financial stability and compliance status. |
| 5 | Risk assessment engine | Automatically classifies every supplier as **Low**, **Medium** or **High** risk. |
| 6 | Approval workflow | Managers can **Approve**, **Reject** or **Request additional documents**, with a note. |
| 7 | Dashboard | Total, approved, pending and high-risk suppliers, plus risk charts. |
| 8 | Search & filtering | Filter by category, risk level and approval status; search by name, registration number or city. |

## 🧠 The AI element: explainable risk scoring

Every supplier starts at 0 points. Each risk signal adds points, and **every point comes with a plain-English reason**, so the manager always knows *why* a supplier got its rating.

| Signal | Points |
|---|---|
| GST, licence or certifications missing | **+40 and automatically High risk** |
| Quality complaints | +10 each (max +30) |
| On-time delivery below 80% | +20 (80–89%: +10) |
| Quality rating below 3 / 5 | +20 (3–3.9: +10) |
| Financial stability Poor | +20 (Average: +10) |
| Non-compliant with standards | +25 (Partial: +10) |
| Excellent record (all documents, ≥95% on time, rating ≥4.5, no complaints) | **−10** |

**Score 0–30 = Low · 31–60 = Medium · 61–100 = High**

Example output for a risky supplier:

```
High risk, score 100
 - Mandatory document missing: GST registration (+40, automatic High risk)
 - 3 quality complaints on record (+30)
 - Poor delivery: only 70% of orders on time, below 80% (+20)
 - Low quality rating: 2.5 out of 5 (+20)
 - Financial stability is Poor - risk of supply disruption (+20)
 - Only partially meets compliance standards (+10)
```

## Tech stack

- **Python** + **Streamlit** (web app)
- **SQLite** (database)
- **Plotly** (charts and risk meter)
- **Streamlit Community Cloud** (free hosting)

## Project structure

```
app.py            # All screens (Monali)
database.py       # Database, login, approvals, filters, dashboard stats (Mariam)
risk_engine.py    # Explainable risk-scoring engine (Ritika)
seed_data.py      # 30 demo suppliers (Ritika)
requirements.txt  # Python packages
```

## Run it on your computer

```
pip install -r requirements.txt
python -m streamlit run app.py
```

Then open the link shown in the terminal and log in with a demo account.

## Screenshots

_Add 3 screenshots here: Dashboard, Add Supplier result, Supplier Details._

## Team

| Name | Role |
|---|---|
| Mariam | Backend, database, deployment |
| Monali | UI/UX and all screens |
| Ritika | Risk engine (AI element), demo data, documentation |
