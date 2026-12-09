import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "cloud_analyzer.db"


def generate_pdf_report(output_path):

    conn = sqlite3.connect(DB_PATH)

    # Fetch total cost
    total_cost = pd.read_sql_query(
        "SELECT SUM(cost_usd) AS total FROM daily_charges",
        conn
    ).iloc[0]["total"]

    # Fetch service-wise costs
    service_data = pd.read_sql_query("""
        SELECT
            s.service_name,
            ROUND(SUM(dc.cost_usd), 2) AS total_cost
        FROM daily_charges dc
        JOIN resources r
            ON dc.resource_id = r.resource_id
        JOIN services s
            ON r.service_id = s.service_id
        GROUP BY s.service_name
        ORDER BY total_cost DESC
    """, conn)

    # Fetch resource utilization
    usage_data = pd.read_sql_query("""
        SELECT
            r.resource_name,
            ROUND(AVG(dc.cpu_utilization_pct), 2) AS avg_cpu,
            ROUND(SUM(dc.cost_usd), 2) AS total_cost
        FROM resources r
        JOIN daily_charges dc
            ON r.resource_id = dc.resource_id
        GROUP BY r.resource_id
        HAVING AVG(dc.cpu_utilization_pct) < 30
        ORDER BY total_cost DESC
        LIMIT 10
    """, conn)

    conn.close()

    if pd.isna(total_cost):
        total_cost = 0

    # Create PDF
    document = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
        fontSize=20,
        spaceAfter=15
    )

    story = []

    story.append(
        Paragraph(
            "CLOUD USAGE AND COST ANALYZER",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Cloud Expenditure and Optimization Report",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph("1. Executive Summary", styles["Heading2"])
    )

    summary_data = [
        ["Metric", "Value"],
        ["Total Cloud Expenditure", f"${total_cost:,.2f}"],
        ["Number of Services", str(len(service_data))],
        ["Underutilized Resources", str(len(usage_data))]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[270, 180]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")
    ]))

    story.append(summary_table)

    story.append(Spacer(1, 20))

    # Service cost report
    story.append(
        Paragraph("2. Service-wise Cost Analysis", styles["Heading2"])
    )

    service_table_data = [
        ["Service Name", "Total Cost (USD)"]
    ]

    for _, row in service_data.iterrows():

        service_table_data.append([
            str(row["service_name"]),
            f"${row['total_cost']:,.2f}"
        ])

    service_table = Table(
        service_table_data,
        colWidths=[270, 180]
    )

    service_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")
    ]))

    story.append(service_table)

    story.append(Spacer(1, 20))

    # Optimization report
    story.append(
        Paragraph(
            "3. Underutilized Resource Analysis",
            styles["Heading2"]
        )
    )

    usage_table_data = [
        ["Resource", "Average CPU", "Total Cost"]
    ]

    for _, row in usage_data.iterrows():

        usage_table_data.append([
            str(row["resource_name"]),
            f"{row['avg_cpu']}%",
            f"${row['total_cost']:,.2f}"
        ])

    if len(usage_table_data) == 1:
        usage_table_data.append([
            "No underutilized resources",
            "-",
            "-"
        ])

    usage_table = Table(
        usage_table_data,
        colWidths=[180, 120, 150]
    )

    usage_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")
    ]))

    story.append(usage_table)

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "4. Recommendations",
            styles["Heading2"]
        )
    )

    recommendations = [
        "Review resources with consistently low CPU utilization.",
        "Consider resizing oversized computing resources.",
        "Monitor service-wise expenditure regularly.",
        "Review idle resources before continuing to pay for them.",
        "Compare actual cloud expenditure against team budgets."
    ]

    for recommendation in recommendations:

        story.append(
            Paragraph(
                "• " + recommendation,
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 6))

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Note: This report uses synthetic academic project data. "
            "Cost optimization suggestions are estimates and require "
            "validation before implementation.",
            styles["Italic"]
        )
    )

    document.build(story)

    return output_path