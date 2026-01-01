"""Pattern Recognition Service for detecting API endpoints and authentication patterns."""

import re
from typing import List, Dict, Tuple
from urllib.parse import urlparse


class PatternRecognitionService:
    """Service for identifying API endpoint patterns and authentication requirements."""
    
    # API endpoint URL patterns
    API_URL_PATTERNS = [
        r'/api/',
        r'/rest/',
        r'/v\d+/',
        r'/graphql',
        r'/api/v\d+/',
        r'/rest/v\d+/',
        r'\.json$',
        r'\.xml$',
        r'/endpoint',
        r'/service',
    ]
    
    # Authentication patterns
    AUTH_PATTERNS = {
        'api_key': [
            r'api[_-]?key',
            r'apikey',
            r'key=',
            r'x-api-key',
        ],
        'bearer': [
            r'bearer\s+',
            r'authorization:\s*bearer',
            r'token:\s*bearer',
        ],
        'basic': [
            r'basic\s+auth',
            r'authorization:\s*basic',
            r'username.*password',
        ],
        'oauth': [
            r'oauth',
            r'access[_-]?token',
            r'client[_-]?id',
            r'client[_-]?secret',
        ],
    }
    
    # Documentation indicators
    DOC_INDICATORS = [
        'swagger',
        'openapi',
        'api-docs',
        'documentation',
        'postman',
        'redoc',
        'apidoc',
    ]
    
    def is_likely_api_endpoint(self, url: str) -> Tuple[bool, float]:
        """
        Determine if a URL is likely an API endpoint.
        
        Args:
            url: URL to check
            
        Returns:
            Tuple of (is_api, confidence_score)
        """
        confidence = 0.0
        
        # Check URL patterns
        for pattern in self.API_URL_PATTERNS:
            if re.search(pattern, url, re.IGNORECASE):
                confidence += 0.3
        
        # Check for common API protocols
        if urlparse(url).scheme in ['http', 'https']:
            confidence += 0.1
        
        # Check for common API-related keywords in path
        api_keywords = ['api', 'rest', 'service', 'endpoint', 'graphql', 'data']
        path = urlparse(url).path.lower()
        for keyword in api_keywords:
            if keyword in path:
                confidence += 0.2
                break
        
        # Limit confidence to 1.0
        confidence = min(confidence, 1.0)
        
        is_api = confidence >= 0.3
        return is_api, confidence
    
    def extract_api_urls(self, text: str, base_url: str = '') -> List[Dict]:
        """
        Extract potential API URLs from text content.
        
        Args:
            text: Text content to search
            base_url: Base URL for resolving relative URLs
            
        Returns:
            List of dictionaries with url and confidence score
        """
        urls = []
        
        # Find all URLs in the text
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+|/[a-zA-Z0-9/_\-\.]*'
        matches = re.finditer(url_pattern, text, re.IGNORECASE)
        
        for match in matches:
            url = match.group()
            
            # Resolve relative URLs if base_url provided
            if url.startswith('/') and base_url:
                parsed_base = urlparse(base_url)
                url = f"{parsed_base.scheme}://{parsed_base.netloc}{url}"
            
            # Check if it's likely an API endpoint
            is_api, confidence = self.is_likely_api_endpoint(url)
            
            if is_api:
                urls.append({
                    'url': url,
                    'confidence': confidence,
                })
        
        # Remove duplicates and sort by confidence
        unique_urls = {item['url']: item for item in urls}
        sorted_urls = sorted(unique_urls.values(), key=lambda x: x['confidence'], reverse=True)
        
        return sorted_urls
    
    def detect_authentication_type(self, text: str) -> Dict[str, float]:
        """
        Detect authentication type from text content.
        
        Args:
            text: Text content to analyze
            
        Returns:
            Dictionary mapping auth types to confidence scores
        """
        auth_scores = {}
        
        text_lower = text.lower()
        
        for auth_type, patterns in self.AUTH_PATTERNS.items():
            score = 0.0
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    score += 0.3
            
            if score > 0:
                auth_scores[auth_type] = min(score, 1.0)
        
        return auth_scores
    
    def detect_http_methods(self, text: str, url: str) -> List[str]:
        """
        Detect HTTP methods associated with a URL.
        
        Args:
            text: Text content containing the URL
            url: The specific URL to check for
            
        Returns:
            List of detected HTTP methods
        """
        methods = []
        http_methods = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS']
        
        # Find context around the URL
        url_escaped = re.escape(url)
        context_pattern = rf'.{{0,100}}{url_escaped}.{{0,100}}'
        matches = re.finditer(context_pattern, text, re.IGNORECASE | re.DOTALL)
        
        for match in matches:
            context = match.group()
            for method in http_methods:
                if re.search(rf'\b{method}\b', context, re.IGNORECASE):
                    if method not in methods:
                        methods.append(method)
        
        # Default to GET if no method detected
        if not methods:
            methods = ['GET']
        
        return methods
    
    def is_documentation_page(self, text: str, url: str) -> bool:
        """
        Check if the page is likely API documentation.
        
        Args:
            text: Page content
            url: Page URL
            
        Returns:
            True if likely documentation page
        """
        text_lower = text.lower()
        url_lower = url.lower()
        
        # Check URL for documentation indicators
        for indicator in self.DOC_INDICATORS:
            if indicator in url_lower:
                return True
        
        # Check page content for documentation indicators
        doc_keywords = ['api documentation', 'api reference', 'endpoints', 'swagger', 'openapi']
        for keyword in doc_keywords:
            if keyword in text_lower:
                return True
        
        return False
    
    def score_endpoint(self, url: str, context: str = '') -> float:
        """
        Score an endpoint based on various factors.
        
        Args:
            url: The endpoint URL
            context: Surrounding context text
            
        Returns:
            Confidence score between 0 and 1
        """
        is_api, base_confidence = self.is_likely_api_endpoint(url)
        
        if not is_api:
            return 0.0
        
        # Add bonus for documentation context
        if context and self.is_documentation_page(context, url):
            base_confidence += 0.2
        
        # Add bonus for versioning in URL
        if re.search(r'/v\d+/', url):
            base_confidence += 0.1
        
        return min(base_confidence, 1.0)
