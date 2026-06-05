import io

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def generate_pdf_report(report_data: dict, user_name: str, filename: str, sources: list[dict]) -> bytes:
    buffer = io.BytesIO()
    document = SimpleDocTemplate(buffer)
    styles = getSampleStyleSheet()

    story = [
        Paragraph("SecureAI Analysis Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph(f"User: {user_name}", styles["Normal"]),
        Paragraph(f"Filename: {filename}", styles["Normal"]),
        Spacer(1, 12),
        Paragraph(f"AI Score: {float(report_data.get('ai_score') or 0.0):.4f}", styles["Normal"]),
        Paragraph(f"Human Score: {float(report_data.get('human_score') or 0.0):.4f}", styles["Normal"]),
        Paragraph(f"Plagiarism Score: {float(report_data.get('plagiarism_score') or 0.0):.4f}", styles["Normal"]),
        Paragraph(f"Readability Score: {float(report_data.get('readability_score') or 0.0):.2f}", styles["Normal"]),
        Paragraph(f"Grade Level: {float(report_data.get('grade_level') or 0.0):.2f}", styles["Normal"]),
        Spacer(1, 12),
        Paragraph("Flagged Sources", styles["Heading2"]),
    ]

    if sources:
        for source in sources:
            story.append(
                Paragraph(
                    f"Source: {source.get('source_url', 'N/A')} | Similarity: {float(source.get('similarity') or 0.0):.4f}",
                    styles["Normal"],
                )
            )
    else:
        story.append(Paragraph("No flagged sources.", styles["Normal"]))

    document.build(story)
    return buffer.getvalue()
