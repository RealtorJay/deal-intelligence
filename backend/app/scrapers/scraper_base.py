import time
import random
import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from bs4 import BeautifulSoup
import requests
from app.config import settings

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Base class for all scrapers with common utilities"""
    
    def __init__(self, delay_seconds: Optional[float] = None, use_selenium: bool = True):
        self.delay_seconds = delay_seconds or settings.scraping_delay_seconds
        self.use_selenium = use_selenium
        self.user_agent = settings.user_agent
        self.driver: Optional[webdriver.Chrome] = None
        
    def _get_driver(self) -> webdriver.Chrome:
        """Initialize and return a Selenium WebDriver"""
        if self.driver is None:
            chrome_options = Options()
            chrome_options.add_argument(f"user-agent={self.user_agent}")
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            try:
                self.driver = webdriver.Chrome(options=chrome_options)
            except Exception as e:
                logger.error(f"Failed to initialize Chrome driver: {e}")
                raise
        
        return self.driver
    
    def _close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            try:
                self.driver.quit()
            except Exception as e:
                logger.error(f"Error closing driver: {e}")
            finally:
                self.driver = None
    
    def _rate_limit(self):
        """Apply rate limiting with random jitter"""
        delay = self.delay_seconds + random.uniform(0, 1)
        time.sleep(delay)
    
    def _retry_request(self, func, max_retries: int = 3, backoff_factor: float = 2.0):
        """Retry a function with exponential backoff"""
        for attempt in range(max_retries):
            try:
                return func()
            except Exception as e:
                if attempt == max_retries - 1:
                    logger.error(f"Request failed after {max_retries} attempts: {e}")
                    raise
                wait_time = backoff_factor ** attempt
                logger.warning(f"Request failed (attempt {attempt + 1}/{max_retries}), retrying in {wait_time}s: {e}")
                time.sleep(wait_time)
    
    def _fetch_page(self, url: str, use_selenium: Optional[bool] = None) -> BeautifulSoup:
        """Fetch a page and return BeautifulSoup object"""
        use_selenium = use_selenium if use_selenium is not None else self.use_selenium
        
        if use_selenium:
            return self._fetch_with_selenium(url)
        else:
            return self._fetch_with_requests(url)
    
    def _fetch_with_selenium(self, url: str) -> BeautifulSoup:
        """Fetch page using Selenium"""
        driver = self._get_driver()
        try:
            driver.get(url)
            # Wait for page to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            html = driver.page_source
            return BeautifulSoup(html, 'lxml')
        except TimeoutException:
            logger.error(f"Timeout loading page: {url}")
            raise
        except Exception as e:
            logger.error(f"Error fetching page with Selenium: {url}, {e}")
            raise
    
    def _fetch_with_requests(self, url: str) -> BeautifulSoup:
        """Fetch page using requests library"""
        headers = {
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        return BeautifulSoup(response.content, 'lxml')
    
    def _extract_text(self, element, default: str = "") -> str:
        """Safely extract text from BeautifulSoup element"""
        if element is None:
            return default
        text = element.get_text(strip=True) if hasattr(element, 'get_text') else str(element)
        return text.strip() if text else default
    
    def _extract_number(self, text: str, default: float = 0.0) -> float:
        """Extract number from text, removing currency symbols and commas"""
        if not text:
            return default
        # Remove currency symbols, commas, and whitespace
        cleaned = ''.join(c for c in text if c.isdigit() or c == '.' or c == '-')
        try:
            return float(cleaned)
        except ValueError:
            return default
    
    def _extract_percentage(self, text: str, default: float = 0.0) -> float:
        """Extract percentage from text"""
        if not text:
            return default
        cleaned = ''.join(c for c in text if c.isdigit() or c == '.' or c == '-')
        try:
            value = float(cleaned)
            # If value > 1, assume it's already a percentage (e.g., 5.5 for 5.5%)
            # Otherwise, assume it's a decimal (e.g., 0.055 for 5.5%)
            return value if value > 1 else value * 100
        except ValueError:
            return default
    
    @abstractmethod
    def scrape_listings(self, search_params: Optional[Dict] = None) -> List[Dict]:
        """Scrape listings from the source. Must be implemented by subclasses."""
        pass
    
    @abstractmethod
    def scrape_listing_detail(self, listing_url: str) -> Dict:
        """Scrape detailed information for a single listing. Must be implemented by subclasses."""
        pass
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - cleanup"""
        self._close_driver()

