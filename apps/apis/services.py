import requests
import time
import json
from apps.logs.models import ApiLog
from .models import RequestHistory
from django.contrib.auth.models import User


def test_api(api, custom_headers=None, custom_body=None, custom_params=None, user=None, environment=None):
    start_time = time.time()
    
    # Determine if we're dealing with a legacy Api object or new Request object
    if hasattr(api, 'endpoint'):  # Legacy Api object
        method = api.method
        endpoint = api.endpoint
        headers = custom_headers if custom_headers is not None else (api.headers or {})
        body = custom_body if custom_body is not None else api.body
        params = custom_params if custom_params is not None else None
        request_name = api.name
    elif hasattr(api, 'url'):  # New Request object
        # Get configuration
        try:
            config = api.configuration
        except:
            from .models import RequestConfiguration
            config = RequestConfiguration.objects.create(request=api)
        
        method = api.method
        endpoint = api.url
        request_name = api.name
        
        # Use configuration values
        headers = config.headers or {}
        if custom_headers:
            headers.update(custom_headers)
        
        # Apply authentication if configured
        if config.auth_type and config.auth_config:
            headers = apply_authentication(headers, config.auth_type, config.auth_config)
        
        params = config.query_params or {}
        if custom_params:
            params.update(custom_params)
        
        # Handle different body types
        if config.body_type == 'raw':
            body = config.body_content
            if body:
                try:
                    body = json.loads(body)
                except json.JSONDecodeError:
                    pass  # Keep as string if not valid JSON
        elif config.body_type == 'form-data':
            # For form-data, we'll send as is for now
            body = config.form_data
        elif config.body_type == 'urlencoded':
            body = config.url_encoded_data
        else:
            body = config.body_content
        
        # Apply custom body if provided
        if custom_body is not None:
            body = custom_body
    else:
        raise ValueError("Invalid API object provided")
    
    try:
        response = requests.request(
            method,
            endpoint,
            headers=headers,
            json=body if body and isinstance(body, dict) else None,
            data=body if body and not isinstance(body, dict) else None,
            params=params,
            timeout=30  # Increased timeout
        )
        
        execution_time = time.time() - start_time
        
        # Determine if request was successful
        is_success = 200 <= response.status_code < 300
        
        # Create log entry
        log_entry = ApiLog.objects.create(
            api=api if hasattr(api, 'endpoint') else None,  # Legacy log
            request_method=method,
            request_url=endpoint,
            request_headers=headers,
            request_body=str(body) if body else None,
            request_params=params,
            status=response.status_code,
            response_headers=dict(response.headers),
            response_body=response.text,
            execution_time=execution_time,
            is_success=is_success
        )
        
        # Create RequestHistory entry for new model
        if hasattr(api, 'url') and user:
            from .models import RequestHistory
            history_entry = RequestHistory.objects.create(
                request=api,
                user=user,
                http_method=method,
                full_url=endpoint,
                request_headers=headers,
                request_body=str(body) if body else None,
                query_params=params,
                status_code=response.status_code,
                response_headers=dict(response.headers),
                response_body=response.text,
                response_size=len(response.text.encode('utf-8')),
                execution_time=execution_time,
                is_success=is_success,
                environment=environment,
                variable_snapshot=None  # To be implemented with variable system
            )
        
        return {
            'status': response.status_code,
            'body': response.text,
            'execution_time': execution_time,
            'headers': dict(response.headers),
            'is_success': is_success,
            'log_id': log_entry.id,
            'history_id': history_entry.id if hasattr(api, 'url') and user else None
        }
    except requests.exceptions.RequestException as e:
        execution_time = time.time() - start_time
        
        # Create log entry for failed request
        log_entry = ApiLog.objects.create(
            api=api if hasattr(api, 'endpoint') else None,
            request_method=method,
            request_url=endpoint,
            request_headers=headers,
            request_body=str(body) if body else None,
            request_params=params,
            status=0,  # Indicate failure
            response_headers=None,
            response_body=str(e),
            execution_time=execution_time,
            error_message=str(e),
            is_success=False
        )
        
        # Create RequestHistory entry for new model
        if hasattr(api, 'url') and user:
            from .models import RequestHistory
            history_entry = RequestHistory.objects.create(
                request=api,
                user=user,
                http_method=method,
                full_url=endpoint,
                request_headers=headers,
                request_body=str(body) if body else None,
                query_params=params,
                status_code=0,
                response_headers=None,
                response_body=str(e),
                response_size=len(str(e).encode('utf-8')),
                execution_time=execution_time,
                is_success=False,
                error_message=str(e),
                environment=environment,
                variable_snapshot=None  # To be implemented with variable system
            )
        
        return {
            'status': 0,
            'body': str(e),
            'execution_time': execution_time,
            'error': str(e),
            'is_success': False,
            'log_id': log_entry.id,
            'history_id': history_entry.id if hasattr(api, 'url') and user else None
        }


