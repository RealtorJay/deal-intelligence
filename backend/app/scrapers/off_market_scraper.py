import logging
from typing import Dict, List, Optional
from app.scrapers.scraper_base import BaseScraper
from app.scrapers.data_normalizer import DataNormalizer
import json
import csv
from io import StringIO

logger = logging.getLogger(__name__)


class OffMarketScraper(BaseScraper):
    """Framework for off-market sources (email parsing, database imports, CSV uploads)"""
    
    def __init__(self, delay_seconds: float = 0.0, use_selenium: bool = False):
        super().__init__(delay_seconds=delay_seconds, use_selenium=use_selenium)
        self.normalizer = DataNormalizer()
    
    def scrape_listings(self, search_params: Optional[Dict] = None) -> List[Dict]:
        """
        Scrape/import listings from off-market sources
        
        search_params can contain:
            - csv_data: CSV string data
            - json_data: JSON string data
            - file_path: Path to file to import
        """
        listings = []
        
        try:
            if not search_params:
                logger.warning("No search parameters provided for off-market scraper")
                return listings
            
            # Handle CSV import
            if 'csv_data' in search_params:
                listings = self._import_from_csv(search_params['csv_data'])
            elif 'json_data' in search_params:
                listings = self._import_from_json(search_params['json_data'])
            elif 'file_path' in search_params:
                listings = self._import_from_file(search_params['file_path'])
            else:
                logger.warning("No valid import data provided")
            
        except Exception as e:
            logger.error(f"Error importing off-market listings: {e}")
            raise
        
        return listings
    
    def scrape_listing_detail(self, listing_url: str) -> Optional[Dict]:
        """Not applicable for off-market - data is already provided"""
        return None
    
    def _import_from_csv(self, csv_data: str) -> List[Dict]:
        """Import listings from CSV data"""
        listings = []
        
        try:
            reader = csv.DictReader(StringIO(csv_data))
            for row in reader:
                raw_data = {
                    'source_id': row.get('id', ''),
                    'title': row.get('title', ''),
                    'description': row.get('description', ''),
                    'address': row.get('address', ''),
                    'city': row.get('city', ''),
                    'state': row.get('state', ''),
                    'property_type': row.get('property_type', ''),
                    'square_feet': row.get('square_feet', ''),
                    'asking_price': row.get('asking_price', ''),
                    'cap_rate': row.get('cap_rate', ''),
                    'noi': row.get('noi', ''),
                }
                
                normalized = self.normalizer.normalize_to_deal_dict(raw_data, 'off_market')
                listings.append(normalized)
        except Exception as e:
            logger.error(f"Error parsing CSV: {e}")
            raise
        
        return listings
    
    def _import_from_json(self, json_data: str) -> List[Dict]:
        """Import listings from JSON data"""
        listings = []
        
        try:
            data = json.loads(json_data)
            
            # Handle both single object and array
            if isinstance(data, list):
                items = data
            else:
                items = [data]
            
            for item in items:
                raw_data = {
                    'source_id': str(item.get('id', '')),
                    'title': item.get('title', ''),
                    'description': item.get('description', ''),
                    'address': item.get('address', ''),
                    'city': item.get('city', ''),
                    'state': item.get('state', ''),
                    'property_type': item.get('property_type', ''),
                    'square_feet': item.get('square_feet', ''),
                    'asking_price': item.get('asking_price', ''),
                    'cap_rate': item.get('cap_rate', ''),
                    'noi': item.get('noi', ''),
                }
                
                normalized = self.normalizer.normalize_to_deal_dict(raw_data, 'off_market')
                listings.append(normalized)
        except Exception as e:
            logger.error(f"Error parsing JSON: {e}")
            raise
        
        return listings
    
    def _import_from_file(self, file_path: str) -> List[Dict]:
        """Import listings from file"""
        try:
            with open(file_path, 'r') as f:
                if file_path.endswith('.csv'):
                    return self._import_from_csv(f.read())
                elif file_path.endswith('.json'):
                    return self._import_from_json(f.read())
                else:
                    raise ValueError(f"Unsupported file type: {file_path}")
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            raise

