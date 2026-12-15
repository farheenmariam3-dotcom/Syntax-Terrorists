"""
seed_data.py - Team Syntax Terrorists (owner: Ritika)
30 demo suppliers (fictional companies) so the app looks real during the demo.
database.init_db() loads these automatically when the database is empty.
"""


def _s(name, contact, city, category, reg, gst, lic, cert, delivery, rating, complaints,
       financial, compliance, status="Pending", note=""):
    slug = name.lower().split()[0]
    return {
        "name": name, "contact_person": contact, "email": f"{contact.split()[0].lower()}@{slug}.in",
        "phone": f"+91 98{(sum(ord(c) * 7919 for c in name) * 104729) % 100000000:08d}", "registration_number": reg,
        "category": category, "location": city,
        "gst_submitted": gst, "license_submitted": lic, "certifications_submitted": cert,
        "on_time_delivery_pct": delivery, "quality_rating": rating, "quality_complaints": complaints,
        "financial_stability": financial, "compliance_status": compliance,
        "status": status, "decision_note": note, "decided_by": "manager" if status != "Pending" else "",
    }


RM, SP, EC, OT = "Raw Materials", "Spare Parts", "Electronic Components", "Other"
Y, N = True, False

SUPPLIERS = [
    # ---------- 12 strong suppliers (Low risk) ----------
    _s("Sahyadri Steel Works", "Anil Deshmukh", "Pune", RM, "U27100MH2009PTC191201", Y, Y, Y, 97, 4.8, 0, "Good", "Compliant", "Approved", "Excellent audit results"),
    _s("Kaveri Alloys Pvt Ltd", "Lakshmi Iyer", "Chennai", RM, "U27200TN2011PTC080332", Y, Y, Y, 95, 4.6, 0, "Good", "Compliant", "Approved"),
    _s("Precision Gears India", "Rohit Kulkarni", "Pune", SP, "U29130MH2013PTC245678", Y, Y, Y, 96, 3.9, 0, "Good", "Compliant", "Approved"),
    _s("VoltEdge Electronics", "Sneha Rao", "Bengaluru", EC, "U31900KA2015PTC082115", Y, Y, Y, 94, 4.5, 0, "Average", "Compliant"),
    _s("Aravalli Rubber Products", "Vikram Singh", "Gurugram", SP, "U25190HR2010PTC040921", Y, Y, Y, 93, 4.4, 1, "Good", "Compliant", "Approved"),
    _s("Coromandel Castings", "Priya Natarajan", "Chennai", RM, "U27310TN2008PTC068454", Y, Y, Y, 98, 4.9, 0, "Good", "Compliant", "Approved", "Preferred supplier"),
    _s("Nashik Brake Systems", "Amit Patil", "Nashik", SP, "U34300MH2012PTC233987", Y, Y, Y, 88, 4.3, 0, "Good", "Compliant"),
    _s("Sanand Lighting Tech", "Kiran Shah", "Ahmedabad", EC, "U31500GJ2016PTC092341", Y, Y, Y, 95, 4.6, 0, "Good", "Compliant", "Approved"),
    _s("Hosur Fasteners Ltd", "Murali Krishnan", "Hosur", SP, "U28990TN2007PTC064512", Y, Y, Y, 91, 3.8, 0, "Average", "Compliant"),
    _s("Indus Glass Works", "Farhan Qureshi", "Manesar", OT, "U26100HR2014PTC052870", Y, Y, Y, 89, 4.5, 1, "Good", "Compliant", "Approved"),
    _s("Deccan Wiring Harness", "Swati Joshi", "Aurangabad", EC, "U31300MH2017PTC298112", Y, Y, Y, 93, 4.4, 0, "Good", "Partial"),
    _s("Pithampur Polymers", "Rahul Verma", "Indore", RM, "U25200MP2013PTC030455", Y, Y, Y, 94, 4.5, 0, "Good", "Compliant", "Approved"),

    # ---------- 10 average suppliers (Medium risk) ----------
    _s("Shree Ganesh Auto Components", "Mahesh Jadhav", "Pune", SP, "U34100MH2015PTC260011", Y, Y, Y, 84, 3.6, 1, "Average", "Compliant"),
    _s("Bharat Seat Frames", "Neha Gupta", "Faridabad", SP, "U36100HR2016PTC061230", Y, Y, Y, 86, 3.8, 1, "Average", "Partial"),
    _s("Tamil Nadu Tyre Traders", "Senthil Kumar", "Chennai", SP, "U25110TN2014PTC095776", Y, Y, Y, 82, 3.5, 1, "Average", "Compliant", "Documents Requested", "Send latest ISO audit report"),
    _s("NovaChip Semiconductors", "Arjun Menon", "Hyderabad", EC, "U32100TG2018PTC124509", Y, Y, Y, 88, 3.9, 2, "Good", "Partial"),
    _s("Vindhya Paints & Coatings", "Pooja Sharma", "Bhopal", OT, "U24220MP2012PTC028765", Y, Y, Y, 85, 3.7, 1, "Average", "Partial"),
    _s("Konkan Copper Industries", "Sameer Naik", "Ratnagiri", RM, "U27200MH2011PTC219874", Y, Y, Y, 81, 3.4, 1, "Average", "Compliant"),
    _s("Rajkot Forgings", "Hardik Patel", "Rajkot", SP, "U28910GJ2010PTC060112", Y, Y, Y, 87, 3.3, 2, "Good", "Compliant"),
    _s("SparkLine Batteries", "Divya Reddy", "Bengaluru", EC, "U31400KA2019PTC125987", Y, Y, Y, 83, 3.6, 1, "Average", "Compliant"),
    _s("Ludhiana Bearings Co", "Gurpreet Singh", "Ludhiana", SP, "U29130PB2013PTC037451", Y, Y, Y, 89, 3.5, 2, "Average", "Compliant"),
    _s("Eastern Aluminium Rolling", "Subhash Das", "Kolkata", RM, "U27203WB2012PTC187665", Y, Y, Y, 84, 3.8, 1, "Good", "Partial"),

    # ---------- 8 risky suppliers (High risk) ----------
    _s("QuickFix Auto Spares", "Ravi Yadav", "Delhi", SP, "U50300DL2021PTC381234", N, Y, Y, 68, 2.4, 4, "Poor", "Partial", "Rejected", "GST registration not provided"),
    _s("Budget Electricals", "Manoj Tiwari", "Kanpur", EC, "U31900UP2020PTC134567", Y, N, N, 72, 2.8, 3, "Average", "Non-compliant"),
    _s("Metro Scrap & Metals", "Irfan Khan", "Mumbai", RM, "U37100MH2022PTC389012", N, N, Y, 65, 2.2, 5, "Poor", "Non-compliant", "Rejected", "Failed compliance check"),
    _s("Sunrise Plastic Moulders", "Deepak Chauhan", "Noida", OT, "U25209UP2019PTC118790", Y, Y, N, 78, 3.0, 2, "Poor", "Partial", "Documents Requested", "Upload IATF 16949 certificate"),
    _s("Express Cable Works", "Ajay Mishra", "Lucknow", EC, "U31300UP2020PTC129955", Y, Y, Y, 76, 3.2, 2, "Average", "Partial"),
    _s("Golden Gasket Suppliers", "Ramesh Bhatt", "Surat", SP, "U25190GJ2021PTC120443", N, Y, Y, 92, 4.0, 0, "Good", "Compliant"),
    _s("Apex Raw Materials Trading", "Sunil Saxena", "Jaipur", RM, "U51900RJ2022PTC080321", Y, N, Y, 85, 3.6, 1, "Average", "Compliant"),
    _s("FlashVolt Components", "Nikhil Bansal", "Gurugram", EC, "U31909HR2021PTC096120", Y, Y, Y, 79, 2.8, 1, "Poor", "Partial"),
]
