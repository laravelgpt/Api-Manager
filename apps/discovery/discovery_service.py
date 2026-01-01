"""Discovery Service to orchestrate endpoint discovery."""

import time
from typing import Dict, List
from urllib.parse import urlparse
from .models import DiscoveredEndpoint, EndpointDiscoveryLog
from .pattern_service import PatternRecognitionService
from .scraping_service import WebScrapingService


class DiscoveryService:
    """Service for orchestrating API endpoint discovery from websites."""
    
    def __init__(self):
        """Initialize the discovery service with required components."""
        self.pattern_service = PatternRecognitionService()
        self.scraping_service = WebScrapingService()
    
    def discover_endpoints(
        self, 
        target_url: str, 
        discovery_depth: int = 1,
        include_external: bool = False,
        authentication_hints: List[str] = None
    ) -> Dict:
        """
        Discover API endpoints from a target website.
        
        Args:
            target_url: URL of website to scan
            discovery_depth: How deep to follow links (default: 1)
            include_external: Whether to follow external links
            authentication_hints: List of authentication patterns to prioritize
            
        Returns:
            Dictionary with discovery results
        """
        start_time = time.time()
        
        # Create discovery log entry
        discovery_log = EndpointDiscoveryLog.objects.create(
            target_url=target_url,
            discovery_method='comprehensive_scan',
            status=EndpointDiscoveryLog.STATUS_IN_PROGRESS,
            metadata={
                'discovery_depth': discovery_depth,
                'include_external': include_external,
                'authentication_hints': authentication_hints or [],
            }
        )
        
        discovered_endpoints = []
        
        try:
            # Scan the main page
            page_data = self.scraping_service.scan_page(target_url)
            
            if not page_data:
                discovery_log.status = EndpointDiscoveryLog.STATUS_FAILED
                discovery_log.error_message = "Failed to fetch target URL"
                discovery_log.execution_time = time.time() - start_time
                discovery_log.save()
                return self._format_discovery_result(discovery_log, [])
            
            # Extract endpoints from page content
            endpoints = self._extract_endpoints_from_page(page_data, target_url)
            discovered_endpoints.extend(endpoints)
            
            # Process JavaScript files if any
            for script in page_data.get('scripts', []):
                if script['type'] == 'external' and script['url']:
                    script_content = self.scraping_service.fetch_script_content(script['url'])
                    if script_content:
                        script_endpoints = self._extract_endpoints_from_text(
                            script_content, 
                            target_url
                        )
                        discovered_endpoints.extend(script_endpoints)
                elif script['type'] == 'inline' and script['content']:
                    script_endpoints = self._extract_endpoints_from_text(
                        script['content'], 
                        target_url
                    )
                    discovered_endpoints.extend(script_endpoints)
            
            # Follow links if discovery_depth > 0
            if discovery_depth > 0:
                links_to_follow = self._filter_links_to_follow(
                    page_data.get('links', []),
                    target_url,
                    include_external
                )
                
                # Limit number of links to follow to prevent excessive requests
                for link in links_to_follow[:10]:  # Max 10 additional pages
                    sub_page_data = self.scraping_service.scan_page(link)
                    if sub_page_data:
                        sub_endpoints = self._extract_endpoints_from_page(sub_page_data, link)
                        discovered_endpoints.extend(sub_endpoints)
            
            # Remove duplicates and save to database
            unique_endpoints = self._deduplicate_endpoints(discovered_endpoints)
            saved_endpoints = self._save_discovered_endpoints(unique_endpoints, target_url)
            
            # Update discovery log
            discovery_log.status = EndpointDiscoveryLog.STATUS_SUCCESS
            discovery_log.endpoints_found = len(saved_endpoints)
            discovery_log.execution_time = time.time() - start_time
            discovery_log.save()
            
            return self._format_discovery_result(discovery_log, saved_endpoints)
            
        except Exception as e:
            discovery_log.status = EndpointDiscoveryLog.STATUS_FAILED
            discovery_log.error_message = str(e)
            discovery_log.execution_time = time.time() - start_time
            discovery_log.save()
            
            return self._format_discovery_result(discovery_log, [])
    
    def _extract_endpoints_from_page(self, page_data: Dict, source_url: str) -> List[Dict]:
        """Extract API endpoints from page data."""
        endpoints = []
        
        # Extract from page content
        content = page_data.get('content', '')
        content_endpoints = self._extract_endpoints_from_text(content, source_url)
        endpoints.extend(content_endpoints)
        
        # Extract from API references (code blocks)
        for reference in page_data.get('api_references', []):
            ref_endpoints = self._extract_endpoints_from_text(reference, source_url)
            endpoints.extend(ref_endpoints)
        
        return endpoints
    
    def _extract_endpoints_from_text(self, text: str, source_url: str) -> List[Dict]:
        """Extract API endpoints from text content."""
        endpoints = []
        
        # Use pattern service to find API URLs
        api_urls = self.pattern_service.extract_api_urls(text, source_url)
        
        for api_url_data in api_urls:
            url = api_url_data['url']
            confidence = api_url_data['confidence']
            
            # Detect authentication type
            auth_scores = self.pattern_service.detect_authentication_type(text)
            auth_type = max(auth_scores.items(), key=lambda x: x[1])[0] if auth_scores else 'unknown'
            
            # Detect HTTP methods
            methods = self.pattern_service.detect_http_methods(text, url)
            
            endpoints.append({
                'endpoint_url': url,
                'source_url': source_url,
                'http_methods': methods,
                'authentication_type': auth_type,
                'authentication_required': bool(auth_scores),
                'confidence': confidence,
                'discovery_method': 'pattern_recognition',
            })
        
        return endpoints
    
    def _filter_links_to_follow(
        self, 
        links: List[str], 
        base_url: str, 
        include_external: bool
    ) -> List[str]:
        """Filter links based on discovery criteria."""
        base_domain = urlparse(base_url).netloc
        filtered_links = []
        
        for link in links:
            link_domain = urlparse(link).netloc
            
            # Skip if external and not including external links
            if not include_external and link_domain != base_domain:
                continue
            
            # Prioritize documentation-related links
            if self.pattern_service.is_documentation_page('', link):
                filtered_links.insert(0, link)  # Add to front
            else:
                filtered_links.append(link)
        
        return filtered_links
    
    def _deduplicate_endpoints(self, endpoints: List[Dict]) -> List[Dict]:
        """Remove duplicate endpoints based on URL."""
        seen_urls = set()
        unique_endpoints = []
        
        for endpoint in endpoints:
            url = endpoint['endpoint_url']
            if url not in seen_urls:
                seen_urls.add(url)
                unique_endpoints.append(endpoint)
        
        return unique_endpoints
    
    def _save_discovered_endpoints(
        self, 
        endpoints: List[Dict], 
        source_url: str
    ) -> List[DiscoveredEndpoint]:
        """Save discovered endpoints to database."""
        saved_endpoints = []
        
        for endpoint_data in endpoints:
            # Check if endpoint already exists
            existing = DiscoveredEndpoint.objects.filter(
                endpoint_url=endpoint_data['endpoint_url'],
                source_url=source_url
            ).first()
            
            if existing:
                # Update existing endpoint
                existing.http_methods = endpoint_data.get('http_methods', [])
                existing.discovery_method = endpoint_data.get('discovery_method', '')
                existing.authentication_type = endpoint_data.get('authentication_type', 'unknown')
                existing.authentication_required = endpoint_data.get('authentication_required', False)
                existing.save()
                saved_endpoints.append(existing)
            else:
                # Create new endpoint
                new_endpoint = DiscoveredEndpoint.objects.create(
                    source_url=source_url,
                    endpoint_url=endpoint_data['endpoint_url'],
                    http_methods=endpoint_data.get('http_methods', []),
                    discovery_method=endpoint_data.get('discovery_method', ''),
                    authentication_required=endpoint_data.get('authentication_required', False),
                    authentication_type=endpoint_data.get('authentication_type', 'unknown'),
                    validation_status=DiscoveredEndpoint.STATUS_NOT_TESTED,
                )
                saved_endpoints.append(new_endpoint)
        
        return saved_endpoints
    
    def _format_discovery_result(
        self, 
        discovery_log: EndpointDiscoveryLog, 
        endpoints: List[DiscoveredEndpoint]
    ) -> Dict:
        """Format discovery results for API response."""
        return {
            'discovery_log_id': discovery_log.id,
            'target_url': discovery_log.target_url,
            'status': discovery_log.status,
            'endpoints_found': discovery_log.endpoints_found,
            'execution_time': discovery_log.execution_time,
            'error_message': discovery_log.error_message,
            'discovered_endpoints': [
                {
                    'id': ep.id,
                    'endpoint_url': ep.endpoint_url,
                    'http_methods': ep.http_methods,
                    'authentication_type': ep.authentication_type,
                    'authentication_required': ep.authentication_required,
                    'validation_status': ep.validation_status,
                    'discovered_at': ep.discovered_at.isoformat(),
                }
                for ep in endpoints
            ]
        }