def apply_authentication(headers, auth_type, auth_config):
    """Apply authentication headers based on auth type"""
    if auth_type == 'api-key':
        key_name = auth_config.get('key', 'X-API-Key')
        key_value = auth_config.get('value', '')
        header_format = auth_config.get('header_format', '{value}')
        headers[key_name] = header_format.format(value=key_value)
    elif auth_type == 'bearer':
        token = auth_config.get('token', '')
        headers['Authorization'] = f'Bearer {token}'
    elif auth_type == 'basic':
        import base64
        username = auth_config.get('username', '')
        password = auth_config.get('password', '')
        credentials = base64.b64encode(f'{username}:{password}'.encode()).decode()
        headers['Authorization'] = f'Basic {credentials}'
    
    return headers


def execute_request_with_variables(request_obj, environment=None, variables=None, user=None):
    """Execute a request with variable substitution"""
    # Get configuration
    try:
        config = request_obj.configuration
    except:
        from .models import RequestConfiguration
        config = RequestConfiguration.objects.create(request=request_obj)
    
    # Prepare headers with variables
    headers = config.headers or {}
    url = request_obj.url
    
    # Apply variable substitution
    if variables:
        headers = substitute_variables_in_dict(headers, variables)
        url = substitute_variables_in_string(url, variables)
    
    # Apply environment variables if provided
    if environment:
        from .models import Variable
        env_vars = Variable.objects.filter(
            scope='environment',
            scope_reference_id=environment.id
        )
        env_dict = {var.key: var.value for var in env_vars}
        headers = substitute_variables_in_dict(headers, env_dict)
        url = substitute_variables_in_string(url, env_dict)
    
    # Apply authentication
    if config.auth_type and config.auth_config:
        headers = apply_authentication(headers, config.auth_type, config.auth_config)
    
    # Prepare body based on type
    body = None
    if config.body_type == 'raw' and config.body_content:
        body_content = config.body_content
        if variables:
            body_content = substitute_variables_in_string(body_content, variables)
        try:
            body = json.loads(body_content)
        except json.JSONDecodeError:
            body = body_content
    
    # Prepare query params
    params = config.query_params or {}
    if variables:
        params = substitute_variables_in_dict(params, variables)
    
    # Execute request
    return test_api(request_obj, custom_headers=headers, custom_body=body, 
                   custom_params=params, user=user, environment=environment)


def substitute_variables_in_string(text, variables):
    """Substitute variables in a string using {{variable_name}} syntax"""
    import re
    if not text or not variables:
        return text
    
    def replace_var(match):
        var_name = match.group(1)
        return str(variables.get(var_name, match.group(0)))
    
    return re.sub(r'\{\{([^}]+)\}\}', replace_var, text)


def substitute_variables_in_dict(data, variables):
    """Recursively substitute variables in a dictionary"""
    if isinstance(data, dict):
        return {k: substitute_variables_in_dict(v, variables) for k, v in data.items()}
    elif isinstance(data, list):
        return [substitute_variables_in_dict(item, variables) for item in data]
    elif isinstance(data, str):
        return substitute_variables_in_string(data, variables)
    else:
        return data