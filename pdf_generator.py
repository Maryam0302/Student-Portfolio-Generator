from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable

def build_portfolio_pdf(data):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=18*mm,
                            leftMargin=18*mm, topMargin=18*mm, bottomMargin=18*mm)
    styles = getSampleStyleSheet()
    name_style = ParagraphStyle("Name", parent=styles["Title"], alignment=TA_CENTER,
                                 textColor=colors.HexColor("#17365D"), fontSize=22)
    sub_style = ParagraphStyle("Sub", parent=styles["Normal"], alignment=TA_CENTER,
                                textColor=colors.HexColor("#475569"))
    heading = ParagraphStyle("Section", parent=styles["Heading2"],
                             textColor=colors.HexColor("#17365D"), spaceBefore=12)
    story = []

    def add_text(text, style=styles["BodyText"]):
        story.append(Paragraph(escape(str(text)).replace("\n", "<br/>"), style))
        story.append(Spacer(1, 5))

    add_text(data.get("full_name") or "Student Name", name_style)
    add_text(data.get("headline") or "Student Portfolio", sub_style)
    contact = " | ".join(x for x in [data.get("email"), data.get("phone"), data.get("location")] if x)
    if contact:
        add_text(contact, sub_style)
    story.append(HRFlowable(width="100%", color=colors.HexColor("#CBD5E1")))

    sections = [
        ("About Me", data.get("about", "")),
        ("Education", data.get("education", [])),
        ("Skills", data.get("skills", [])),
        ("Projects", data.get("projects", [])),
        ("Achievements", data.get("achievements", [])),
        ("Interests", data.get("interests", [])),
        ("Links", [x for x in [data.get("linkedin"), data.get("github")] if x]),
    ]
    for title, content in sections:
        story.append(Paragraph(escape(title), heading))
        if isinstance(content, list):
            for item in content or ["Not provided."]:
                add_text("• " + item)
        else:
            add_text(content or "Not provided.")
    doc.build(story)
    return buffer.getvalue()

