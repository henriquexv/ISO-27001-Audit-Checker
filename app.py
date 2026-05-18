from flask import Flask, render_template, request, redirect, url_for, jsonify, send_from_directory
import json
import os
from database import (
    init_db, create_audit, save_response, get_audit,
    get_all_audits, get_responses, finish_audit, get_audit_summary
)
from report_generator import generate_excel, generate_pdf

app = Flask(__name__)

# Carrega controles ISO 27001 do JSON
with open("data/controls.json", "r", encoding="utf-8") as f:
    CONTROLS_DATA = json.load(f)


def get_all_controls_flat():
    controls = []
    for cat in CONTROLS_DATA["categories"]:
        for ctrl in cat["controls"]:
            controls.append({**ctrl, "category": cat["name"], "category_id": cat["id"]})
    return controls


@app.route("/")
def index():
    audits = get_all_audits()
    return render_template("index.html", audits=audits)


@app.route("/new", methods=["GET", "POST"])
def new_audit():
    if request.method == "POST":
        company = request.form.get("company_name", "").strip()
        auditor = request.form.get("auditor_name", "").strip()
        scope = request.form.get("scope", "").strip()
        if company and auditor:
            audit_id = create_audit(company, auditor, scope)
            return redirect(url_for("audit_checklist", audit_id=audit_id))
    return render_template("new_audit.html")


@app.route("/audit/<int:audit_id>")
def audit_checklist(audit_id):
    audit = get_audit(audit_id)
    if not audit:
        return redirect(url_for("index"))
    responses = get_responses(audit_id)
    responses_map = {r["control_id"]: r for r in responses}
    all_controls = get_all_controls_flat()
    total = len(all_controls)
    answered = len(responses)
    progress = round((answered / total) * 100) if total else 0
    return render_template(
        "checklist.html",
        audit=audit,
        categories=CONTROLS_DATA["categories"],
        responses_map=responses_map,
        progress=progress,
        answered=answered,
        total=total
    )


@app.route("/audit/<int:audit_id>/respond", methods=["POST"])
def respond(audit_id):
    data = request.get_json()
    save_response(
        audit_id=audit_id,
        control_id=data["control_id"],
        control_name=data["control_name"],
        category=data["category"],
        status=data["status"],
        evidence=data.get("evidence", ""),
        observation=data.get("observation", "")
    )
    responses = get_responses(audit_id)
    all_controls = get_all_controls_flat()
    progress = round((len(responses) / len(all_controls)) * 100) if all_controls else 0
    return jsonify({"success": True, "progress": progress, "answered": len(responses)})


@app.route("/audit/<int:audit_id>/summary")
def audit_summary(audit_id):
    audit = get_audit(audit_id)
    if not audit:
        return redirect(url_for("index"))
    responses = get_responses(audit_id)
    summary = get_audit_summary(audit_id)
    all_controls = get_all_controls_flat()
    progress = round((len(responses) / len(all_controls)) * 100) if all_controls else 0
    return render_template(
        "summary.html",
        audit=audit,
        summary=summary,
        responses=responses,
        progress=progress
    )


@app.route("/audit/<int:audit_id>/finish", methods=["POST"])
def finish(audit_id):
    finish_audit(audit_id)
    return redirect(url_for("audit_summary", audit_id=audit_id))


@app.route("/audit/<int:audit_id>/export/excel")
def export_excel(audit_id):
    audit = get_audit(audit_id)
    responses = get_responses(audit_id)
    summary = get_audit_summary(audit_id)
    filename = generate_excel(audit, responses, summary)
    return send_from_directory("reports", filename, as_attachment=True)


@app.route("/audit/<int:audit_id>/export/pdf")
def export_pdf(audit_id):
    audit = get_audit(audit_id)
    responses = get_responses(audit_id)
    summary = get_audit_summary(audit_id)
    filename = generate_pdf(audit, responses, summary)
    return send_from_directory("reports", filename, as_attachment=True)


@app.route("/audit/<int:audit_id>/api/summary")
def api_summary(audit_id):
    summary = get_audit_summary(audit_id)
    return jsonify(summary)


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
