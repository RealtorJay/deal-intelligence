import logging
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlencode
from bs4 import BeautifulSoup, Tag
from app.scrapers.scraper_base import BaseScraper
from app.scrapers.data_normalizer import DataNormalizer

logger = logging.getLogger(__name__)


class LoopNetScraper(BaseScraper):
    """Scraper for LoopNet commercial real estate listings"""
    
    BASE_URL = "https://www.loopnet.com"
    SEARCH_URL = "https://www.loopnet.com/search/commercial-real-estate"
    
    def __init__(self, delay_seconds: float = 3.0, use_selenium: bool = True):
        super().__init__(delay_seconds=delay_seconds, use_selenium=use_selenium)
        self.normalizer = DataNormalizer()
    
    def scrape_listings(self, search_params: Optional[Dict] = None) -> List[Dict]:
        """
        Scrape listings from LoopNet search results
        
        Args:
            search_params: Dictionary with search parameters like:
                - location: str (e.g., "New York, NY")
                - property_type: str
                - min_price: float
                - max_price: float
        """
        listings = []
        
        try:
            # Build search URL
            search_url = self._build_search_url(search_params or {})
            logger.info(f"Scraping LoopNet search: {search_url}")
            
            # Fetch search results page
            soup = self._fetch_page(search_url)
            self._rate_limit()
            
            # Extract listing URLs from search results
            listing_urls = self._extract_listing_urls(soup)
            logger.info(f"Found {len(listing_urls)} listings")
            
            # Scrape each listing
            for url in listing_urls:
                try:
                    listing_data = self.scrape_listing_detail(url)
                    if listing_data:
                        listings.append(listing_data)
                    self._rate_limit()
                except Exception as e:
                    logger.error(f"Error scraping listing {url}: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"Error scraping LoopNet listings: {e}")
            raise
        
        return listings
    
    def _build_search_url(self, params: Dict) -> str:
        """Build LoopNet search URL from parameters"""
        # LoopNet uses query parameters for search
        query_params = {}
        
        if 'location' in params:
            query_params['Location'] = params['location']
        if 'property_type' in params:
            query_params['PropertyType'] = params['property_type']
        if 'min_price' in params:
            query_params['MinPrice'] = params['min_price']
        if 'max_price' in params:
            query_params['MaxPrice'] = params['max_price']
        
        if query_params:
            return f"{self.SEARCH_URL}?{urlencode(query_params)}"
        return self.SEARCH_URL
    
    def _extract_listing_urls(self, soup: BeautifulSoup) -> List[str]:
        """Extract listing URLs from search results page"""
        urls = []
        
        # LoopNet search results typically have listings in specific containers
        # This is a generic implementation - actual selectors may need adjustment
        listing_links = soup.find_all('a', href=True)
        
        for link in listing_links:
            href = link.get('href', '')
            # LoopNet listing URLs typically contain '/property/' or '/listing/'
            if '/property/' in href or '/listing/' in href:
                full_url = urljoin(self.BASE_URL, href)
                if full_url not in urls:
                    urls.append(full_url)
        
        return urls[:50]  # Limit to first 50 listings
    
    def scrape_listing_detail(self, listing_url: str) -> Optional[Dict]:
        """Scrape detailed information for a single LoopNet listing"""
        try:
            logger.info(f"Scraping listing detail: {listing_url}")
            soup = self._fetch_page(listing_url)
            
            raw_data = {
                'source_id': self._extract_source_id(listing_url),
                'url': listing_url,
                'title': self._extract_title(soup),
                'description': self._extract_description(soup),
                'address': self._extract_address(soup),
                'property_type': self._extract_property_type(soup),
                'square_feet': self._extract_square_feet(soup),
                'lot_size': self._extract_lot_size(soup),
                'year_built': self._extract_year_built(soup),
                'number_of_units': self._extract_number_of_units(soup),
                'asking_price': self._extract_price(soup),
                'price_per_sqft': self._extract_price_per_sqft(soup),
                'cap_rate': self._extract_cap_rate(soup),
                'noi': self._extract_noi(soup),
                'gross_rent': self._extract_gross_rent(soup),
                'operating_expenses': self._extract_operating_expenses(soup),
                'occupancy_rate': self._extract_occupancy_rate(soup),
                'lease_type': self._extract_lease_type(soup),
                'tenant_quality': self._extract_tenant_quality(soup),
            }
            
            # Normalize the data
            normalized_data = self.normalizer.normalize_to_deal_dict(raw_data, 'loopnet')
            return normalized_data
            
        except Exception as e:
            logger.error(f"Error scraping listing detail {listing_url}: {e}")
            return None
    
    def _extract_source_id(self, url: str) -> str:
        """Extract source ID from URL"""
        # Extract ID from URL pattern like /property/12345678/
        parts = url.split('/')
        for part in parts:
            if part.isdigit():
                return part
        return url.split('/')[-1] or url
    
    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract listing title"""
        # Try multiple selectors
        selectors = [
            'h1.property-title',
            'h1.listing-title',
            'h1',
            '.property-header h1',
            '[data-testid="property-title"]'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return self._extract_text(element)
        return None
    
    def _extract_description(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract listing description"""
        selectors = [
            '.property-description',
            '.listing-description',
            '[data-testid="property-description"]',
            '.description'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return self._extract_text(element)
        return None
    
    def _extract_address(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract property address"""
        selectors = [
            '.property-address',
            '.listing-address',
            '[data-testid="property-address"]',
            'address',
            '.address'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return self._extract_text(element)
        return None
    
    def _extract_property_type(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract property type"""
        # Look for property type in various places
        selectors = [
            '.property-type',
            '[data-testid="property-type"]',
            '.property-details .type'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return self._extract_text(element)
        return None
    
    def _extract_square_feet(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract square footage"""
        # Look for square footage indicators
        text_content = soup.get_text()
        
        # Pattern matching for square footage
        import re
        patterns = [
            r'(\d{1,3}(?:,\d{3})*)\s*(?:sq\.?\s*ft\.?|SF|square feet)',
            r'(\d{1,3}(?:,\d{3})*)\s*(?:sqft|sq\.?ft\.?)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text_content, re.IGNORECASE)
            if match:
                return match.group(1)
        
        # Try structured selectors
        selectors = [
            '[data-testid="square-feet"]',
            '.square-feet',
            '.sqft'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return self._extract_text(element)
        return None
    
    def _extract_lot_size(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract lot size"""
        text_content = soup.get_text()
        import re
        match = re.search(r'(\d+(?:\.\d+)?)\s*(?:acres?|AC)', text_content, re.IGNORECASE)
        if match:
            return match.group(1)
        return None
    
    def _extract_year_built(self, soup: BeautifulSoup) -> Optional[int]:
        """Extract year built"""
        text_content = soup.get_text()
        import re
        match = re.search(r'(?:built|year built|constructed)[:\s]+(\d{4})', text_content, re.IGNORECASE)
        if match:
            try:
                return int(match.group(1))
            except ValueError:
                pass
        return None
    
    def _extract_number_of_units(self, soup: BeautifulSoup) -> Optional[int]:
        """Extract number of units"""
        text_content = soup.get_text()
        import re
        match = re.search(r'(\d+)\s*(?:units?|apartments?)', text_content, re.IGNORECASE)
        if match:
            try:
                return int(match.group(1))
            except ValueError:
                pass
        return None
    
    def _extract_price(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract asking price"""
        # Look for price indicators
        selectors = [
            '.price',
            '.asking-price',
            '[data-testid="price"]',
            '.property-price'
        ]
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                text = self._extract_text(element)
                if '$' in text or 'price' in text.lower():
                    return text
        
        # Pattern matching
        text_content = soup.get_text()
        import re
        match = re.search(r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', text_content)
        if match:
            return f"${match.group(1)}"
        return None
    
    def _extract_price_per_sqft(self, soup: BeautifulSoup) -> Optional[float]:
        """Extract price per square foot"""
        text_content = soup.get_text()
        import re
        match = re.search(r'\$(\d+(?:\.\d+)?)\s*(?:per|/)\s*(?:sq\.?\s*ft\.?|SF)', text_content, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                pass
        return None
    
    def _extract_cap_rate(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract cap rate"""
        text_content = soup.get_text()
        import re
        match = re.search(r'cap\s*rate[:\s]+(\d+(?:\.\d+)?)\s*%?', text_content, re.IGNORECASE)
        if match:
            return match.group(1) + '%'
        return None
    
    def _extract_noi(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract Net Operating Income"""
        text_content = soup.get_text()
        import re
        match = re.search(r'NOI[:\s]+\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', text_content, re.IGNORECASE)
        if match:
            return f"${match.group(1)}"
        return None
    
    def _extract_gross_rent(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract gross rent"""
        text_content = soup.get_text()
        import re
        match = re.search(r'gross\s*rent[:\s]+\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', text_content, re.IGNORECASE)
        if match:
            return f"${match.group(1)}"
        return None
    
    def _extract_operating_expenses(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract operating expenses"""
        text_content = soup.get_text()
        import re
        match = re.search(r'operating\s*expenses?[:\s]+\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', text_content, re.IGNORECASE)
        if match:
            return f"${match.group(1)}"
        return None
    
    def _extract_occupancy_rate(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract occupancy rate"""
        text_content = soup.get_text()
        import re
        match = re.search(r'occupancy[:\s]+(\d+(?:\.\d+)?)\s*%?', text_content, re.IGNORECASE)
        if match:
            return match.group(1) + '%'
        return None
    
    def _extract_lease_type(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract lease type"""
        text_content = soup.get_text()
        lease_types = ['NNN', 'Gross', 'Modified Gross', 'Net', 'Full Service']
        for lease_type in lease_types:
            if lease_type.lower() in text_content.lower():
                return lease_type
        return None
    
    def _extract_tenant_quality(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract tenant quality information"""
        text_content = soup.get_text()
        # Look for credit rating indicators
        if 'investment grade' in text_content.lower():
            return 'investment_grade'
        if 'credit worthy' in text_content.lower() or 'creditworthy' in text_content.lower():
            return 'credit_worthy'
        return None

