"""API Key Validation Service for testing credentials."""

import requests
import time
import base64
import hashlib
from typing import Dict, Optional
from .models import APIKeyValidationLog, DiscoveredEndpoint


class APIKeyValidationService:
    """Service for validating API credentials against endpoints."""
    
    def __init__(self, timeout: int = 10):
        """
        Initialize the validation service.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
    
    def validate_credentials(
        self,
        endpoint_url: str,
        authentication_type: str,
        credentials: Dict,
        discovered_endpoint_id: Optional[int] = None
    ) -> Dict:
        """
        Validate API credentials against an endpoint.
        
        Args:
            endpoint_url: URL to validate against
            authentication_type: Type of authentication
            credentials: Dictionary with credential data
            discovered_endpoint_id: Optional link to DiscoveredEndpoint
            
        Returns:
            Dictionary with validation results
        """
        start_time = time.time()
        
        # Get discovered endpoint if ID provided
        discovered_endpoint = None
        if discovered_endpoint_id:
            try:
                discovered_endpoint = DiscoveredEndpoint.objects.get(id=discovered_endpoint_id)
            except DiscoveredEndpoint.DoesNotExist:
                pass
        
        # Construct the request based on authentication type
        try:
            request_config = self._build_request_config(authentication_type, credentials)
            
            # Make the validation request
            response = requests.get(
                endpoint_url,
                headers=request_config.get('headers', {}),
                params=request_config.get('params', {}),
                timeout=self.timeout
            )
            
            execution_time = time.time() - start_time
            
            # Determine validation result based on status code
            validation_result = self._interpret_response(response.status_code)
            
            # Create masked credential identifier
            credential_identifier = self._mask_credentials(authentication_type, credentials)
            
            # Create validation log
            validation_log = APIKeyValidationLog.objects.create(
                discovered_endpoint=discovered_endpoint,
                endpoint_url=endpoint_url,
                authentication_type=authentication_type,
                credential_identifier=credential_identifier,
                validation_result=validation_result,
                status_code=response.status_code,
                response_message=response.text[:500] if response.text else '',  # Limit size
                execution_time=execution_time,
            )
            
            # Update discovered endpoint if linked
            if discovered_endpoint:
                discovered_endpoint.validation_status = self._map_result_to_status(validation_result)
                discovered_endpoint.last_validated_at = validation_log.created_at
                discovered_endpoint.save()
            
            return {
                'validation_log_id': validation_log.id,
                'validation_result': validation_result,
                'status_code': response.status_code,
                'execution_time': execution_time,
                'message': self._get_result_message(validation_result, response.status_code),
            }
            
        except requests.exceptions.Timeout:
            execution_time = time.time() - start_time
            return self._handle_validation_error(
                endpoint_url,
                authentication_type,
                credentials,
                discovered_endpoint,
                APIKeyValidationLog.RESULT_TIMEOUT,
                'Request timed out',
                execution_time
            )
        
        except requests.exceptions.RequestException as e:
            execution_time = time.time() - start_time
            return self._handle_validation_error(
                endpoint_url,
                authentication_type,
                credentials,
                discovered_endpoint,
                APIKeyValidationLog.RESULT_ERROR,
                str(e),
                execution_time
            )
    
    def _build_request_config(self, authentication_type: str, credentials: Dict) -> Dict:
        """Build request configuration based on authentication type."""
        config = {
            'headers': {},
            'params': {},
        }
        
        if authentication_type == 'api_key':
            # API key can be in header, query param, or cookie
            location = credentials.get('location', 'header')
            key_name = credentials.get('key_name', 'api_key')
            key_value = credentials.get('key_value', '')
            
            if location == 'header':
                config['headers'][key_name] = key_value
            elif location == 'query':
                config['params'][key_name] = key_value
        
        elif authentication_type == 'bearer':
            # Bearer token in Authorization header
            token = credentials.get('token', '')
            config['headers']['Authorization'] = f'Bearer {token}'
        
        elif authentication_type == 'basic':
            # Basic authentication
            username = credentials.get('username', '')
            password = credentials.get('password', '')
            
            # Encode credentials
            credentials_str = f"{username}:{password}"
            encoded = base64.b64encode(credentials_str.encode()).decode()
            config['headers']['Authorization'] = f'Basic {encoded}'
        
        elif authentication_type == 'oauth':
            # OAuth token
            token = credentials.get('access_token', '')
            config['headers']['Authorization'] = f'Bearer {token}'
        
        elif authentication_type == 'custom':
            # Custom headers
            custom_headers = credentials.get('headers', {})
            config['headers'].update(custom_headers)
        
        return config
    
    def _interpret_response(self, status_code: int) -> str:
        """Interpret response status code to determine validation result."""
        if 200 <= status_code < 300:
            return APIKeyValidationLog.RESULT_VALID
        elif status_code == 401:
            return APIKeyValidationLog.RESULT_UNAUTHORIZED
        elif status_code == 403:
            return APIKeyValidationLog.RESULT_FORBIDDEN
        elif 400 <= status_code < 500:
            return APIKeyValidationLog.RESULT_INVALID
        else:
            return APIKeyValidationLog.RESULT_ERROR
    
    def _mask_credentials(self, authentication_type: str, credentials: Dict) -> str:
        """Create masked version of credentials for logging."""
        if authentication_type == 'api_key':
            key_value = credentials.get('key_value', '')
            if len(key_value) > 8:
                return f"{key_value[:4]}...{key_value[-4:]}"
            else:
                return '****'
        
        elif authentication_type == 'bearer':
            token = credentials.get('token', '')
            if len(token) > 8:
                return f"{token[:4]}...{token[-4:]}"
            else:
                return '****'
        
        elif authentication_type == 'basic':
            username = credentials.get('username', '')
            return f"{username}:****"
        
        elif authentication_type == 'oauth':
            token = credentials.get('access_token', '')
            if len(token) > 8:
                return f"{token[:4]}...{token[-4:]}"
            else:
                return '****'
        
        return 'credentials_provided'
    
    def _map_result_to_status(self, validation_result: str) -> str:
        """Map validation result to endpoint validation status."""
        mapping = {
            APIKeyValidationLog.RESULT_VALID: DiscoveredEndpoint.STATUS_VALID,
            APIKeyValidationLog.RESULT_INVALID: DiscoveredEndpoint.STATUS_INVALID,
            APIKeyValidationLog.RESULT_UNAUTHORIZED: DiscoveredEndpoint.STATUS_INVALID,
            APIKeyValidationLog.RESULT_FORBIDDEN: DiscoveredEndpoint.STATUS_INVALID,
            APIKeyValidationLog.RESULT_ERROR: DiscoveredEndpoint.STATUS_ERROR,
            APIKeyValidationLog.RESULT_TIMEOUT: DiscoveredEndpoint.STATUS_ERROR,
        }
        return mapping.get(validation_result, DiscoveredEndpoint.STATUS_ERROR)
    
    def _get_result_message(self, validation_result: str, status_code: int) -> str:
        """Get human-readable message for validation result."""
        messages = {
            APIKeyValidationLog.RESULT_VALID: f'Credentials are valid (HTTP {status_code})',
            APIKeyValidationLog.RESULT_INVALID: f'Credentials are invalid (HTTP {status_code})',
            APIKeyValidationLog.RESULT_UNAUTHORIZED: 'Unauthorized - credentials may be missing or invalid',
            APIKeyValidationLog.RESULT_FORBIDDEN: 'Forbidden - credentials lack required permissions',
            APIKeyValidationLog.RESULT_ERROR: 'Error occurred during validation',
            APIKeyValidationLog.RESULT_TIMEOUT: 'Request timed out',
        }
        return messages.get(validation_result, 'Unknown result')
    
    def _handle_validation_error(
        self,
        endpoint_url: str,
        authentication_type: str,
        credentials: Dict,
        discovered_endpoint: Optional[DiscoveredEndpoint],
        result_type: str,
        error_message: str,
        execution_time: float
    ) -> Dict:
        """Handle validation errors and create log entry."""
        credential_identifier = self._mask_credentials(authentication_type, credentials)
        
        validation_log = APIKeyValidationLog.objects.create(
            discovered_endpoint=discovered_endpoint,
            endpoint_url=endpoint_url,
            authentication_type=authentication_type,
            credential_identifier=credential_identifier,
            validation_result=result_type,
            status_code=0,
            response_message=error_message[:500],
            execution_time=execution_time,
        )
        
        # Update discovered endpoint if linked
        if discovered_endpoint:
            discovered_endpoint.validation_status = DiscoveredEndpoint.STATUS_ERROR
            discovered_endpoint.last_validated_at = validation_log.created_at
            discovered_endpoint.save()
        
        return {
            'validation_log_id': validation_log.id,
            'validation_result': result_type,
            'status_code': 0,
            'execution_time': execution_time,
            'message': error_message,
        }
"""API Key Validation Service for testing credentials."""

import requests
import time
import base64
import hashlib
from typing import Dict, Optional
from .models import APIKeyValidationLog, DiscoveredEndpoint


class APIKeyValidationService:
    """Service for validating API credentials against endpoints."""
    
    def __init__(self, timeout: int = 10):
        """
        Initialize the validation service.
        
        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
    
    def validate_credentials(
        self,
        endpoint_url: str,
        authentication_type: str,
        credentials: Dict,
        discovered_endpoint_id: Optional[int] = None
    ) -> Dict:
        """
        Validate API credentials against an endpoint.
        
        Args:
            endpoint_url: URL to validate against
            authentication_type: Type of authentication
            credentials: Dictionary with credential data
            discovered_endpoint_id: Optional link to DiscoveredEndpoint
            
        Returns:
            Dictionary with validation results
        """
        start_time = time.time()
        
        # Get discovered endpoint if ID provided
        discovered_endpoint = None
        if discovered_endpoint_id:
            try:
                discovered_endpoint = DiscoveredEndpoint.objects.get(id=discovered_endpoint_id)
            except DiscoveredEndpoint.DoesNotExist:
                pass
        
        # Construct the request based on authentication type
        try:
            request_config = self._build_request_config(authentication_type, credentials)
            
            # Make the validation request
            response = requests.get(
                endpoint_url,
                headers=request_config.get('headers', {}),
                params=request_config.get('params', {}),
                timeout=self.timeout
            )
            
            execution_time = time.time() - start_time
            
            # Determine validation result based on status code
            validation_result = self._interpret_response(response.status_code)
            
            # Create masked credential identifier
            credential_identifier = self._mask_credentials(authentication_type, credentials)
            
            # Create validation log
            validation_log = APIKeyValidationLog.objects.create(
                discovered_endpoint=discovered_endpoint,
                endpoint_url=endpoint_url,
                authentication_type=authentication_type,
                credential_identifier=credential_identifier,
                validation_result=validation_result,
                status_code=response.status_code,
                response_message=response.text[:500] if response.text else '',  # Limit size
                execution_time=execution_time,
            )
            
            # Update discovered endpoint if linked
            if discovered_endpoint:
                discovered_endpoint.validation_status = self._map_result_to_status(validation_result)
                discovered_endpoint.last_validated_at = validation_log.created_at
                discovered_endpoint.save()
            
            return {
                'validation_log_id': validation_log.id,
                'validation_result': validation_result,
                'status_code': response.status_code,
                'execution_time': execution_time,
                'message': self._get_result_message(validation_result, response.status_code),
            }
            
        except requests.exceptions.Timeout:
            execution_time = time.time() - start_time
            return self._handle_validation_error(
                endpoint_url,
                authentication_type,
                credentials,
                discovered_endpoint,
                APIKeyValidationLog.RESULT_TIMEOUT,
                'Request timed out',
                execution_time
            )
        
        except requests.exceptions.RequestException as e:
            execution_time = time.time() - start_time
            return self._handle_validation_error(
                endpoint_url,
                authentication_type,
                credentials,
                discovered_endpoint,
                APIKeyValidationLog.RESULT_ERROR,
                str(e),
                execution_time
            )
    
    def _build_request_config(self, authentication_type: str, credentials: Dict) -> Dict:
        """Build request configuration based on authentication type."""
        config = {
            'headers': {},
            'params': {},
        }
        
        if authentication_type == 'api_key':
            # API key can be in header, query param, or cookie
            location = credentials.get('location', 'header')
            key_name = credentials.get('key_name', 'api_key')
            key_value = credentials.get('key_value', '')
            
            if location == 'header':
                config['headers'][key_name] = key_value
            elif location == 'query':
                config['params'][key_name] = key_value
        
        elif authentication_type == 'bearer':
            # Bearer token in Authorization header
            token = credentials.get('token', '')
            config['headers']['Authorization'] = f'Bearer {token}'
        
        elif authentication_type == 'basic':
            # Basic authentication
            username = credentials.get('username', '')
            password = credentials.get('password', '')
            
            # Encode credentials
            credentials_str = f"{username}:{password}"
            encoded = base64.b64encode(credentials_str.encode()).decode()
            config['headers']['Authorization'] = f'Basic {encoded}'
        
        elif authentication_type == 'oauth':
            # OAuth token
            token = credentials.get('access_token', '')
            config['headers']['Authorization'] = f'Bearer {token}'
        
        elif authentication_type == 'custom':
            # Custom headers
            custom_headers = credentials.get('headers', {})
            config['headers'].update(custom_headers)
        
        return config
    
    def _interpret_response(self, status_code: int) -> str:
        """Interpret response status code to determine validation result."""
        if 200 <= status_code < 300:
            return APIKeyValidationLog.RESULT_VALID
        elif status_code == 401:
            return APIKeyValidationLog.RESULT_UNAUTHORIZED
        elif status_code == 403:
            return APIKeyValidationLog.RESULT_FORBIDDEN
        elif 400 <= status_code < 500:
            return APIKeyValidationLog.RESULT_INVALID
        else:
            return APIKeyValidationLog.RESULT_ERROR
    
    def _mask_credentials(self, authentication_type: str, credentials: Dict) -> str:
        """Create masked version of credentials for logging."""
        if authentication_type == 'api_key':
            key_value = credentials.get('key_value', '')
            if len(key_value) > 8:
                return f"{key_value[:4]}...{key_value[-4:]}"
            else:
                return '****'
        
        elif authentication_type == 'bearer':
            token = credentials.get('token', '')
            if len(token) > 8:
                return f"{token[:4]}...{token[-4:]}"
            else:
                return '****'
        
        elif authentication_type == 'basic':
            username = credentials.get('username', '')
            return f"{username}:****"
        
        elif authentication_type == 'oauth':
            token = credentials.get('access_token', '')
            if len(token) > 8:
                return f"{token[:4]}...{token[-4:]}"
            else:
                return '****'
        
        return 'credentials_provided'
    
    def _map_result_to_status(self, validation_result: str) -> str:
        """Map validation result to endpoint validation status."""
        mapping = {
            APIKeyValidationLog.RESULT_VALID: DiscoveredEndpoint.STATUS_VALID,
            APIKeyValidationLog.RESULT_INVALID: DiscoveredEndpoint.STATUS_INVALID,
            APIKeyValidationLog.RESULT_UNAUTHORIZED: DiscoveredEndpoint.STATUS_INVALID,
            APIKeyValidationLog.RESULT_FORBIDDEN: DiscoveredEndpoint.STATUS_INVALID,
            APIKeyValidationLog.RESULT_ERROR: DiscoveredEndpoint.STATUS_ERROR,
            APIKeyValidationLog.RESULT_TIMEOUT: DiscoveredEndpoint.STATUS_ERROR,
        }
        return mapping.get(validation_result, DiscoveredEndpoint.STATUS_ERROR)
    
    def _get_result_message(self, validation_result: str, status_code: int) -> str:
        """Get human-readable message for validation result."""
        messages = {
            APIKeyValidationLog.RESULT_VALID: f'Credentials are valid (HTTP {status_code})',
            APIKeyValidationLog.RESULT_INVALID: f'Credentials are invalid (HTTP {status_code})',
            APIKeyValidationLog.RESULT_UNAUTHORIZED: 'Unauthorized - credentials may be missing or invalid',
            APIKeyValidationLog.RESULT_FORBIDDEN: 'Forbidden - credentials lack required permissions',
            APIKeyValidationLog.RESULT_ERROR: 'Error occurred during validation',
            APIKeyValidationLog.RESULT_TIMEOUT: 'Request timed out',
        }
        return messages.get(validation_result, 'Unknown result')
    
    def _handle_validation_error(
        self,
        endpoint_url: str,
        authentication_type: str,
        credentials: Dict,
        discovered_endpoint: Optional[DiscoveredEndpoint],
        result_type: str,
        error_message: str,
        execution_time: float
    ) -> Dict:
        """Handle validation errors and create log entry."""
        credential_identifier = self._mask_credentials(authentication_type, credentials)
        
        validation_log = APIKeyValidationLog.objects.create(
            discovered_endpoint=discovered_endpoint,
            endpoint_url=endpoint_url,
            authentication_type=authentication_type,
            credential_identifier=credential_identifier,
            validation_result=result_type,
            status_code=0,
            response_message=error_message[:500],
            execution_time=execution_time,
        )
        
        # Update discovered endpoint if linked
        if discovered_endpoint:
            discovered_endpoint.validation_status = DiscoveredEndpoint.STATUS_ERROR
            discovered_endpoint.last_validated_at = validation_log.created_at
            discovered_endpoint.save()
        
        return {
            'validation_log_id': validation_log.id,
            'validation_result': result_type,
            'status_code': 0,
            'execution_time': execution_time,
            'message': error_message,
        }
