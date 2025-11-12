from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from io import BytesIO
from app.models.proforma import ProForma
from app.models.deal import Deal


class PDFExporter:
    """Export pro forma to PDF format"""
    
    @staticmethod
    def export(proforma: ProForma, deal: Deal) -> BytesIO:
        """Export pro forma to PDF file (BytesIO)"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        story.append(Paragraph("Pro Forma Analysis", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Deal Information
        story.append(Paragraph("Deal Information", styles['Heading2']))
        deal_info = [
            ["Title:", deal.title or "N/A"],
            ["Address:", deal.address or "N/A"],
            ["City, State:", f"{deal.city or ''}, {deal.state or ''}"],
            ["Property Type:", deal.property_type.value if deal.property_type else "N/A"],
            ["Asking Price:", f"${deal.asking_price:,.0f}" if deal.asking_price else "N/A"],
        ]
        deal_table = Table(deal_info, colWidths=[2*inch, 4*inch])
        deal_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.grey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (1, 0), (1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(deal_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Key Metrics
        story.append(Paragraph("Key Metrics", styles['Heading2']))
        metrics_data = [
            ["Metric", "Value"],
            ["NOI", f"${proforma.noi:,.0f}" if proforma.noi else "N/A"],
            ["Cap Rate", f"{proforma.cap_rate:.2f}%" if proforma.cap_rate else "N/A"],
            ["IRR", f"{proforma.irr:.2f}%" if proforma.irr else "N/A"],
            ["Cash on Cash Return", f"{proforma.cash_on_cash_return:.2f}%" if proforma.cash_on_cash_return else "N/A"],
            ["NPV", f"${proforma.net_present_value:,.0f}" if proforma.net_present_value else "N/A"],
        ]
        metrics_table = Table(metrics_data, colWidths=[3*inch, 3*inch])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(metrics_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Cash Flow Summary (first 5 years)
        if proforma.cash_flow_statement:
            story.append(Paragraph("Cash Flow Summary (First 5 Years)", styles['Heading2']))
            cashflow_data = [["Year", "NOI", "Debt Service", "Cash Flow"]]
            for year_data in proforma.cash_flow_statement[:5]:
                cashflow_data.append([
                    str(year_data.get("year", "")),
                    f"${year_data.get('noi', 0):,.0f}",
                    f"${year_data.get('debt_service', 0):,.0f}",
                    f"${year_data.get('cash_flow', 0):,.0f}"
                ])
            
            cashflow_table = Table(cashflow_data, colWidths=[1*inch, 1.5*inch, 1.5*inch, 1.5*inch])
            cashflow_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(cashflow_table)
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer

