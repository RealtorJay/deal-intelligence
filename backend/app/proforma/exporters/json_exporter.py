from typing import Dict
from app.models.proforma import ProForma
from app.models.deal import Deal
import json


class JSONExporter:
    """Export pro forma to JSON format"""
    
    @staticmethod
    def export(proforma: ProForma, deal: Deal) -> str:
        """Export pro forma to JSON string"""
        data = {
            "deal": {
                "id": deal.id,
                "title": deal.title,
                "address": deal.address,
                "city": deal.city,
                "state": deal.state,
                "property_type": deal.property_type.value if deal.property_type else None,
                "asking_price": deal.asking_price,
                "square_feet": deal.square_feet
            },
            "proforma": {
                "id": proforma.id,
                "noi": proforma.noi,
                "cap_rate": proforma.cap_rate,
                "irr": proforma.irr,
                "cash_on_cash_return": proforma.cash_on_cash_return,
                "net_present_value": proforma.net_present_value,
                "projection_years": proforma.projection_years,
                "assumptions": proforma.assumptions,
                "income_statement": proforma.income_statement,
                "expense_statement": proforma.expense_statement,
                "cash_flow_statement": proforma.cash_flow_statement
            }
        }
        
        return json.dumps(data, indent=2, default=str)

