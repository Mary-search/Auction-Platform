from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas


def generate_lot_expertise_pdf(lot) -> bytes:
    """Generate a clean official-style Expertise Report PDF for an AuctionLot."""
    buf = BytesIO()
    p = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    # Header bar
    p.setFillColor(colors.HexColor("#0A1628"))
    p.rect(0, height - 90, width, 90, fill=1, stroke=0)

    p.setFillColor(colors.white)
    p.setFont("Helvetica-Bold", 16)
    p.drawString(40, height - 42, "DIRECTION DES DOMAINES DE L'ÉTAT — ROYAUME DU MAROC")
    p.setFont("Helvetica", 10)
    p.setFillColor(colors.HexColor("#10B981"))
    p.drawString(40, height - 62, f"RAPPORT D'EXPERTISE TECHNIQUE OFFICIEL • {lot.lot_code}")

    y = height - 130
    p.setFillColor(colors.HexColor("#0F172A"))
    p.setFont("Helvetica-Bold", 14)
    p.drawString(40, y, lot.title[:80])
    y -= 20
    p.setFont("Helvetica", 10)
    p.setFillColor(colors.HexColor("#475569"))
    p.drawString(40, y, lot.subtitle[:95] if lot.subtitle else "Vente publique domaniale")

    y -= 30
    p.setStrokeColor(colors.HexColor("#E2E8F0"))
    p.line(40, y, width - 40, y)

    y -= 28
    p.setFillColor(colors.HexColor("#0A1628"))
    p.setFont("Helvetica-Bold", 11)
    p.drawString(40, y, "1. Informations Générales & Conditions Financières")
    y -= 20

    rows = [
        ("Code du lot", lot.lot_code),
        ("Catégorie", lot.category.name),
        ("Dépôt / Localisation", lot.depot.name if lot.depot else "Parc DDE"),
        ("Mise à prix initiale", f"{int(lot.starting_price):,} MAD".replace(",", " ")),
        ("Pas d'enchère minimal", f"+{int(lot.min_increment):,} MAD".replace(",", " ")),
        ("Caution requise", f"{int(lot.deposit_percent)}% de chaque offre"),
        ("Clôture des offres", lot.ends_at.strftime("%d/%m/%Y %H:%M")),
    ]
    p.setFont("Helvetica", 10)
    for label, val in rows:
        p.setFillColor(colors.HexColor("#64748B"))
        p.drawString(45, y, f"{label} :")
        p.setFillColor(colors.HexColor("#0F172A"))
        p.drawString(210, y, str(val))
        y -= 18

    y -= 14
    p.setFillColor(colors.HexColor("#0A1628"))
    p.setFont("Helvetica-Bold", 11)
    p.drawString(40, y, "2. Spécifications Techniques Relevées")
    y -= 20
    p.setFont("Helvetica", 10)
    for spec in lot.specifications.all():
        p.setFillColor(colors.HexColor("#64748B"))
        p.drawString(45, y, f"{spec.label} :")
        p.setFillColor(colors.HexColor("#0F172A"))
        p.drawString(210, y, spec.value[:70])
        y -= 18
        if y < 120:
            p.showPage()
            y = height - 60

    if lot.description:
        y -= 14
        p.setFillColor(colors.HexColor("#0A1628"))
        p.setFont("Helvetica-Bold", 11)
        p.drawString(40, y, "3. Observations & Conditions de Délivrance")
        y -= 18
        p.setFont("Helvetica", 9.5)
        p.setFillColor(colors.HexColor("#334155"))
        text_obj = p.beginText(45, y)
        for line in (lot.description + "\n" + (lot.delivery_conditions or "")).splitlines():
            text_obj.textLine(line[:95])
        p.drawText(text_obj)

    p.setFont("Helvetica", 8)
    p.setFillColor(colors.HexColor("#94A3B8"))
    p.drawString(40, 35, "Document généré par la Plateforme Officielle des Domaines de l'État — Royaume du Maroc.")
    p.showPage()
    p.save()
    return buf.getvalue()
