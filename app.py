"""Blood Link - Match hospital requests with nearby eligible donors"""
from flask import Response, flash, redirect, request, session, url_for
import kit
from kit import create_app as _create_app, execute, get_row, insert, money, one, page, query, rows, update_row
COMPATIBLE = {
    "O-": ["O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"],
    "O+": ["O+", "A+", "B+", "AB+"],
    "A-": ["A-", "A+", "AB-", "AB+"],
    "A+": ["A+", "AB+"],
    "B-": ["B-", "B+", "AB-", "AB+"],
    "B+": ["B+", "AB+"],
    "AB-": ["AB-", "AB+"],
    "AB+": ["AB+"],
}


def can_donate(donor_type, recipient_type):
    return recipient_type in COMPATIBLE.get(donor_type, [])


def days_since(value):
    if not value:
        return 9999
    try:
        from datetime import date
        d = date.fromisoformat(str(value)[:10])
        return (date.today() - d).days
    except ValueError:
        return 9999


def eligible(donor):
    return days_since(donor["last_donation"]) >= 90

SPEC = {'title': 'Blood Link', 'subtitle': 'Match hospital requests with nearby eligible donors', 'tables': {'donors': {'label': 'Donors', 'display': 'name', 'columns': {'name': {'label': 'Donor', 'type': 'text', 'required': True}, 'blood_type': {'label': 'Blood type', 'type': 'select', 'options': ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+']}, 'district': {'label': 'District', 'type': 'text'}, 'phone': {'label': 'Phone', 'type': 'text'}, 'last_donation': {'label': 'Last donation', 'type': 'date'}}}, 'requests': {'label': 'Requests', 'display': 'hospital', 'columns': {'hospital': {'label': 'Hospital', 'type': 'text', 'required': True}, 'blood_type': {'label': 'Blood type', 'type': 'select', 'options': ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+']}, 'units': {'label': 'Units', 'type': 'integer', 'required': True}, 'urgency': {'label': 'Urgency', 'type': 'select', 'options': ['routine', 'urgent', 'critical']}, 'status': {'label': 'Status', 'type': 'select', 'options': ['open', 'fulfilled']}}}, 'donations': {'label': 'Donations', 'columns': {'donor_id': {'label': 'Donor', 'type': 'relation', 'relation': 'donors', 'display': 'name'}, 'request_id': {'label': 'Request', 'type': 'relation', 'relation': 'requests', 'display': 'hospital'}, 'date': {'label': 'Date', 'type': 'date'}}}}, 'stats': [{'label': 'Donors', 'sql': 'SELECT COUNT(*) FROM donors'}, {'label': 'Open requests', 'sql': "SELECT COUNT(*) FROM requests WHERE status='open'"}, {'label': 'Units needed', 'sql': "SELECT COALESCE(SUM(units),0) FROM requests WHERE status='open'"}], 'seed': {'donors': [{'name': 'Aline Uwase', 'blood_type': 'O-', 'district': 'Gasabo', 'phone': '0788000031', 'last_donation': '2026-06-01'}, {'name': 'Eric Niyonzima', 'blood_type': 'A+', 'district': 'Kicukiro', 'phone': '0788000032', 'last_donation': '2026-11-20'}, {'name': 'Claudine Mukamana', 'blood_type': 'B+', 'district': 'Nyarugenge', 'phone': '0788000033', 'last_donation': '2026-01-15'}], 'requests': [{'hospital': 'CHUK', 'blood_type': 'A+', 'units': 2, 'urgency': 'critical', 'status': 'open'}, {'hospital': 'King Faisal', 'blood_type': 'O-', 'units': 1, 'urgency': 'urgent', 'status': 'open'}]}}

def create(db_path=None):
    app = _create_app(SPEC, db_path=db_path)
    @app.route("/requests/<int:rid>/fulfill", methods=["POST"])
    def fulfill(rid):
        req = get_row("requests", rid)
        if not req:
            return page("Not found", "<p>Request not found.</p>"), 404
        if req["status"] != "open":
            flash("This request is already fulfilled.", "error")
            return redirect("/t/requests/")
        match = None
        for donor in rows("donors"):
            if can_donate(donor["blood_type"], req["blood_type"]) and eligible(donor):
                match = donor
                break
        if not match:
            flash("No eligible compatible donor right now.", "error")
            return redirect("/t/requests/")
        execute("UPDATE requests SET status='fulfilled' WHERE id=?", (rid,))
        insert("donations", {"donor_id": match["id"], "request_id": rid, "date": kit.today_iso()})
        execute("UPDATE donors SET last_donation=? WHERE id=?", (kit.today_iso(), match["id"]))
        flash("%s matched to %s." % (match["name"], req["hospital"]), "success")
        return redirect("/t/requests/")


    @app.route("/donors/<int:did>")
    def donor(did):
        d = get_row("donors", did)
        if not d:
            return page("Not found", "<p>Donor not found.</p>"), 404
        body = "<div class='card'><p><strong>%s</strong> - %s</p><p>%s</p><p>Last donation: %s</p>" \
               "<p>%s</p></div>" % (
                   kit.esc(d["name"]), kit.esc(d["blood_type"]), kit.esc(d["district"] or ""),
                   kit.esc(d["last_donation"] or "never"),
                   "Eligible now" if eligible(d) else "Wait %d more days" % (90 - days_since(d["last_donation"])))
        return page(d["name"], body, "Donor profile")
    return app

app = create()

if __name__ == "__main__":
    app.run(debug=True)