"""Discovery Service to orchestrate endpoint discovery."""

import time
from typing import Dict, List
from urllib.parse import urlparse
from .models import DiscoveredEndpoint, EndpointDiscoveryLog
from .pattern_service import PatternRecognitionService
from .scraping_service import WebScrapingService


class DiscoveryService:
    """Service for orchestrating API endpoint discovery from websites."""
    
    def __init__(self):
        """Initialize the discovery service with required components."""
        self.pattern_service = PatternRecognitionService()
        self.scraping_service = WebScrapingService()
    
    def discover_endpoints(
        self, 
        target_url: str, 
        discovery_depth: int = 1,
        include_external: bool = False,
        authentication_hints: List[str] = None
    ) -> Dict:
        """
        Discover API endpoints from a target website.
        
        Args:
            target_url: URL of website to scan
            discovery_depth: How deep to follow links (default: 1)
            include_external: Whether to follow external links
            authentication_hints: List of authentication patterns to prioritize
            
        Returns:
            Dictionary with discovery results
        """
        start_time = time.time()
        
        # Create discovery log entry
        discovery_log = EndpointDiscoveryLog.objects.create(
            target_url=target_url,
            discovery_method='comprehensive_scan',
            status=EndpointDiscoveryLog.STATUS_IN_PROGRESS,
            metadata={
                'discovery_depth': discovery_depth,
                'include_external': include_external,
                'authentication_hints': authentication_hints or [],
            }
        )
        
        discovered_endpoints = []
        
        try:
            # Scan the main page
            page_data = self.scraping_service.scan_page(target_url)
            
            if not page_data:
                discovery_log.status = EndpointDiscoveryLog.STATUS_FAILED
                discovery_log.error_message = "Failed to fetch target URL"
                discovery_log.execution_time = time.time() - start_time
                discovery_log.save()
                return self._format_discovery_result(discovery_log, [])
            
            # Extract endpoints from page content
            endpoints = self._extract_endpoints_from_page(page_data, target_url)
            discovered_endpoints.extend(endpoints)
            
            # Process JavaScript files if any
            for script in page_data.get('scripts', []):
                if script['type'] == 'external' and script['url']:
                    script_content = self.scraping_service.fetch_script_content(script['url'])
                    if script_content:
                        script_endpoints = self._extract_endpoints_from_text(
                            script_content, 
                            target_url
                        )
                        discovered_endpoints.extend(script_endpoints)
                elif script['type'] == 'inline' and script['content']:
                    script_endpoints = self._extract_endpoints_from_text(
                        script['content'], 
                        target_url
                    )
                    discovered_endpoints.extend(script_endpoints)
            
            # Follow links if discovery_depth > 0
            if discovery_depth > 0:
                links_to_follow = self._filter_links_to_follow(
                    page_data.get('links', []),
                    target_url,
                    include_external
                )
                
                # Limit number of links to follow to prevent excessive requests
                for link in links_to_follow[:10]:  # Max 10 additional pages
                    sub_page_data = self.scraping_service.scan_page(link)
                    if sub_page_data:
                        sub_endpoints = self._extract_endpoints_from_page(sub_page_data, link)
                        discovered_endpoints.extend(sub_endpoints)
            
            # Remove duplicates and save to database
            unique_endpoints = self._deduplicate_endpoints(discovered_endpoints)
            saved_endpoints = self._save_discovered_endpoints(unique_endpoints, target_url)
            
            # Update discovery log
            discovery_log.status = EndpointDiscoveryLog.STATUS_SUCCESS
            discovery_log.endpoints_found = len(saved_endpoints)
            discovery_log.execution_time = time.time() - start_time
            discovery_log.save()
            
            return self._format_discovery_result(discovery_log, saved_endpoints)
            
        except Exception as e:
            discovery_log.status = EndpointDiscoveryLog.STATUS_FAILED
            discovery_log.error_message = str(e)
            discovery_log.execution_time = time.time() - start_time
            discovery_log.save()
            
            return self._format_discovery_result(discovery_log, [])
    
    def _extract_endpoints_from_page(self, page_data: Dict, source_url: str) -> List[Dict]:
        """Extract API endpoints from page data."""
        endpoints = []
        
        # Extract from page content
        content = page_data.get('content', '')
        content_endpoints = self._extract_endpoints_from_text(content, source_url)
        endpoints.extend(content_endpoints)
        
        # Extract from API references (code blocks)
        for reference in page_data.get('api_references', []):
            ref_endpoints = self._extract_endpoints_from_text(reference, source_url)
            endpoints.extend(ref_endpoints)
        
        return endpoints
    
    def _extract_endpoints_from_text(self, text: str, source_url: str) -> List[Dict]:
        """Extract API endpoints from text content."""
        endpoints = []
        
        # Use pattern service to find API URLs
        api_urls = self.pattern_service.extract_api_urls(text, source_url)
        
        for api_url_data in api_urls:
            url = api_url_data['url']
            confidence = api_url_data['confidence']
            
            # Detect authentication type
            auth_scores = self.pattern_service.detect_authentication_type(text)
            auth_type = max(auth_scores.items(), key=lambda x: x[1])[0] if auth_scores else 'unknown'
            
            # Detect HTTP methods
            methods = self.pattern_service.detect_http_methods(text, url)
            
            endpoints.append({
                'endpoint_url': url,
                'source_url': source_url,
                'http_methods': methods,
                'authentication_type': auth_type,
                'authentication_required': bool(auth_scores),
                'confidence': confidence,
                'discovery_method': 'pattern_recognition',
            })
        
        return endpoints
    
    def _filter_links_to_follow(
        self, 
        links: List[str], 
        base_url: str, 
        include_external: bool
    ) -> List[str]:
        """Filter links based on discovery criteria."""
        base_domain = urlparse(base_url).netloc
        filtered_links = []
        
        for link in links:
            link_domain = urlparse(link).netloc
            
            # Skip if external and not including external links
            if not include_external and link_domain != base_domain:
                continue
            
            # Prioritize documentation-related links
            if self.pattern_service.is_documentation_page('', link):
                filtered_links.insert(0, link)  # Add to front
            else:
                filtered_links.append(link)
        
        return filtered_links
    
    def _deduplicate_endpoints(self, endpoints: List[Dict]) -> List[Dict]:
        """Remove duplicate endpoints based on URL."""
        seen_urls = set()
        unique_endpoints = []
        
        for endpoint in endpoints:
            url = endpoint['endpoint_url']
            if url not in seen_urls:
                seen_urls.add(url)
                unique_endpoints.append(endpoint)
        
        return unique_endpoints
    
    def _save_discovered_endpoints(
        self, 
        endpoints: List[Dict], 
        source_url: str
    ) -> List[DiscoveredEndpoint]:
        """Save discovered endpoints to database."""
        saved_endpoints = []
        
        for endpoint_data in endpoints:
            # Check if endpoint already exists
            existing = DiscoveredEndpoint.objects.filter(
                endpoint_url=endpoint_data['endpoint_url'],
                source_url=source_url
            ).first()
            
            if existing:
                # Update existing endpoint
                existing.http_methods = endpoint_data.get('http_methods', [])
                existing.discovery_method = endpoint_data.get('discovery_method', '')
                existing.authentication_type = endpoint_data.get('authentication_type', 'unknown')
                existing.authentication_required = endpoint_data.get('authentication_required', False)
                existing.save()
                saved_endpoints.append(existing)
            else:
                # Create new endpoint
                new_endpoint = DiscoveredEndpoint.objects.create(
                    source_url=source_url,
                    endpoint_url=endpoint_data['endpoint_url'],
                    http_methods=endpoint_data.get('http_methods', []),
                    discovery_method=endpoint_data.get('discovery_method', ''),
                    authentication_required=endpoint_data.get('authentication_required', False),
                    authentication_type=endpoint_data.get('authentication_type', 'unknown'),
                    validation_status=DiscoveredEndpoint.STATUS_NOT_TESTED,
                )
                saved_endpoints.append(new_endpoint)
        
        return saved_endpoints
    
    def _format_discovery_result(
        self, 
        discovery_log: EndpointDiscoveryLog, 
        endpoints: List[DiscoveredEndpoint]
    ) -> Dict:
        """Format discovery results for API response."""
        return {
            'discovery_log_id': discovery_log.id,
            'target_url': discovery_log.target_url,
            'status': discovery_log.status,
            'endpoints_found': discovery_log.endpoints_found,
            'execution_time': discovery_log.execution_time,
            'error_message': discovery_log.error_message,
            'discovered_endpoints': [
                {
                    'id': ep.id,
                    'endpoint_url': ep.endpoint_url,
                    'http_methods': ep.http_methods,
                    'authentication_type': ep.authentication_type,
                    'authentication_required': ep.authentication_required,
                    'validation_status': ep.validation_status,
                    'discovered_at': ep.discovered_at.isoformat(),
                }
                for ep in endpoints
            ]
        }
