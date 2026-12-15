"""
app.py - Team Syntax Terrorists
Supply Chain Neural Grid - Intelligent Supplier Due Diligence & Risk Assessment
Run with:  python -m streamlit run app.py
"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import auth
import database as db
import notify
import features
import hud

st.set_page_config(page_title="Neural Grid | Syntax Terrorists", page_icon="🛰️", layout="wide")
db.init_db()

CATEGORIES = ["Raw Materials", "Spare Parts", "Electronic Components", "Other"]
RISK_LEVELS = ["Low", "Medium", "High"]
STATUSES = ["Pending", "Approved", "Rejected", "Documents Requested"]
NEON = {"Low": "#22ff88", "Medium": "#ffb020", "High": "#ff3b5c"}
STATUS_ICONS = {"Pending": "⏳", "Approved": "✅", "Rejected": "❌", "Documents Requested": "📄"}

# ---------------------------------------------------------------- STYLE
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Share+Tech+Mono&display=swap');
.stApp{background:radial-gradient(1000px 500px at 0% -10%,rgba(0,229,255,.10),transparent 60%),
  radial-gradient(900px 500px at 100% 0%,rgba(255,59,92,.10),transparent 60%),#02040a;}
.stApp::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;
  background:repeating-linear-gradient(0deg,rgba(255,255,255,.02) 0 1px,transparent 1px 3px);}
html, body, [class*="css"], .stMarkdown, label, input, textarea, button{font-family:'Share Tech Mono',monospace !important;}
h1,h2,h3,h4{font-family:'Orbitron',sans-serif !important;letter-spacing:.06em;}
#MainMenu, footer{visibility:hidden;}
section[data-testid="stSidebar"]{background:linear-gradient(#030914,#02040a);border-right:1px solid rgba(0,229,255,.25);}

.title{font-family:'Orbitron';font-weight:900;font-size:2rem;color:#e6f7ff;letter-spacing:.08em;
  text-shadow:0 0 14px rgba(0,229,255,.7);margin:0;}
.kicker{font-size:.75rem;letter-spacing:.45em;color:#ff3b5c;margin-bottom:2px;}
.sub{color:#7dd3fc;margin:4px 0 18px;letter-spacing:.05em;}

.panel{border:1px solid rgba(0,229,255,.35);background:rgba(2,12,24,.6);padding:16px 20px;margin-bottom:14px;
  clip-path:polygon(0 0,96% 0,100% 14%,100% 100%,4% 100%,0 86%);animation:rise .5s ease both;}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.badge{display:inline-block;padding:5px 14px;font-family:'Orbitron';font-weight:700;font-size:.8rem;letter-spacing:.12em;
  color:var(--c);border:1px solid var(--c);box-shadow:0 0 12px -2px var(--c),inset 0 0 12px -6px var(--c);}
.badge.High{animation:alarm 1.2s infinite;}
@keyframes alarm{50%{box-shadow:0 0 26px 2px var(--c),inset 0 0 14px -4px var(--c);}}
.reason{padding:9px 14px;margin-bottom:7px;border-left:3px solid var(--c);background:rgba(255,255,255,.03);
  color:#cfe8ff;animation:slide .45s ease both;}
@keyframes slide{from{opacity:0;transform:translateX(-18px)}to{opacity:1;transform:none}}

/* login */
.login-box{text-align:center;margin:40px 0 10px;}
.login-box .logo{font-size:64px;filter:drop-shadow(0 0 18px #00e5ff);animation:float 3s ease-in-out infinite;}
@keyframes float{50%{transform:translateY(-8px)}}
.typing{display:inline-block;overflow:hidden;white-space:nowrap;border-right:2px solid #00e5ff;color:#7dd3fc;
  animation:type 2.6s steps(44) both, caret .8s step-end infinite;}
@keyframes type{from{width:0}to{width:44ch}}
@keyframes caret{50%{border-color:transparent}}

/* widgets */
.stButton>button,.stFormSubmitButton>button,.stDownloadButton>button{border-radius:0 !important;
  border:1px solid #00e5ff !important;background:rgba(0,229,255,.06) !important;color:#e6f7ff !important;
  letter-spacing:.12em;transition:all .2s;}
.stButton>button:hover,.stFormSubmitButton>button:hover{background:rgba(0,229,255,.18) !important;
  box-shadow:0 0 18px -2px #00e5ff;transform:translateY(-1px);}
div[data-baseweb="input"],div[data-baseweb="select"]>div,textarea{border-radius:0 !important;}
[data-testid="stMetric"]{border:1px solid rgba(0,229,255,.25);padding:10px 14px;background:rgba(2,12,24,.5);}
[data-testid="stMetricValue"]{font-family:'Orbitron' !important;color:#e6f7ff;}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------- HELPERS
def header(kicker, title, sub):
    st.markdown(f"<div class='kicker'>{kicker}</div><div class='title'>{title}</div><div class='sub'>{sub}</div>",
                unsafe_allow_html=True)


def badge(level):
    return f"<span class='badge {level}' style='--c:{NEON[level]}'>{level.upper()} RISK</span>"


def gauge(score, level, title="RISK METER", height=240):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=score, number={"suffix": "/100", "font": {"color": NEON[level], "size": 36}},
        title={"text": title, "font": {"color": "#7dd3fc", "size": 13}},
        gauge={"axis": {"range": [0, 100], "tickcolor": "#0b5d80"}, "bar": {"color": NEON[level], "thickness": .3},
               "bgcolor": "rgba(0,0,0,0)", "borderwidth": 1, "bordercolor": "#0b5d80",
               "steps": [{"range": [0, 30], "color": "rgba(34,255,136,.12)"},
                         {"range": [30, 60], "color": "rgba(255,176,32,.12)"},
                         {"range": [60, 100], "color": "rgba(255,59,92,.12)"}]}))
    fig.update_layout(height=height, margin=dict(l=20, r=20, t=45, b=5), paper_bgcolor="rgba(0,0,0,0)",
                      font={"color": "#cfe8ff"})
    return fig


def reasons_list(reasons):
    def color(r):
        r = r.lower()
        return "#ff3b5c" if "missing" in r else "#ffb020" if "(+" in r else "#22ff88"
    st.markdown("".join(f"<div class='reason' style='--c:{color(r)};animation-delay:{i*.1:.1f}s'>{r}</div>"
                        for i, r in enumerate(reasons)), unsafe_allow_html=True)


def go_to(page, supplier_id=None):
    st.session_state.page = page
    if supplier_id is not None:
        st.session_state.detail_select = supplier_id


# ---------------------------------------------------------------- LOGIN (password + OTP)
def login_page():
    st.markdown("<div class='login-box'><div class='logo'>🛰️</div>"
                "<div class='title' style='font-size:2.4rem'>SUPPLY CHAIN NEURAL GRID</div>"
                "<div class='typing'>&gt; AUTHORISED PROCUREMENT PERSONNEL ONLY_</div></div>",
                unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 1.1, 1])
    with mid:
        pending = st.session_state.get("pending_user")
        if not pending:
            # ---- STEP 1: password ----
            with st.form("login"):
                st.markdown("#### 🔐 STEP 1/2 · ACCESS TERMINAL")
                user = st.text_input("Operator ID")
                pwd = st.text_input("Access key", type="password")
                if st.form_submit_button("VERIFY PASSWORD →"):
                    found = db.check_login(user, pwd)
                    if found:
                        st.session_state.pending_user = found
                        st.session_state.otp_tries = 0
                        st.rerun()
                    else:
                        st.error("ACCESS DENIED · wrong username or password")
            st.caption("Demo: manager / manager123 · admin / admin123")
        else:
            # ---- STEP 2: one-time code from the phone ----
            name = pending["username"]
            first_time = not auth.is_enrolled(name)
            st.markdown(f"<div class='panel'><div class='kicker'>STEP 2/2 · TWO-FACTOR AUTHENTICATION</div>"
                        f"Password verified for <b>{name}</b>. Enter the 6-digit code from your authenticator app.</div>",
                        unsafe_allow_html=True)
            if first_time:
                st.markdown("**First login — link your phone:**  \n"
                            "1. Install **Google Authenticator** (or Microsoft Authenticator)  \n"
                            "2. Tap **+ → Scan a QR code** and scan this:")
                q1, q2, q3 = st.columns([1, 2, 1])
                q2.image(auth.qr_png(name), width=220)
                with st.expander("Can't scan? Enter this key manually"):
                    st.code(auth.otp_secret(name))
            if st.session_state.otp_tries >= 5:
                st.error("🔒 Too many wrong codes. Go back and sign in again.")
            else:
                with st.form("otp"):
                    code = st.text_input("6-digit code", max_chars=6, placeholder="••••••")
                    if st.form_submit_button("UNLOCK →"):
                        if auth.verify_code(name, code):
                            auth.set_enrolled(name)
                            st.session_state.user = pending
                            del st.session_state["pending_user"]
                            st.rerun()
                        else:
                            st.session_state.otp_tries += 1
                            st.error(f"INVALID CODE · {5 - st.session_state.otp_tries} attempt(s) left")
            if st.button("← Back"):
                del st.session_state["pending_user"]
                st.rerun()


# ---------------------------------------------------------------- DASHBOARD
def dashboard_page():
    hud.command_center(height=740)
    suppliers = db.list_suppliers()
    if not suppliers:
        return
    df = pd.DataFrame(suppliers)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### ◉ RISK DISTRIBUTION")
        by = db.get_stats()["by_risk"]
        pie = go.Figure(go.Pie(labels=RISK_LEVELS, values=[by[l] for l in RISK_LEVELS], hole=.68, sort=False,
                               marker={"colors": [NEON[l] for l in RISK_LEVELS], "line": {"color": "#02040a", "width": 4}}))
        pie.update_layout(height=320, paper_bgcolor="rgba(0,0,0,0)", font={"color": "#cfe8ff"},
                          margin=dict(l=10, r=10, t=10, b=10), legend={"orientation": "h"})
        st.plotly_chart(pie, key="pie", config={"displayModeBar": False})
    with c2:
        st.markdown("#### ▦ SUPPLIERS BY CATEGORY")
        bar = go.Figure()
        for lvl in RISK_LEVELS:
            cnt = df[df["risk_level"] == lvl]["category"].value_counts()
            bar.add_bar(name=lvl, x=CATEGORIES, y=[int(cnt.get(c, 0)) for c in CATEGORIES], marker_color=NEON[lvl])
        bar.update_layout(barmode="stack", height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font={"color": "#cfe8ff"}, margin=dict(l=10, r=10, t=10, b=10),
                          yaxis={"gridcolor": "rgba(0,229,255,.12)"}, legend={"orientation": "h"})
        st.plotly_chart(bar, key="bar", config={"displayModeBar": False})

    st.markdown("#### ⚠ HIGH-RISK SUPPLIERS AWAITING DECISION")
    urgent = [s for s in suppliers if s["risk_level"] == "High" and s["status"] in ("Pending", "Documents Requested")]
    if not urgent:
        st.success("No high-risk suppliers waiting.")
    for s in urgent[:6]:
        a, b, c = st.columns([3, 1.4, 1])
        a.markdown(f"**{s['name']}** · {s['category']} · {s['location']}")
        b.markdown(badge("High") + f" &nbsp;<b>{s['risk_score']}</b>", unsafe_allow_html=True)
        c.button("INSPECT →", key=f"u_{s['id']}", on_click=go_to, args=("Supplier Details", s["id"]))


# ---------------------------------------------------------------- ADD SUPPLIER
def add_supplier_page():
    header("SUPPLIER ONBOARDING", "REGISTER SUPPLIER", "Register · verify documents · run the AI risk scan")
    with st.form("add", clear_on_submit=True):
        st.markdown("##### 01 // BASIC DETAILS")
        c1, c2 = st.columns(2)
        name = c1.text_input("Supplier name *")
        reg = c2.text_input("Registration number *")
        contact = c1.text_input("Contact person")
        email = c2.text_input("Email")
        phone = c1.text_input("Phone")
        location = c2.text_input("Location (city)")
        category = st.selectbox("Business category", CATEGORIES)
        st.markdown("##### 02 // DOCUMENT VERIFICATION")
        d1, d2, d3 = st.columns(3)
        gst = d1.checkbox("GST registration submitted")
        lic = d2.checkbox("Business licence submitted")
        cert = d3.checkbox("Required certifications submitted")
        st.markdown("##### 03 // PERFORMANCE ASSESSMENT")
        a1, a2 = st.columns(2)
        delivery = a1.slider("On-time delivery (%)", 0, 100, 90)
        rating = a2.slider("Quality rating (1-5)", 1.0, 5.0, 4.0, .5)
        complaints = a1.number_input("Quality complaints", 0, 100, 0)
        financial = a2.select_slider("Financial stability", ["Poor", "Average", "Good"], value="Good")
        compliance = st.radio("Compliance status", ["Compliant", "Partial", "Non-compliant"], horizontal=True)
        go_btn = st.form_submit_button("⚡ RUN AI RISK SCAN")
    if go_btn:
        if not name.strip() or not reg.strip():
            st.error("Supplier name and registration number are required.")
        else:
            with st.status("SCANNING SUPPLIER…", expanded=True) as status:
                import time
                for line in ["Verifying mandatory documents", "Analysing delivery performance",
                             "Checking quality history", "Evaluating financial & compliance signals",
                             "Computing risk score"]:
                    st.write(f"› {line}…")
                    time.sleep(.35)
                new_id = db.add_supplier({
                    "name": name, "contact_person": contact, "email": email, "phone": phone,
                    "registration_number": reg, "category": category, "location": location,
                    "gst_submitted": gst, "license_submitted": lic, "certifications_submitted": cert,
                    "on_time_delivery_pct": delivery, "quality_rating": rating, "quality_complaints": complaints,
                    "financial_stability": financial, "compliance_status": compliance})
                status.update(label="SCAN COMPLETE", state="complete", expanded=False)
            st.session_state.last_added = new_id
            notify.supplier_added(db.get_supplier(new_id), st.session_state.user["username"])
    if st.session_state.get("last_added"):
        s = db.get_supplier(st.session_state.last_added)
        if s:
            st.markdown(f"<div class='panel'><div class='kicker'>SCAN RESULT</div><h3 style='margin:0'>{s['name']}</h3></div>",
                        unsafe_allow_html=True)
            l, r = st.columns([1, 1.3])
            l.plotly_chart(gauge(s["risk_score"], s["risk_level"]), key="g_new", config={"displayModeBar": False})
            l.markdown(f"<div style='text-align:center'>{badge(s['risk_level'])}</div>", unsafe_allow_html=True)
            with r:
                st.markdown("#### WHY THIS RATING")
                reasons_list(s["risk_reasons"])
            st.button("OPEN FULL REPORT & DECIDE →", on_click=go_to, args=("Supplier Details", s["id"]))


# ---------------------------------------------------------------- ALL SUPPLIERS
def suppliers_page():
    header("SUPPLIER REGISTRY", "ALL SUPPLIERS", "Search and filter by category, risk level and approval status")
    f1, f2, f3, f4 = st.columns([2, 1, 1, 1])
    q = f1.text_input("🔎 Search", placeholder="Name, registration no. or city")
    cat = f2.selectbox("Category", ["All"] + CATEGORIES)
    risk = f3.selectbox("Risk level", ["All"] + RISK_LEVELS)
    status = f4.selectbox("Status", ["All"] + STATUSES)
    rows = db.list_suppliers(search=q, category=cat, risk_level=risk, status=status)
    st.caption(f"{len(rows)} NODE(S) FOUND")
    if not rows:
        st.info("No suppliers match these filters.")
        return
    table = pd.DataFrame([{"ID": s["id"], "Supplier": s["name"], "Category": s["category"], "City": s["location"],
                           "Risk": {"Low": "🟢", "Medium": "🟡", "High": "🔴"}[s["risk_level"]] + " " + s["risk_level"],
                           "Score": s["risk_score"], "Status": STATUS_ICONS[s["status"]] + " " + s["status"]} for s in rows])
    st.dataframe(table, hide_index=True, column_config={
        "Score": st.column_config.ProgressColumn("Risk score", min_value=0, max_value=100, format="%d")})
    c1, c2, c3 = st.columns([2, 1, 1])
    opts = {s["id"]: f"#{s['id']} · {s['name']}" for s in rows}
    pick = c1.selectbox("Open supplier", list(opts), format_func=lambda i: opts[i])
    c2.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    c2.button("INSPECT →", on_click=go_to, args=("Supplier Details", pick))
    c3.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
    c3.download_button("⬇ EXPORT CSV", table.to_csv(index=False), "suppliers.csv", "text/csv")


# ---------------------------------------------------------------- SUPPLIER DETAILS
def details_page():
    header("NODE INSPECTION", "SUPPLIER DETAILS", "Full risk analysis, AI recommendation and approval decision")
    suppliers = db.list_suppliers()
    if not suppliers:
        st.info("No suppliers yet.")
        return
    opts = {s["id"]: f"#{s['id']} · {s['name']} ({s['risk_level']} · {s['status']})" for s in suppliers}
    if st.session_state.get("detail_select") not in opts:
        st.session_state.detail_select = suppliers[0]["id"]
    sid = st.selectbox("Select supplier", list(opts), format_func=lambda i: opts[i], key="detail_select")
    s = db.get_supplier(sid)

    flash = st.session_state.pop("flash", None)
    if flash == "Approved":
        st.balloons()
    if flash:
        st.toast(f"DECISION LOGGED: {flash}", icon=STATUS_ICONS.get(flash, "✅"))

    st.markdown(f"<div class='panel' style='border-color:{NEON[s['risk_level']]}'>"
                f"<div class='kicker'>NODE #{s['id']} · {s['category'].upper()}</div><h2 style='margin:2px 0'>{s['name']}</h2>"
                f"<div class='sub' style='margin:0'>📍 {s['location'] or '—'} · 🆔 {s['registration_number'] or '—'} · "
                f"👤 {s['contact_person'] or '—'} · ✉ {s['email'] or '—'} · ☎ {s['phone'] or '—'}</div>"
                f"<div style='margin-top:10px'>{badge(s['risk_level'])} &nbsp; "
                f"<span class='badge' style='--c:#7dd3fc'>{STATUS_ICONS[s['status']]} {s['status'].upper()}</span></div></div>",
                unsafe_allow_html=True)

    l, r = st.columns([1, 1.3])
    l.plotly_chart(gauge(s["risk_score"], s["risk_level"]), key=f"g_{sid}", config={"displayModeBar": False})
    with r:
        st.markdown("#### WHY THIS RATING")
        reasons_list(s["risk_reasons"])

    st.markdown("#### DOCUMENTS")
    d = st.columns(3)
    for col, (label, ok) in zip(d, [("GST registration", s["gst_submitted"]), ("Business licence", s["license_submitted"]),
                                    ("Certifications", s["certifications_submitted"])]):
        col.markdown(f"<div class='panel' style='padding:10px 14px;border-color:{'#22ff88' if ok else '#ff3b5c'}'>"
                     f"{'✅' if ok else '❌'} {label}</div>", unsafe_allow_html=True)

    st.markdown("#### PERFORMANCE")
    m = st.columns(5)
    m[0].metric("On-time delivery", f"{s['on_time_delivery_pct']:.0f}%")
    m[1].metric("Quality rating", f"{s['quality_rating']:.1f}/5")
    m[2].metric("Complaints", s["quality_complaints"])
    m[3].metric("Financial", s["financial_stability"])
    m[4].metric("Compliance", s["compliance_status"])

    features.show_ai_advice(s)

    st.markdown("#### ⚖ APPROVAL DECISION")
    if s["status"] != "Pending":
        st.info(f"Current: **{s['status']}**" + (f" by **{s['decided_by']}**" if s["decided_by"] else "")
                + (f" — “{s['decision_note']}”" if s["decision_note"] else ""))
    note = st.text_area("Decision note (optional)", key=f"note_{sid}", placeholder="e.g. Please submit ISO 9001 certificate")
    b = st.columns(3)
    for col, status, label in [(b[0], "Approved", "✅ APPROVE"), (b[1], "Rejected", "❌ REJECT"),
                               (b[2], "Documents Requested", "📄 REQUEST DOCUMENTS")]:
        if col.button(label, key=f"{status}_{sid}"):
            db.set_decision(sid, status, note, st.session_state.user["username"])
            notify.decision_made(s, status, st.session_state.user["username"], note)
            st.session_state.flash = status
            st.rerun()


# ---------------------------------------------------------------- MANAGE USERS (admin)
def users_page():
    header("ADMINISTRATION", "MANAGE USERS", "Administrator only · create logins for procurement managers")
    if st.session_state.user["role"] != "admin":
        st.error("ACCESS DENIED · administrators only")
        return
    st.dataframe(pd.DataFrame(db.list_users()), hide_index=True)
    with st.form("new_user", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        u = c1.text_input("Username")
        p = c2.text_input("Password", type="password")
        role = c3.selectbox("Role", ["manager", "admin"])
        if st.form_submit_button("+ CREATE USER"):
            if not u.strip() or not p:
                st.error("Username and password are required.")
            elif db.add_user(u, p, role):
                st.success(f"User {u} created as {role}.")
            else:
                st.error("That username already exists.")


# ---------------------------------------------------------------- NOTIFICATIONS
def notifications_page():
    header("ALERT CENTRE", "NOTIFICATIONS", "High-risk alerts, decisions and imports across the supply chain")
    me = st.session_state.user["username"]
    notes = notify.latest()
    c1, c2 = st.columns([3, 1])
    c1.caption(f"{notify.unread_count(me)} UNREAD · {len(notes)} TOTAL")
    if c2.button("✓ MARK ALL AS READ"):
        notify.mark_all_read(me)
        st.rerun()
    if not notes:
        st.info("No notifications yet.")
    for i, n in enumerate(notes):
        new = notify.is_unread(n, me)
        col = notify.COLORS.get(n["kind"], "#00e5ff")
        dot = "<span style='color:#ff3b5c'>● NEW</span>" if new else ""
        a, b = st.columns([6, 1])
        a.markdown(f"<div class='reason' style='--c:{col};animation-delay:{min(i, 10) * .05:.2f}s'>"
                   f"{notify.ICONS.get(n['kind'], '🛰️')} <b>{n['title']}</b> &nbsp;{dot}<br>"
                   f"<span style='color:#cfe8ff'>{n['message']}</span><br>"
                   f"<span style='color:#7dd3fc;font-size:.8rem'>{n['created_at']}</span></div>",
                   unsafe_allow_html=True)
        if n["supplier_id"]:
            b.button("OPEN →", key=f"n_{n['id']}", on_click=go_to, args=("Supplier Details", n["supplier_id"]))


# ================================================================ ROUTER (keep this at the very bottom)
if "user" not in st.session_state:
    login_page()
    st.stop()

user = st.session_state.user
PAGES = {
    "Dashboard": ("🛰️", dashboard_page),
    "Add Supplier": ("➕", add_supplier_page),
    "All Suppliers": ("📋", suppliers_page),
    "Supplier Details": ("🔍", details_page),
    "What-If Simulator": ("🎛️", features.what_if_page),
    "Excel Upload": ("📥", features.excel_upload_page),
    "Notifications": ("🔔", notifications_page),
}
if user["role"] == "admin":
    PAGES["Manage Users"] = ("👥", users_page)
if st.session_state.get("page") not in PAGES:
    st.session_state.page = "Dashboard"

# first run: seed a couple of alerts so the centre isn't empty
if not notify.latest(1):
    notify.add("info", "Neural Grid online", "Risk engine calibrated and supplier database connected.")
    high = [x for x in db.list_suppliers(risk_level="High") if x["status"] == "Pending"]
    if high:
        notify.add("alert", f"{len(high)} high-risk suppliers awaiting decision",
                   "Review them on the Dashboard or in Supplier Details.")

# pop-up toasts for new alerts (not on first load)
newest = notify.latest(5)
top_id = newest[0]["id"] if newest else 0
if "toast_id" not in st.session_state:
    st.session_state.toast_id = top_id
for n in reversed([n for n in newest if n["id"] > st.session_state.toast_id]):
    st.toast(f"{n['title']}: {n['message'][:90]}", icon=notify.ICONS.get(n["kind"], "🔔"))
st.session_state.toast_id = max(st.session_state.toast_id, top_id)
unread = notify.unread_count(user["username"])

with st.sidebar:
    st.markdown("<div class='title' style='font-size:1.15rem'>🛰️ NEURAL GRID</div>"
                "<div class='kicker'>TEAM SYNTAX TERRORISTS</div>", unsafe_allow_html=True)
    role = "ADMINISTRATOR" if user["role"] == "admin" else "PROCUREMENT MANAGER"
    st.markdown(f"<div class='panel' style='padding:10px 14px'>◉ <b>{user['username']}</b><br>"
                f"<span style='color:#7dd3fc;font-size:.8rem'>{role}</span></div>", unsafe_allow_html=True)
    st.radio("Navigate", list(PAGES), key="page", label_visibility="collapsed",
             format_func=lambda p: f"{PAGES[p][0]}  {p}" + (f"  ({unread})" if p == "Notifications" and unread else ""))
    if unread:
        st.markdown(f"<div class='badge High' style='--c:#ff3b5c;margin:6px 0'>🔔 {unread} NEW ALERT"
                    f"{'S' if unread > 1 else ''}</div>", unsafe_allow_html=True)
    st.markdown("---")
    if st.button("⏻ LOG OUT"):
        st.session_state.clear()
        st.rerun()

PAGES[st.session_state.page][1]()
