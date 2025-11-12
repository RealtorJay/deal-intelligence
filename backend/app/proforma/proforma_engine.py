from typing import Dict, List, Optional
from app.models.deal import Deal
from app.models.proforma import ProForma
import numpy as np


class ProFormaEngine:
    """Pro forma calculation engine for real estate deals"""
    
    def __init__(self):
        pass
    
    def generate_proforma(
        self,
        deal: Deal,
        projection_years: int = 10,
        assumptions: Optional[Dict] = None
    ) -> ProForma:
        """
        Generate a pro forma for a deal
        
        Args:
            deal: Deal object
            projection_years: Number of years to project
            assumptions: Optional assumptions dict with:
                - income_growth_rate: Annual income growth (default 0.03 = 3%)
                - expense_growth_rate: Annual expense growth (default 0.03 = 3%)
                - vacancy_rate: Vacancy rate (default 0.05 = 5%)
                - cap_ex_rate: Capital expenditure rate (default 0.02 = 2% of income)
                - discount_rate: Discount rate for NPV/IRR (default 0.10 = 10%)
                - loan_amount: Loan amount (optional, uses deal.loan_amount if available)
                - interest_rate: Interest rate (optional, uses deal.interest_rate if available)
                - loan_term_years: Loan term in years (default 30)
        """
        # Default assumptions
        default_assumptions = {
            "income_growth_rate": 0.03,  # 3% annual growth
            "expense_growth_rate": 0.03,  # 3% annual growth
            "vacancy_rate": 0.05,  # 5% vacancy
            "cap_ex_rate": 0.02,  # 2% of income for CapEx
            "discount_rate": 0.10,  # 10% discount rate
            "loan_term_years": 30
        }
        
        if assumptions:
            default_assumptions.update(assumptions)
        
        assumptions = default_assumptions
        
        # Get base financials from deal
        base_income = deal.gross_rent or (deal.noi + (deal.operating_expenses or 0)) if deal.noi else 0
        base_expenses = deal.operating_expenses or 0
        base_noi = deal.noi or (base_income - base_expenses)
        
        # Apply vacancy
        effective_income = base_income * (1 - assumptions["vacancy_rate"])
        
        # Generate year-by-year projections
        income_statement = []
        expense_statement = []
        cash_flow_statement = []
        
        current_income = effective_income
        current_expenses = base_expenses
        
        # Loan calculations
        loan_amount = assumptions.get("loan_amount") or deal.loan_amount or 0
        interest_rate = assumptions.get("interest_rate") or deal.interest_rate or 0.05
        loan_term_years = assumptions.get("loan_term_years", 30)
        
        # Calculate annual debt service
        annual_debt_service = 0
        if loan_amount > 0 and interest_rate > 0:
            monthly_rate = interest_rate / 12
            num_payments = loan_term_years * 12
            if monthly_rate > 0:
                monthly_payment = loan_amount * (
                    monthly_rate * (1 + monthly_rate) ** num_payments
                ) / ((1 + monthly_rate) ** num_payments - 1)
                annual_debt_service = monthly_payment * 12
            else:
                annual_debt_service = loan_amount / loan_term_years
        
        for year in range(1, projection_years + 1):
            # Income
            year_income = current_income
            cap_ex = year_income * assumptions["cap_ex_rate"]
            net_income = year_income - cap_ex
            
            # Expenses
            year_expenses = current_expenses
            
            # NOI
            year_noi = net_income - year_expenses
            
            # Cash flow (NOI - debt service)
            year_cash_flow = year_noi - annual_debt_service
            
            income_statement.append({
                "year": year,
                "gross_income": year_income,
                "vacancy": year_income * assumptions["vacancy_rate"],
                "effective_income": net_income,
                "cap_ex": cap_ex
            })
            
            expense_statement.append({
                "year": year,
                "operating_expenses": year_expenses,
                "total_expenses": year_expenses
            })
            
            cash_flow_statement.append({
                "year": year,
                "noi": year_noi,
                "debt_service": annual_debt_service,
                "cash_flow": year_cash_flow
            })
            
            # Grow for next year
            current_income = current_income * (1 + assumptions["income_growth_rate"])
            current_expenses = current_expenses * (1 + assumptions["expense_growth_rate"])
        
        # Calculate key metrics
        # Cap Rate (using first year NOI)
        first_year_noi = cash_flow_statement[0]["noi"]
        purchase_price = deal.asking_price or 0
        cap_rate = (first_year_noi / purchase_price * 100) if purchase_price > 0 else 0
        
        # Cash on Cash Return
        down_payment = purchase_price - loan_amount if loan_amount < purchase_price else purchase_price * 0.2
        first_year_cash_flow = cash_flow_statement[0]["cash_flow"]
        cash_on_cash_return = (first_year_cash_flow / down_payment * 100) if down_payment > 0 else 0
        
        # NPV and IRR
        discount_rate = assumptions["discount_rate"]
        cash_flows = [cf["cash_flow"] for cf in cash_flow_statement]
        # Add initial investment (negative)
        all_cash_flows = [-down_payment] + cash_flows
        
        # NPV (manual calculation since np.npv is deprecated)
        npv = sum([cf / (1 + discount_rate) ** i for i, cf in enumerate(all_cash_flows)]) if len(all_cash_flows) > 0 else 0
        
        # IRR (using numpy financial functions or manual calculation)
        try:
            from numpy_financial import irr as np_irr
            irr_value = np_irr(all_cash_flows)
            irr = irr_value * 100 if irr_value and not (np.isnan(irr_value) or np.isinf(irr_value)) else 0
        except ImportError:
            # Fallback: simple IRR approximation
            try:
                # Use a simple iterative approach for IRR
                irr = 0
                for rate in np.arange(0, 2, 0.01):
                    npv_test = sum([cf / (1 + rate) ** i for i, cf in enumerate(all_cash_flows)])
                    if abs(npv_test) < 1000:  # Close to zero
                        irr = rate * 100
                        break
            except:
                irr = 0
        except:
            irr = 0
        
        # Create ProForma object
        proforma = ProForma(
            deal_id=deal.id,
            income_statement=income_statement,
            expense_statement=expense_statement,
            cash_flow_statement=cash_flow_statement,
            assumptions=assumptions,
            noi=first_year_noi,
            cap_rate=cap_rate,
            irr=irr,
            cash_on_cash_return=cash_on_cash_return,
            net_present_value=npv,
            projection_years=projection_years
        )
        
        return proforma

