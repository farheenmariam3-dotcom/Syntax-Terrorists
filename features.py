"""
features.py - Team Syntax Terrorists
Extra features that make our project stand out:
  1. excel_upload_page()   - upload the procurement team's Excel sheet, assess every supplier at once
  2. what_if_page()        - move sliders and watch the risk score change live
  3. show_ai_advice(s)     - AI recommended decision + how to lower the risk + downloadable report

How to use in app.py:
    import features
    features.excel_upload_page()
    features.what_if_page()
    features.show_ai_advice(supplier_dict)
"""
import io
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import database as db
from risk_engine import assess_risk, recommend_action, improvement_tips

RISK_COLORS = {"Low": "#22c55e", "Medium": "#f59e0b", "High": "#ef4444"}
ACTION_ICONS = {"Approve": "✅", "Request Documents": "📄", "Reject": "❌"}
CATEGORIES = ["Raw Materials", "Spare Parts", "Electronic Components", "Other"]

# Friendly Excel column names -> our field names
COLUMN_MAP = {
    "supplier name": "name", "name": "name",
    "contact person": "contact_person", "email": "email", "phone": "phone",
    "registration number": "registration_number", "category": "category", "location": "location",
    "gst submitted": "gst_submitted", "licence submitted": "license_submitted",
    "license submitted": "license_submitted", "certifications submitted": "certifications_submitted",
    "on-time delivery %": "on_time_delivery_pct", "on time delivery %": "on_time_delivery_pct",
    "quality rating": "quality_rating", "quality complaints": "quality_complaints",
    "financial stability": "financial_stability", "compliance status": "compliance_status",
}
TEMPLATE_COLUMNS = ["Supplier Name", "Contact Person", "Email", "Phone", "Registration Number", "Category",
                    "Location", "GST Submitted", "Licence Submitted", "Certifications Submitted",
                    "On-time Delivery %", "Quality Rating", "Quality Complaints",
                    "Financial Stability", "Compliance Status"]
BOOL_FIELDS = ["gst_submitted", "license_submitted", "certifications_submitted"]


def _gauge(score, level, title, height=230):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=score, number={"suffix": " / 100"},
        title={"text": title, "font": {"size": 14}},
        gauge={"axis": {"range": [0, 100]}, "bar": {"color": RISK_COLORS[level], "thickness": 0.28},
               "steps": [{"range": [0, 30], "color": "rgba(34,197,94,.2)"},
                         {"range": [30, 60], "color": "rgba(245,158,11,.2)"},
                         {"range": [60, 100], "color": "rgba(239,68,68,.2)"}]}))
    fig.update_layout(height=height, margin=dict(l=20, r=20, t=50, b=5), paper_bgcolor="rgba(0,0,0,0)")
    return fig


def _to_bool(v):
    if isinstance(v, bool):
        return v
    return str(v).strip().lower() in ("yes", "y", "true", "1", "submitted")


# =====================================================================
#  3. AI ADVICE (use on the Supplier Details page)
# =====================================================================