"""Pattern Recognition Service for detecting API endpoints and authentication patterns."""

import re
from typing import List, Dict, Tuple
from urllib.parse import urlparse


class PatternRecognitionService:
    """Service for identifying API endpoint patterns and authentication requirements."""
    
    # API endpoint URL patterns
    API_URL_PATTERNS = [
        r'/api/',
        r'/rest/',
        r'/v\d+/',
        r'/graphql',
        r'/api/v\d+/',
        r'/rest/v\d+/',
        r'\.json$',
        r'\.xml$',
        r'/endpoint',
        r'/service',
    ]
    
    # Authentication patterns
    AUTH_PATTERNS = {
        'api_key': [
            r'api[_-]?key',
            r'apikey',
            r'key=',
            r'x-api-key',
        ],
        'bearer': [
            r'bearer\s+',
            r'authorization:\s*bearer',
            r'token:\s*bearer',
        ],
        'basic': [
            r'basic\s+auth',
            r'authorization:\s*basic',
            r'username.*password',
        ],
        'oauth': [
            r'oauth',
            r'access[_-]?token',
            r'client[_-]?id',
            r'client[_-]?secret',
        ],
    }
    
    # Documentation indicators
    DOC_INDICATORS = [
        'swagger',
        'openapi',
        'api-docs',
        'documentation',
        'postman',
        'redoc',
        'apidoc',
    ]
    
    def is_likely_api_endpoint(self, url: str) -> Tuple[bool, float]:
        """
        Determine if a URL is likely an API endpoint.
        
        Args:
            url: URL to check
            
        Returns:
            Tuple of (is_api, confidence_score)
        """
        confidence = 0.0
        
        # Check URL patterns
        for pattern in self.API_URL_PATTERNS:
            if re.search(pattern, url, re.IGNORECASE):
                confidence += 0.3
        
        # Check for common API protocols
        if urlparse(url).scheme in ['http', 'https']:
            confidence += 0.1
        
        # Check for common API-related keywords in path
        api_keywords = ['api', 'rest', 'service', 'endpoint', 'graphql', 'data']
        path = urlparse(url).path.lower()
        for keyword in api_keywords:
            if keyword in path:
                confidence += 0.2
                break
        
        # Limit confidence to 1.0
        confidence = min(confidence, 1.0)
        
        is_api = confidence >= 0.3
        return is_api, confidence
    
    def extract_api_urls(self, text: str, base_url: str = '') -> List[Dict]:
        """
        Extract potential API URLs from text content.
        
        Args:
            text: Text content to search
            base_url: Base URL for resolving relative URLs
            
        Returns:
            List of dictionaries with url and confidence score
        """
        urls = []
        
        # Find all URLs in the text
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+|/[a-zA-Z0-9/_\-\.]*'
        matches = re.finditer(url_pattern, text, re.IGNORECASE)
        
        for match in matches:
            url = match.group()
            
            # Resolve relative URLs if base_url provided
            if url.startswith('/') and base_url:
                parsed_base = urlparse(base_url)
                url = f"{parsed_base.scheme}://{parsed_base.netloc}{url}"
            
            # Check if it's likely an API endpoint
            is_api, confidence = self.is_likely_api_endpoint(url)
            
            if is_api:
                urls.append({
                    'url': url,
                    'confidence': confidence,
                })
        
        # Remove duplicates and sort by confidence
        unique_urls = {item['url']: item for item in urls}
        sorted_urls = sorted(unique_urls.values(), key=lambda x: x['confidence'], reverse=True)
        
        return sorted_urls
    
    def detect_authentication_type(self, text: str) -> Dict[str, float]:
        """
        Detect authentication type from text content.
        
        Args:
            text: Text content to analyze
            
        Returns:
            Dictionary mapping auth types to confidence scores
        """
        auth_scores = {}
        
        text_lower = text.lower()
        
        for auth_type, patterns in self.AUTH_PATTERNS.items():
            score = 0.0
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    score += 0.3
            
            if score > 0:
                auth_scores[auth_type] = min(score, 1.0)
        
        return auth_scores
    
    def detect_http_methods(self, text: str, url: str) -> List[str]:
        """
        Detect HTTP methods associated with a URL.
        
        Args:
            text: Text content containing the URL
            url: The specific URL to check for
            
        Returns:
            List of detected HTTP methods
        """
        methods = []
        http_methods = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS']
        
        # Find context around the URL
        url_escaped = re.escape(url)
        context_pattern = rf'.{{0,100}}{url_escaped}.{{0,100}}'
        matches = re.finditer(context_pattern, text, re.IGNORECASE | re.DOTALL)
        
        for match in matches:
            context = match.group()
            for method in http_methods:
                if re.search(rf'\b{method}\b', context, re.IGNORECASE):
                    if method not in methods:
                        methods.append(method)
        
        # Default to GET if no method detected
        if not methods:
            methods = ['GET']
        
        return methods
    
    def is_documentation_page(self, text: str, url: str) -> bool:
        """
        Check if the page is likely API documentation.
        
        Args:
            text: Page content
            url: Page URL
            
        Returns:
            True if likely documentation page
        """
        text_lower = text.lower()
        url_lower = url.lower()
        
        # Check URL for documentation indicators
        for indicator in self.DOC_INDICATORS:
            if indicator in url_lower:
                return True
        
        # Check page content for documentation indicators
        doc_keywords = ['api documentation', 'api reference', 'endpoints', 'swagger', 'openapi']
        for keyword in doc_keywords:
            if keyword in text_lower:
                return True
        
        return False
    
    def score_endpoint(self, url: str, context: str = '') -> float:
        """
        Score an endpoint based on various factors.
        
        Args:
            url: The endpoint URL
            context: Surrounding context text
            
        Returns:
            Confidence score between 0 and 1
        """
        is_api, base_confidence = self.is_likely_api_endpoint(url)
        
        if not is_api:
            return 0.0
        
        # Add bonus for documentation context
        if context and self.is_documentation_page(context, url):
            base_confidence += 0.2
        
        # Add bonus for versioning in URL
        if re.search(r'/v\d+/', url):
            base_confidence += 0.1
        
        return min(base_confidence, 1.0)
