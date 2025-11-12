import logging
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlencode
from bs4 import BeautifulSoup
from app.scrapers.scraper_base import BaseScraper
from app.scrapers.data_normalizer import DataNormalizer

logger = logging.getLogger(__name__)


class CoStarScraper(BaseScraper):
    """Scraper for CoStar commercial real estate listings"""
    
    BASE_URL = "https://www.costar.com"
    SEARCH_URL = "https://www.costar.com/properties"
    
    def __init__(self, delay_seconds: float = 3.0, use_selenium: bool = True):
        super().__init__(delay_seconds=delay_seconds, use_selenium=use_selenium)
        self.normalizer = DataNormalizer()
    
    def scrape_listings(self, search_params: Optional[Dict] = None) -> List[Dict]:
        """Scrape listings from CoStar search results"""
        listings = []
        
        try:
            search_url = self._build_search_url(search_params or {})
            logger.info(f"Scraping CoStar search: {search_url}")
            
            soup = self._fetch_page(search_url)
            self._rate_limit()
            
            listing_urls = self._extract_listing_urls(soup)
            logger.info(f"Found {len(listing_urls)} listings")
            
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
            logger.error(f"Error scraping CoStar listings: {e}")
            raise
        
        return listings
    
    def _build_search_url(self, params: Dict) -> str:
        """Build CoStar search URL from parameters"""
        query_params = {}
        
        if 'location' in params:
            query_params['location'] = params['location']
        if 'property_type' in params:
            query_params['propertyType'] = params['property_type']
        
        if query_params:
            return f"{self.SEARCH_URL}?{urlencode(query_params)}"
        return self.SEARCH_URL
    
    def _extract_listing_urls(self, soup: BeautifulSoup) -> List[str]:
        """Extract listing URLs from search results"""
        urls = []
        listing_links = soup.find_all('a', href=True)
        
        for link in listing_links:
            href = link.get('href', '')
            if '/property/' in href or '/listing/' in href:
                full_url = urljoin(self.BASE_URL, href)
                if full_url not in urls:
                    urls.append(full_url)
        
        return urls[:50]
    
    def scrape_listing_detail(self, listing_url: str) -> Optional[Dict]:
        """Scrape detailed information for a single CoStar listing"""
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
                'asking_price': self._extract_price(soup),
                'cap_rate': self._extract_cap_rate(soup),
                'noi': self._extract_noi(soup),
            }
            
            normalized_data = self.normalizer.normalize_to_deal_dict(raw_data, 'costar')
            return normalized_data
            
        except Exception as e:
            logger.error(f"Error scraping listing detail {listing_url}: {e}")
            return None
    
    def _extract_source_id(self, url: str) -> str:
        """Extract source ID from URL"""
        parts = url.split('/')
        for part in parts:
            if part.isdigit():
                return part
        return url.split('/')[-1] or url
    
    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract listing title"""
        selectors = ['h1.property-title', 'h1.listing-title', 'h1']
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return self._extract_text(element)
        return None
    
    def _extract_description(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract listing description"""
        selectors = ['.property-description', '.listing-description', '.description']
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return self._extract_text(element)
        return None
    
    def _extract_address(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract property address"""
        selectors = ['.property-address', '.listing-address', 'address']
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return self._extract_text(element)
        return None
    
    def _extract_property_type(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract property type"""
        selectors = ['.property-type', '[data-testid="property-type"]']
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return self._extract_text(element)
        return None
    
    def _extract_square_feet(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract square footage"""
        text_content = soup.get_text()
        import re
        match = re.search(r'(\d{1,3}(?:,\d{3})*)\s*(?:sq\.?\s*ft\.?|SF)', text_content, re.IGNORECASE)
        if match:
            return match.group(1)
        return None
    
    def _extract_price(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract asking price"""
        selectors = ['.price', '.asking-price', '[data-testid="price"]']
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                text = self._extract_text(element)
                if '$' in text:
                    return text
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

