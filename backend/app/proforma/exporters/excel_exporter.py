from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from io import BytesIO
from app.models.proforma import ProForma
from app.models.deal import Deal


class ExcelExporter:
    """Export pro forma to Excel format"""
    
    @staticmethod
    def export(proforma: ProForma, deal: Deal) -> BytesIO:
        """Export pro forma to Excel file (BytesIO)"""
        wb = Workbook()
        
        # Remove default sheet
        wb.remove(wb.active)
        
        # Summary sheet
        summary_ws = wb.create_sheet("Summary")
        ExcelExporter._add_summary_sheet(summary_ws, proforma, deal)
        
        # Income Statement sheet
        if proforma.income_statement:
            income_ws = wb.create_sheet("Income Statement")
            ExcelExporter._add_statement_sheet(income_ws, proforma.income_statement, "Income Statement")
        
        # Expense Statement sheet
        if proforma.expense_statement:
            expense_ws = wb.create_sheet("Expense Statement")
            ExcelExporter._add_statement_sheet(expense_ws, proforma.expense_statement, "Expense Statement")
        
        # Cash Flow sheet
        if proforma.cash_flow_statement:
            cashflow_ws = wb.create_sheet("Cash Flow")
            ExcelExporter._add_statement_sheet(cashflow_ws, proforma.cash_flow_statement, "Cash Flow Statement")
        
        # Save to BytesIO
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        return output
    
    @staticmethod
    def _add_summary_sheet(ws, proforma: ProForma, deal: Deal):
        """Add summary sheet with key metrics"""
        # Deal info
        ws['A1'] = "Deal Information"
        ws['A1'].font = Font(bold=True, size=14)
        ws['A2'] = "Title:"
        ws['B2'] = deal.title or "N/A"
        ws['A3'] = "Address:"
        ws['B3'] = deal.address or "N/A"
        ws['A4'] = "Property Type:"
        ws['B4'] = deal.property_type.value if deal.property_type else "N/A"
        ws['A5'] = "Asking Price:"
        ws['B5'] = f"${deal.asking_price:,.0f}" if deal.asking_price else "N/A"
        
        # Metrics
        ws['A7'] = "Key Metrics"
        ws['A7'].font = Font(bold=True, size=14)
        ws['A8'] = "NOI:"
        ws['B8'] = f"${proforma.noi:,.0f}" if proforma.noi else "N/A"
        ws['A9'] = "Cap Rate:"
        ws['B9'] = f"{proforma.cap_rate:.2f}%" if proforma.cap_rate else "N/A"
        ws['A10'] = "IRR:"
        ws['B10'] = f"{proforma.irr:.2f}%" if proforma.irr else "N/A"
        ws['A11'] = "Cash on Cash Return:"
        ws['B11'] = f"{proforma.cash_on_cash_return:.2f}%" if proforma.cash_on_cash_return else "N/A"
        ws['A12'] = "NPV:"
        ws['B12'] = f"${proforma.net_present_value:,.0f}" if proforma.net_present_value else "N/A"
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 30
    
    @staticmethod
    def _add_statement_sheet(ws, data: list, title: str):
        """Add a statement sheet with data"""
        if not data:
            return
        
        # Header
        ws['A1'] = title
        ws['A1'].font = Font(bold=True, size=14)
        
        # Column headers
        headers = list(data[0].keys())
        for col_idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=3, column=col_idx, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        
        # Data rows
        for row_idx, row_data in enumerate(data, start=4):
            for col_idx, header in enumerate(headers, start=1):
                value = row_data.get(header)
                ws.cell(row=row_idx, column=col_idx, value=value)
        
        # Adjust column widths
        for col_idx in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col_idx)].width = 15

