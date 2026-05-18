import openpyxl
from openpyxl.styles import Font, Fill, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter
from fpdf import FPDF
from datetime import datetime
import os

REPORTS_DIR = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

STATUS_LABELS = {
    "conforme": "Conforme",
    "parcialmente_conforme": "Parcialmente Conforme",
    "nao_conforme": "Não Conforme",
    "nao_aplicavel": "Não Aplicável"
}

STATUS_COLORS = {
    "conforme": "00B050",
    "parcialmente_conforme": "FFC000",
    "nao_conforme": "FF0000",
    "nao_aplicavel": "BFBFBF"
}


def generate_excel(audit, responses, summary):
    filename = f"auditoria_{audit['id']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    filepath = os.path.join(REPORTS_DIR, filename)

    wb = openpyxl.Workbook()

    # ── ABA 1: RESUMO EXECUTIVO ──────────────────────────────────────────
    ws_summary = wb.active
    ws_summary.title = "Resumo Executivo"
    ws_summary.column_dimensions["A"].width = 35
    ws_summary.column_dimensions["B"].width = 25

    header_font = Font(bold=True, size=14, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="1F3864")
    sub_font = Font(bold=True, size=11, color="FFFFFF")
    sub_fill = PatternFill("solid", fgColor="2E75B6")
    bold = Font(bold=True)

    def merged_header(ws, row, text, fill, font, cols="A:B"):
        col_start, col_end = cols.split(":")
        ws.merge_cells(f"{col_start}{row}:{col_end}{row}")
        cell = ws[f"{col_start}{row}"]
        cell.value = text
        cell.font = font
        cell.fill = fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[row].height = 25

    merged_header(ws_summary, 1, "RELATÓRIO DE AUDITORIA — ISO/IEC 27001:2022", header_fill, header_font)
    merged_header(ws_summary, 2, "Resumo Executivo", sub_fill, Font(bold=True, size=12, color="FFFFFF"))

    ws_summary.row_dimensions[3].height = 10

    info = [
        ("Empresa auditada", audit["company_name"]),
        ("Auditor responsável", audit["auditor_name"]),
        ("Escopo", audit["scope"] or "Não informado"),
        ("Data de início", audit["created_at"][:10]),
        ("Data de conclusão", audit["finished_at"][:10] if audit.get("finished_at") else "Em andamento"),
        ("Status", "Concluída" if audit["status"] == "concluida" else "Em andamento"),
    ]
    for i, (label, value) in enumerate(info, start=4):
        ws_summary[f"A{i}"].value = label
        ws_summary[f"A{i}"].font = bold
        ws_summary[f"B{i}"].value = value
        ws_summary.row_dimensions[i].height = 18

    ws_summary.row_dimensions[10].height = 10
    merged_header(ws_summary, 11, "RESULTADO GERAL", sub_fill, Font(bold=True, size=11, color="FFFFFF"))

    results = [
        ("Conformidade geral", f"{summary['conformidade_geral']}%"),
        ("Total de controles avaliados", summary["total"]),
        ("Controles conformes", summary["status_counts"].get("conforme", 0)),
        ("Controles parcialmente conformes", summary["status_counts"].get("parcialmente_conforme", 0)),
        ("Controles não conformes", summary["status_counts"].get("nao_conforme", 0)),
        ("Controles não aplicáveis", summary["status_counts"].get("nao_aplicavel", 0)),
    ]
    for i, (label, value) in enumerate(results, start=12):
        ws_summary[f"A{i}"].value = label
        ws_summary[f"A{i}"].font = bold
        ws_summary[f"B{i}"].value = value
        ws_summary.row_dimensions[i].height = 18

    ws_summary.row_dimensions[18].height = 10
    merged_header(ws_summary, 19, "RESULTADO POR CATEGORIA", sub_fill, Font(bold=True, size=11, color="FFFFFF"))

    row = 20
    for cat, data in summary["by_category"].items():
        ws_summary[f"A{row}"].value = cat
        ws_summary[f"A{row}"].font = bold
        ws_summary[f"B{row}"].value = f"{data['conformidade']}%"
        fill_color = "00B050" if data["conformidade"] >= 75 else ("FFC000" if data["conformidade"] >= 50 else "FF0000")
        ws_summary[f"B{row}"].fill = PatternFill("solid", fgColor=fill_color)
        ws_summary[f"B{row}"].font = Font(bold=True, color="FFFFFF")
        ws_summary[f"B{row}"].alignment = Alignment(horizontal="center")
        ws_summary.row_dimensions[row].height = 18
        row += 1

    # ── ABA 2: DETALHAMENTO DE CONTROLES ────────────────────────────────
    ws_detail = wb.create_sheet("Controles Detalhados")
    headers = ["Controle", "Nome", "Categoria", "Status", "Evidências", "Observações"]
    col_widths = [12, 40, 28, 22, 35, 35]

    for col, (h, w) in enumerate(zip(headers, col_widths), start=1):
        cell = ws_detail.cell(row=1, column=col, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F3864")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws_detail.column_dimensions[get_column_letter(col)].width = w

    ws_detail.row_dimensions[1].height = 22

    for row_num, r in enumerate(responses, start=2):
        ws_detail.cell(row=row_num, column=1, value=r["control_id"])
        ws_detail.cell(row=row_num, column=2, value=r["control_name"])
        ws_detail.cell(row=row_num, column=3, value=r["category"])
        status_cell = ws_detail.cell(row=row_num, column=4, value=STATUS_LABELS.get(r["status"], r["status"]))
        color = STATUS_COLORS.get(r["status"], "FFFFFF")
        status_cell.fill = PatternFill("solid", fgColor=color)
        status_cell.font = Font(bold=True, color="FFFFFF" if r["status"] != "nao_aplicavel" else "000000")
        status_cell.alignment = Alignment(horizontal="center")
        ws_detail.cell(row=row_num, column=5, value=r.get("evidence") or "")
        ws_detail.cell(row=row_num, column=6, value=r.get("observation") or "")
        ws_detail.row_dimensions[row_num].height = 18

    # ── ABA 3: NÃO CONFORMIDADES ─────────────────────────────────────────
    ws_nc = wb.create_sheet("Não Conformidades")
    nc_headers = ["Controle", "Nome", "Categoria", "Observações", "Prioridade"]
    nc_widths = [12, 40, 28, 45, 15]

    for col, (h, w) in enumerate(zip(nc_headers, nc_widths), start=1):
        cell = ws_nc.cell(row=1, column=col, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="C00000")
        cell.alignment = Alignment(horizontal="center")
        ws_nc.column_dimensions[get_column_letter(col)].width = w

    nc_list = [r for r in responses if r["status"] == "nao_conforme"]
    for i, r in enumerate(nc_list, start=2):
        ws_nc.cell(row=i, column=1, value=r["control_id"])
        ws_nc.cell(row=i, column=2, value=r["control_name"])
        ws_nc.cell(row=i, column=3, value=r["category"])
        ws_nc.cell(row=i, column=4, value=r.get("observation") or "")
        ws_nc.cell(row=i, column=5, value="Alta")
        ws_nc.row_dimensions[i].height = 18

    if not nc_list:
        ws_nc.merge_cells("A2:E2")
        ws_nc["A2"].value = "✅ Nenhuma não conformidade identificada"
        ws_nc["A2"].alignment = Alignment(horizontal="center")

    wb.save(filepath)
    return filename


def generate_pdf(audit, responses, summary):
    filename = f"auditoria_{audit['id']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(REPORTS_DIR, filename)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # ── CAPA ─────────────────────────────────────────────────────────────
    pdf.set_fill_color(31, 56, 100)
    pdf.rect(0, 0, 210, 60, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_y(15)
    pdf.cell(0, 10, "RELATÓRIO DE AUDITORIA", align="C", ln=True)
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, "ISO/IEC 27001:2022", align="C", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 10, audit["company_name"], align="C", ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(20)

    # ── INFORMAÇÕES DA AUDITORIA ─────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_fill_color(46, 117, 182)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 9, "  INFORMAÇÕES DA AUDITORIA", fill=True, ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 10)
    pdf.ln(2)

    info_items = [
        ("Empresa auditada", audit["company_name"]),
        ("Auditor responsável", audit["auditor_name"]),
        ("Escopo", audit["scope"] or "Não informado"),
        ("Data de início", audit["created_at"][:10]),
        ("Status", "Concluída" if audit["status"] == "concluida" else "Em andamento"),
    ]
    for label, value in info_items:
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(60, 7, f"  {label}:")
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 7, value, ln=True)

    pdf.ln(5)

    # ── RESULTADO GERAL ───────────────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_fill_color(46, 117, 182)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 9, "  RESULTADO GERAL", fill=True, ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    conformidade = summary["conformidade_geral"]
    color = (0, 176, 80) if conformidade >= 75 else ((255, 192, 0) if conformidade >= 50 else (255, 0, 0))

    pdf.set_font("Helvetica", "B", 28)
    pdf.set_text_color(*color)
    pdf.cell(0, 14, f"{conformidade}%", align="C", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, "Conformidade Geral", align="C", ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    counts = summary["status_counts"]
    stats = [
        ("Total avaliado", summary["total"]),
        ("Conformes", counts.get("conforme", 0)),
        ("Parcialmente conformes", counts.get("parcialmente_conforme", 0)),
        ("Não conformes", counts.get("nao_conforme", 0)),
        ("Não aplicáveis", counts.get("nao_aplicavel", 0)),
    ]
    col_w = 38
    pdf.set_font("Helvetica", "B", 9)
    for label, value in stats:
        pdf.cell(col_w, 8, label, border=1, align="C")
    pdf.ln()
    pdf.set_font("Helvetica", "", 9)
    for label, value in stats:
        pdf.cell(col_w, 8, str(value), border=1, align="C")
    pdf.ln(8)

    # ── RESULTADO POR CATEGORIA ───────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_fill_color(46, 117, 182)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 9, "  RESULTADO POR CATEGORIA", fill=True, ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    for cat, data in summary["by_category"].items():
        pct = data["conformidade"]
        color = (0, 176, 80) if pct >= 75 else ((255, 192, 0) if pct >= 50 else (255, 0, 0))
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(100, 8, f"  {cat}")
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(*color)
        pdf.cell(0, 8, f"{pct}%", ln=True)
        pdf.set_text_color(0, 0, 0)

        bar_width = pct * 1.5
        pdf.set_fill_color(*color)
        pdf.rect(15, pdf.get_y(), bar_width, 4, "F")
        pdf.ln(8)

    pdf.ln(5)

    # ── NÃO CONFORMIDADES ─────────────────────────────────────────────────
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_fill_color(192, 0, 0)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 9, "  NÃO CONFORMIDADES IDENTIFICADAS", fill=True, ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    nc_list = [r for r in responses if r["status"] == "nao_conforme"]
    if nc_list:
        for i, r in enumerate(nc_list, start=1):
            pdf.set_fill_color(255, 235, 235)
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(0, 7, f"  NC-{i:02d}: [{r['control_id']}] {r['control_name']}", fill=True, ln=True)
            pdf.set_font("Helvetica", "", 9)
            pdf.set_x(20)
            pdf.cell(30, 6, "Categoria:")
            pdf.cell(0, 6, r["category"], ln=True)
            if r.get("observation"):
                pdf.set_x(20)
                pdf.cell(30, 6, "Observação:")
                pdf.multi_cell(0, 6, r["observation"])
            pdf.ln(3)
    else:
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(0, 176, 80)
        pdf.cell(0, 10, "  ✅ Nenhuma não conformidade identificada.", ln=True)
        pdf.set_text_color(0, 0, 0)

    # ── RODAPÉ ───────────────────────────────────────────────────────────
    pdf.set_y(-20)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(130, 130, 130)
    pdf.cell(0, 5, f"Relatório gerado em {datetime.now().strftime('%d/%m/%Y às %H:%M')} | ISO 27001 Audit Checker", align="C")

    pdf.output(filepath)
    return filename
