from typing import Dict, Optional
from app.models.deal import Deal, PropertyType
import re


class DataNormalizer:
    """Normalizes data from different sources into unified Deal schema"""
    
    PROPERTY_TYPE_MAPPING = {
        'office': PropertyType.OFFICE,
        'retail': PropertyType.RETAIL,
        'industrial': PropertyType.INDUSTRIAL,
        'warehouse': PropertyType.INDUSTRIAL,
        'multifamily': PropertyType.MULTIFAMILY,
        'apartment': PropertyType.MULTIFAMILY,
        'mixed-use': PropertyType.MIXED_USE,
        'mixed use': PropertyType.MIXED_USE,
    }
    
    STATE_ABBREVIATIONS = {
        'alabama': 'AL', 'alaska': 'AK', 'arizona': 'AZ', 'arkansas': 'AR',
        'california': 'CA', 'colorado': 'CO', 'connecticut': 'CT', 'delaware': 'DE',
        'florida': 'FL', 'georgia': 'GA', 'hawaii': 'HI', 'idaho': 'ID',
        'illinois': 'IL', 'indiana': 'IN', 'iowa': 'IA', 'kansas': 'KS',
        'kentucky': 'KY', 'louisiana': 'LA', 'maine': 'ME', 'maryland': 'MD',
        'massachusetts': 'MA', 'michigan': 'MI', 'minnesota': 'MN', 'mississippi': 'MS',
        'missouri': 'MO', 'montana': 'MT', 'nebraska': 'NE', 'nevada': 'NV',
        'new hampshire': 'NH', 'new jersey': 'NJ', 'new mexico': 'NM', 'new york': 'NY',
        'north carolina': 'NC', 'north dakota': 'ND', 'ohio': 'OH', 'oklahoma': 'OK',
        'oregon': 'OR', 'pennsylvania': 'PA', 'rhode island': 'RI', 'south carolina': 'SC',
        'south dakota': 'SD', 'tennessee': 'TN', 'texas': 'TX', 'utah': 'UT',
        'vermont': 'VT', 'virginia': 'VA', 'washington': 'WA', 'west virginia': 'WV',
        'wisconsin': 'WI', 'wyoming': 'WY', 'district of columbia': 'DC'
    }
    
    @staticmethod
    def normalize_property_type(property_type: Optional[str]) -> Optional[PropertyType]:
        """Normalize property type string to enum"""
        if not property_type:
            return None
        
        property_type_lower = property_type.lower().strip()
        
        # Direct mapping
        if property_type_lower in DataNormalizer.PROPERTY_TYPE_MAPPING:
            return DataNormalizer.PROPERTY_TYPE_MAPPING[property_type_lower]
        
        # Partial matching
        for key, value in DataNormalizer.PROPERTY_TYPE_MAPPING.items():
            if key in property_type_lower:
                return value
        
        return PropertyType.OTHER
    
    @staticmethod
    def normalize_state(state: Optional[str]) -> Optional[str]:
        """Normalize state name to abbreviation"""
        if not state:
            return None
        
        state_upper = state.upper().strip()
        
        # Already an abbreviation (2 letters)
        if len(state_upper) == 2:
            return state_upper
        
        # Full state name
        state_lower = state.lower().strip()
        return DataNormalizer.STATE_ABBREVIATIONS.get(state_lower, state_upper)
    
    @staticmethod
    def normalize_price(price_text: Optional[str]) -> Optional[float]:
        """Extract price from text"""
        if not price_text:
            return None
        
        # Remove currency symbols, commas, spaces
        cleaned = re.sub(r'[^\d.]', '', str(price_text))
        try:
            return float(cleaned)
        except ValueError:
            return None
    
    @staticmethod
    def normalize_square_feet(sqft_text: Optional[str]) -> Optional[float]:
        """Extract square footage from text"""
        if not sqft_text:
            return None
        
        # Extract numbers, handle formats like "10,000 sq ft" or "10000"
        cleaned = re.sub(r'[^\d.]', '', str(sqft_text))
        try:
            return float(cleaned)
        except ValueError:
            return None
    
    @staticmethod
    def normalize_cap_rate(cap_rate_text: Optional[str]) -> Optional[float]:
        """Extract cap rate from text"""
        if not cap_rate_text:
            return None
        
        # Extract percentage, handle formats like "5.5%" or "0.055"
        cleaned = re.sub(r'[^\d.]', '', str(cap_rate_text))
        try:
            value = float(cleaned)
            # If value > 1, assume it's a percentage (e.g., 5.5)
            # Otherwise, assume it's a decimal (e.g., 0.055)
            return value if value > 1 else value * 100
        except ValueError:
            return None
    
    @staticmethod
    def normalize_percentage(percentage_text: Optional[str]) -> Optional[float]:
        """Extract percentage from text"""
        if not percentage_text:
            return None
        
        cleaned = re.sub(r'[^\d.]', '', str(percentage_text))
        try:
            value = float(cleaned)
            return value if value > 1 else value * 100
        except ValueError:
            return None
    
    @staticmethod
    def parse_address(address_text: Optional[str]) -> Dict[str, Optional[str]]:
        """Parse address into components"""
        if not address_text:
            return {
                'address': None,
                'city': None,
                'state': None,
                'zip_code': None
            }
        
        # Simple parsing - can be enhanced
        parts = address_text.split(',')
        address = parts[0].strip() if len(parts) > 0 else address_text
        
        city = None
        state = None
        zip_code = None
        
        if len(parts) > 1:
            city = parts[1].strip()
        if len(parts) > 2:
            state_zip = parts[2].strip().split()
            if len(state_zip) > 0:
                state = DataNormalizer.normalize_state(state_zip[0])
            if len(state_zip) > 1:
                zip_code = state_zip[1]
        
        return {
            'address': address,
            'city': city,
            'state': state,
            'zip_code': zip_code
        }
    
    @staticmethod
    def normalize_to_deal_dict(raw_data: Dict, source: str) -> Dict:
        """Normalize raw scraped data to Deal model format"""
        # Parse address if it's a string
        address_data = raw_data.get('address')
        if isinstance(address_data, str):
            parsed_address = DataNormalizer.parse_address(address_data)
        else:
            parsed_address = {
                'address': raw_data.get('address'),
                'city': raw_data.get('city'),
                'state': raw_data.get('state'),
                'zip_code': raw_data.get('zip_code')
            }
        
        return {
            'source': source,
            'source_id': str(raw_data.get('source_id', '')),
            'title': raw_data.get('title'),
            'description': raw_data.get('description'),
            'address': parsed_address.get('address'),
            'city': parsed_address.get('city'),
            'state': DataNormalizer.normalize_state(parsed_address.get('state')),
            'zip_code': parsed_address.get('zip_code'),
            'property_type': DataNormalizer.normalize_property_type(raw_data.get('property_type')),
            'square_feet': DataNormalizer.normalize_square_feet(raw_data.get('square_feet')),
            'lot_size': DataNormalizer.normalize_square_feet(raw_data.get('lot_size')),
            'year_built': raw_data.get('year_built'),
            'number_of_units': raw_data.get('number_of_units'),
            'asking_price': DataNormalizer.normalize_price(raw_data.get('asking_price')),
            'price_per_sqft': raw_data.get('price_per_sqft'),
            'cap_rate': DataNormalizer.normalize_cap_rate(raw_data.get('cap_rate')),
            'noi': DataNormalizer.normalize_price(raw_data.get('noi')),
            'gross_rent': DataNormalizer.normalize_price(raw_data.get('gross_rent')),
            'operating_expenses': DataNormalizer.normalize_price(raw_data.get('operating_expenses')),
            'occupancy_rate': DataNormalizer.normalize_percentage(raw_data.get('occupancy_rate')),
            'lease_type': raw_data.get('lease_type'),
            'tenant_quality': raw_data.get('tenant_quality'),
            'market_trend': raw_data.get('market_trend'),
            'debt_service_coverage': raw_data.get('debt_service_coverage'),
            'url': raw_data.get('url'),
        }