def report_html(s):
    """A printable one-page risk report (open in a browser -> Print -> Save as PDF)."""
    rec = recommend_action(s)
    color = RISK_COLORS.get(s["risk_level"], "#666")
    reasons = "".join(f"<li>{r}</li>" for r in s.get("risk_reasons", []))
    tips = "".join(f"<li>{t}</li>" for t in improvement_tips(s))
    docs = "".join(f"<li>{'✅' if s[f] else '❌'} {label}</li>" for f, label in
                   [("gst_submitted", "GST registration"), ("license_submitted", "Business licence"),
                    ("certifications_submitted", "Required certifications")])
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Risk report - {s['name']}</title>
<style>body{{font-family:Arial,sans-serif;max-width:760px;margin:30px auto;color:#111}}
h1{{margin-bottom:0}}.lvl{{display:inline-block;padding:6px 16px;border-radius:20px;color:#fff;background:{color};font-weight:bold}}
td{{padding:4px 14px 4px 0}}.box{{border:1px solid #ddd;border-radius:8px;padding:12px 18px;margin:14px 0}}</style></head><body>
<h1>Supplier Risk Report</h1><p>Generated {datetime.now().strftime('%d %b %Y, %H:%M')} · Supplier Risk System</p>
<h2>{s['name']}</h2>
<table><tr><td><b>Registration no.</b></td><td>{s['registration_number']}</td></tr>
<tr><td><b>Category</b></td><td>{s['category']}</td></tr><tr><td><b>Location</b></td><td>{s['location']}</td></tr>
<tr><td><b>Contact</b></td><td>{s['contact_person']} · {s['email']} · {s['phone']}</td></tr>
<tr><td><b>Status</b></td><td>{s['status']}</td></tr></table>
<div class="box"><span class="lvl">{s['risk_level'].upper()} RISK</span> &nbsp; Score <b>{s['risk_score']} / 100</b></div>
<h3>Why this rating</h3><ul>{reasons}</ul>
<h3>Documents</h3><ul>{docs}</ul>
<h3>Performance</h3><table>
<tr><td>On-time delivery</td><td>{s['on_time_delivery_pct']:.0f}%</td></tr>
<tr><td>Quality rating</td><td>{s['quality_rating']:.1f} / 5</td></tr>
<tr><td>Quality complaints</td><td>{s['quality_complaints']}</td></tr>
<tr><td>Financial stability</td><td>{s['financial_stability']}</td></tr>
<tr><td>Compliance</td><td>{s['compliance_status']}</td></tr></table>
<div class="box"><b>Recommended action: {rec['action']}</b><br>{rec['why']}</div>
<h3>How to lower the risk</h3><ul>{tips}</ul>
</body></html>"""


def show_ai_advice(s):
    """Recommended decision, improvement tips and report download for one supplier."""
    rec = recommend_action(s)
    st.markdown("#### 🤖 AI recommendation")
    with st.container(border=True):
        st.markdown(f"### {ACTION_ICONS.get(rec['action'], '')} Suggested decision: **{rec['action']}**")
        st.caption(rec["why"] + " The manager makes the final decision.")
    st.markdown("#### 📉 How this supplier can lower its risk")
    for tip in improvement_tips(s):
        st.markdown(f"- {tip}")
    st.download_button("⬇️ Download risk report", report_html(s),
                       file_name=f"risk_report_{s['id']}.html", mime="text/html",
                       key=f"report_{s['id']}")


# =====================================================================
#  2. WHAT-IF SIMULATOR
# =====================================================================

def what_if_page():
    st.title("🎛️ What-If Simulator")
    st.caption("Pick a supplier, change its numbers, and watch the risk change live. Nothing is saved unless you click Save.")
    suppliers = db.list_suppliers()
    if not suppliers:
        st.info("No suppliers yet.")
        return
    options = {s["id"]: f"#{s['id']} · {s['name']} ({s['risk_level']} risk)" for s in suppliers}
    sid = st.selectbox("Supplier", list(options), format_func=lambda i: options[i], key="whatif_supplier")
    s = db.get_supplier(sid)

    left, right = st.columns([1, 1.2])
    with right:
        st.markdown("##### Change the inputs")
        d1, d2, d3 = st.columns(3)
        gst = d1.toggle("GST", value=s["gst_submitted"], key=f"wi_gst_{sid}")
        lic = d2.toggle("Licence", value=s["license_submitted"], key=f"wi_lic_{sid}")
        cert = d3.toggle("Certifications", value=s["certifications_submitted"], key=f"wi_cert_{sid}")
        delivery = st.slider("On-time delivery (%)", 0, 100, int(s["on_time_delivery_pct"]), key=f"wi_del_{sid}")
        rating = st.slider("Quality rating", 1.0, 5.0, float(min(max(s["quality_rating"], 1.0), 5.0)), 0.5,
                           key=f"wi_rat_{sid}")
        complaints = st.slider("Quality complaints", 0, 10, min(int(s["quality_complaints"]), 10), key=f"wi_com_{sid}")
        fin_opts = ["Poor", "Average", "Good"]
        financial = st.select_slider("Financial stability", fin_opts,
                                     value=s["financial_stability"] if s["financial_stability"] in fin_opts else "Average",
                                     key=f"wi_fin_{sid}")
        comp_opts = ["Non-compliant", "Partial", "Compliant"]
        compliance = st.select_slider("Compliance", comp_opts,
                                      value=s["compliance_status"] if s["compliance_status"] in comp_opts else "Partial",
                                      key=f"wi_cmp_{sid}")

    new = {**s, "gst_submitted": gst, "license_submitted": lic, "certifications_submitted": cert,
           "on_time_delivery_pct": delivery, "quality_rating": rating, "quality_complaints": complaints,
           "financial_stability": financial, "compliance_status": compliance}
    result = assess_risk(new)

    with left:
        a, b = st.columns(2)
        a.plotly_chart(_gauge(s["risk_score"], s["risk_level"], "NOW", 200), key=f"wi_g1_{sid}",
                       config={"displayModeBar": False})
        b.plotly_chart(_gauge(result["score"], result["level"], "WHAT-IF", 200), key=f"wi_g2_{sid}",
                       config={"displayModeBar": False})
        change = result["score"] - s["risk_score"]
        st.metric("Risk score", f"{result['score']} ({result['level']})",
                  delta=f"{change:+d} points" if change else "no change", delta_color="inverse")
        if result["level"] != s["risk_level"]:
            st.success(f"Risk level changes from **{s['risk_level']}** to **{result['level']}**")
        st.markdown("**Reasons for the what-if score:**")
        for r in result["reasons"]:
            st.markdown(f"- {r}")
        if st.button("💾 Save these values to the supplier", key=f"wi_save_{sid}"):
            db.update_supplier(sid, new)
            st.success("Saved and re-assessed.")
            st.rerun()


# =====================================================================
#  1. EXCEL UPLOAD (bulk import)
# =====================================================================

def _template_bytes():
    example = pd.DataFrame([
        ["Example Motors Pvt Ltd", "Asha Rao", "asha@example.in", "+91 9800000001", "U34100MH2020PTC000111",
         "Spare Parts", "Pune", "Yes", "Yes", "Yes", 94, 4.5, 0, "Good", "Compliant"],
        ["Sample Metals Ltd", "Ravi Kumar", "ravi@sample.in", "+91 9800000002", "U27100TN2019PTC000222",
         "Raw Materials", "Chennai", "No", "Yes", "Yes", 72, 2.8, 3, "Poor", "Partial"],
    ], columns=TEMPLATE_COLUMNS)
    buf = io.BytesIO()
    example.to_excel(buf, index=False)
    return buf.getvalue()


def _read_upload(file):
    df = pd.read_csv(file) if file.name.lower().endswith(".csv") else pd.read_excel(file)
    df = df.rename(columns={c: COLUMN_MAP.get(str(c).strip().lower(), str(c).strip().lower()) for c in df.columns})
    df = df.dropna(how="all")
    rows = []
    for _, r in df.iterrows():
        d = {k: (None if pd.isna(v) else v) for k, v in r.to_dict().items()}
        if not d.get("name"):
            continue
        for f in BOOL_FIELDS:
            d[f] = _to_bool(d.get(f, False))
        d["category"] = d.get("category") if d.get("category") in CATEGORIES else "Other"
        for f in ["registration_number", "phone", "email", "contact_person", "location"]:
            d[f] = "" if d.get(f) is None else str(d[f])
        rows.append(d)
    return rows


def excel_upload_page():
    st.title("📥 Excel Upload")
    st.caption("Upload the procurement team's existing Excel sheet. Every supplier is risk-assessed instantly - no more manual checking.")
    st.download_button("⬇️ Download Excel template", _template_bytes(), file_name="supplier_template.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    file = st.file_uploader("Upload Excel (.xlsx) or CSV", type=["xlsx", "csv"])
    if not file:
        st.info("Tip: download the template, fill one row per supplier, and upload it here.")
        return
    try:
        rows = _read_upload(file)
    except Exception as e:
        st.error(f"Could not read this file: {e}")
        return
    if not rows:
        st.warning("No suppliers found. Check the column names match the template.")
        return

    preview = []
    for d in rows:
        res = assess_risk(d)
        preview.append({"Supplier": d["name"], "Category": d["category"], "Risk": res["level"],
                        "Score": res["score"], "Main reason": res["reasons"][0]})
    pdf = pd.DataFrame(preview)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Suppliers found", len(pdf))
    c2.metric("🟢 Low", int((pdf["Risk"] == "Low").sum()))
    c3.metric("🟡 Medium", int((pdf["Risk"] == "Medium").sum()))
    c4.metric("🔴 High", int((pdf["Risk"] == "High").sum()))
    st.dataframe(pdf, hide_index=True, column_config={
        "Score": st.column_config.ProgressColumn("Risk score", min_value=0, max_value=100, format="%d")})

    if st.button(f"✅ Import all {len(rows)} suppliers", type="primary"):
        high = 0
        for d in rows:
            new_id = db.add_supplier(d)
            high += db.get_supplier(new_id)["risk_level"] == "High"
        try:
            import notify
            notify.suppliers_imported(len(rows), high, st.session_state.get("user", {}).get("username", "someone"))
        except ImportError:
            pass
        st.success(f"Imported {len(rows)} suppliers. They are now on the Dashboard as Pending.")
        st.balloons()
