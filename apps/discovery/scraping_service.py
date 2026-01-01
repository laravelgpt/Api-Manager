"""Web Scraping Service for fetching and parsing HTML content."""

import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlparse
import time


class WebScrapingService:
    """Service for fetching and parsing web content to extract API information."""
    
    def __init__(self, timeout: int = 10, max_retries: int = 3):
        """
        Initialize the web scraping service.
        
        Args:
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
        """
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_page(self, url: str) -> Optional[Dict]:
        """
        Fetch a web page and return its content.
        
        Args:
            url: URL to fetch
            
        Returns:
            Dictionary with content, status_code, and headers or None on failure
        """
        for attempt in range(self.max_retries):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                
                return {
                    'content': response.text,
                    'status_code': response.status_code,
                    'headers': dict(response.headers),
                    'url': response.url,  # Final URL after redirects
                }
            except requests.exceptions.RequestException as e:
                if attempt == self.max_retries - 1:
                    return None
                time.sleep(2 ** attempt)  # Exponential backoff
        
        return None
    
    def parse_html(self, html_content: str) -> Optional[BeautifulSoup]:
        """
        Parse HTML content using BeautifulSoup.
        
        Args:
            html_content: HTML string to parse
            
        Returns:
            BeautifulSoup object or None on failure
        """
        try:
            return BeautifulSoup(html_content, 'lxml')
        except Exception:
            try:
                return BeautifulSoup(html_content, 'html.parser')
            except Exception:
                return None
    
    def extract_scripts(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """
        Extract JavaScript files and inline scripts from HTML.
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative paths
            
        Returns:
            List of dictionaries with script information
        """
        scripts = []
        
        # Extract external script sources
        for script_tag in soup.find_all('script', src=True):
            src = script_tag.get('src')
            absolute_url = urljoin(base_url, src)
            scripts.append({
                'type': 'external',
                'url': absolute_url,
                'content': None,
            })
        
        # Extract inline scripts
        for script_tag in soup.find_all('script', src=False):
            content = script_tag.string
            if content:
                scripts.append({
                    'type': 'inline',
                    'url': None,
                    'content': content,
                })
        
        return scripts
    
    def extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """
        Extract all links from HTML.
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative paths
            
        Returns:
            List of absolute URLs
        """
        links = []
        
        for link_tag in soup.find_all('a', href=True):
            href = link_tag.get('href')
            absolute_url = urljoin(base_url, href)
            
            # Only include HTTP/HTTPS links
            if urlparse(absolute_url).scheme in ['http', 'https']:
                links.append(absolute_url)
        
        return list(set(links))  # Remove duplicates
    
    def extract_api_references(self, soup: BeautifulSoup) -> List[str]:
        """
        Extract API references from code blocks and pre tags.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of potential API reference texts
        """
        references = []
        
        # Extract from code blocks
        for code_tag in soup.find_all(['code', 'pre']):
            text = code_tag.get_text()
            if text:
                references.append(text)
        
        return references
    
    def extract_meta_info(self, soup: BeautifulSoup) -> Dict:
        """
        Extract metadata from HTML head.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Dictionary with metadata
        """
        meta_info = {
            'title': '',
            'description': '',
            'keywords': [],
        }
        
        # Extract title
        title_tag = soup.find('title')
        if title_tag:
            meta_info['title'] = title_tag.get_text().strip()
        
        # Extract description
        desc_tag = soup.find('meta', attrs={'name': 'description'})
        if desc_tag:
            meta_info['description'] = desc_tag.get('content', '').strip()
        
        # Extract keywords
        keywords_tag = soup.find('meta', attrs={'name': 'keywords'})
        if keywords_tag:
            keywords_str = keywords_tag.get('content', '')
            meta_info['keywords'] = [k.strip() for k in keywords_str.split(',')]
        
        return meta_info
    
    def fetch_script_content(self, script_url: str) -> Optional[str]:
        """
        Fetch the content of an external JavaScript file.
        
        Args:
            script_url: URL of the JavaScript file
            
        Returns:
            Script content or None on failure
        """
        try:
            response = self.session.get(script_url, timeout=self.timeout)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException:
            return None
    
    def extract_json_ld(self, soup: BeautifulSoup) -> List[Dict]:
        """
        Extract JSON-LD structured data from HTML.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of JSON-LD objects
        """
        import json
        json_ld_data = []
        
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                data = json.loads(script.string)
                json_ld_data.append(data)
            except (json.JSONDecodeError, TypeError):
                continue
        
        return json_ld_data
    
    def scan_page(self, url: str) -> Optional[Dict]:
        """
        Comprehensive scan of a web page.
        
        Args:
            url: URL to scan
            
        Returns:
            Dictionary with all extracted information
        """
        # Fetch the page
        page_data = self.fetch_page(url)
        if not page_data:
            return None
        
        # Parse HTML
        soup = self.parse_html(page_data['content'])
        if not soup:
            return None
        
        # Extract all information
        result = {
            'url': url,
            'final_url': page_data['url'],
            'status_code': page_data['status_code'],
            'headers': page_data['headers'],
            'content': page_data['content'],
            'meta_info': self.extract_meta_info(soup),
            'scripts': self.extract_scripts(soup, page_data['url']),
            'links': self.extract_links(soup, page_data['url']),
            'api_references': self.extract_api_references(soup),
            'json_ld': self.extract_json_ld(soup),
        }
        
        return result
"""Web Scraping Service for fetching and parsing HTML content."""

import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
from urllib.parse import urljoin, urlparse
import time


class WebScrapingService:
    """Service for fetching and parsing web content to extract API information."""
    
    def __init__(self, timeout: int = 10, max_retries: int = 3):
        """
        Initialize the web scraping service.
        
        Args:
            timeout: Request timeout in seconds
            max_retries: Maximum number of retry attempts
        """
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_page(self, url: str) -> Optional[Dict]:
        """
        Fetch a web page and return its content.
        
        Args:
            url: URL to fetch
            
        Returns:
            Dictionary with content, status_code, and headers or None on failure
        """
        for attempt in range(self.max_retries):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                
                return {
                    'content': response.text,
                    'status_code': response.status_code,
                    'headers': dict(response.headers),
                    'url': response.url,  # Final URL after redirects
                }
            except requests.exceptions.RequestException as e:
                if attempt == self.max_retries - 1:
                    return None
                time.sleep(2 ** attempt)  # Exponential backoff
        
        return None
    
    def parse_html(self, html_content: str) -> Optional[BeautifulSoup]:
        """
        Parse HTML content using BeautifulSoup.
        
        Args:
            html_content: HTML string to parse
            
        Returns:
            BeautifulSoup object or None on failure
        """
        try:
            return BeautifulSoup(html_content, 'lxml')
        except Exception:
            try:
                return BeautifulSoup(html_content, 'html.parser')
            except Exception:
                return None
    
    def extract_scripts(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """
        Extract JavaScript files and inline scripts from HTML.
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative paths
            
        Returns:
            List of dictionaries with script information
        """
        scripts = []
        
        # Extract external script sources
        for script_tag in soup.find_all('script', src=True):
            src = script_tag.get('src')
            absolute_url = urljoin(base_url, src)
            scripts.append({
                'type': 'external',
                'url': absolute_url,
                'content': None,
            })
        
        # Extract inline scripts
        for script_tag in soup.find_all('script', src=False):
            content = script_tag.string
            if content:
                scripts.append({
                    'type': 'inline',
                    'url': None,
                    'content': content,
                })
        
        return scripts
    
    def extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """
        Extract all links from HTML.
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative paths
            
        Returns:
            List of absolute URLs
        """
        links = []
        
        for link_tag in soup.find_all('a', href=True):
            href = link_tag.get('href')
            absolute_url = urljoin(base_url, href)
            
            # Only include HTTP/HTTPS links
            if urlparse(absolute_url).scheme in ['http', 'https']:
                links.append(absolute_url)
        
        return list(set(links))  # Remove duplicates
    
    def extract_api_references(self, soup: BeautifulSoup) -> List[str]:
        """
        Extract API references from code blocks and pre tags.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of potential API reference texts
        """
        references = []
        
        # Extract from code blocks
        for code_tag in soup.find_all(['code', 'pre']):
            text = code_tag.get_text()
            if text:
                references.append(text)
        
        return references
    
    def extract_meta_info(self, soup: BeautifulSoup) -> Dict:
        """
        Extract metadata from HTML head.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Dictionary with metadata
        """
        meta_info = {
            'title': '',
            'description': '',
            'keywords': [],
        }
        
        # Extract title
        title_tag = soup.find('title')
        if title_tag:
            meta_info['title'] = title_tag.get_text().strip()
        
        # Extract description
        desc_tag = soup.find('meta', attrs={'name': 'description'})
        if desc_tag:
            meta_info['description'] = desc_tag.get('content', '').strip()
        
        # Extract keywords
        keywords_tag = soup.find('meta', attrs={'name': 'keywords'})
        if keywords_tag:
            keywords_str = keywords_tag.get('content', '')
            meta_info['keywords'] = [k.strip() for k in keywords_str.split(',')]
        
        return meta_info
    
    def fetch_script_content(self, script_url: str) -> Optional[str]:
        """
        Fetch the content of an external JavaScript file.
        
        Args:
            script_url: URL of the JavaScript file
            
        Returns:
            Script content or None on failure
        """
        try:
            response = self.session.get(script_url, timeout=self.timeout)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException:
            return None
    
    def extract_json_ld(self, soup: BeautifulSoup) -> List[Dict]:
        """
        Extract JSON-LD structured data from HTML.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of JSON-LD objects
        """
        import json
        json_ld_data = []
        
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                data = json.loads(script.string)
                json_ld_data.append(data)
            except (json.JSONDecodeError, TypeError):
                continue
        
        return json_ld_data
    
    def scan_page(self, url: str) -> Optional[Dict]:
        """
        Comprehensive scan of a web page.
        
        Args:
            url: URL to scan
            
        Returns:
            Dictionary with all extracted information
        """
        # Fetch the page
        page_data = self.fetch_page(url)
        if not page_data:
            return None
        
        # Parse HTML
        soup = self.parse_html(page_data['content'])
        if not soup:
            return None
        
        # Extract all information
        result = {
            'url': url,
            'final_url': page_data['url'],
            'status_code': page_data['status_code'],
            'headers': page_data['headers'],
            'content': page_data['content'],
            'meta_info': self.extract_meta_info(soup),
            'scripts': self.extract_scripts(soup, page_data['url']),
            'links': self.extract_links(soup, page_data['url']),
            'api_references': self.extract_api_references(soup),
            'json_ld': self.extract_json_ld(soup),
        }
        
        return result
