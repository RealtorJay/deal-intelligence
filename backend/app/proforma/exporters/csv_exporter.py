import pandas as pd
from io import StringIO
from app.models.proforma import ProForma
from app.models.deal import Deal


class CSVExporter:
    """Export pro forma to CSV format"""
    
    @staticmethod
    def export(proforma: ProForma, deal: Deal) -> str:
        """Export pro forma to CSV string"""
        # Combine all statements into a single DataFrame
        income_df = pd.DataFrame(proforma.income_statement or [])
        expense_df = pd.DataFrame(proforma.expense_statement or [])
        cashflow_df = pd.DataFrame(proforma.cash_flow_statement or [])
        
        # Merge on year
        if not income_df.empty and not cashflow_df.empty:
            df = income_df.merge(cashflow_df, on='year', how='outer')
            if not expense_df.empty:
                df = df.merge(expense_df, on='year', how='outer')
        elif not cashflow_df.empty:
            df = cashflow_df
        else:
            df = pd.DataFrame()
        
        # Add summary row
        summary_data = {
            "year": "Summary",
            "noi": proforma.noi,
            "cap_rate": proforma.cap_rate,
            "irr": proforma.irr,
            "cash_on_cash_return": proforma.cash_on_cash_return,
            "net_present_value": proforma.net_present_value
        }
        
        # Convert to CSV
        output = StringIO()
        df.to_csv(output, index=False)
        
        # Add summary section
        output.write("\n\nSummary Metrics\n")
        for key, value in summary_data.items():
            output.write(f"{key},{value}\n")
        
        return output.getvalue()

