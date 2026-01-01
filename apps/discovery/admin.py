"""Admin configuration for discovery models."""

from django.contrib import admin
from .models import DiscoveredEndpoint, EndpointDiscoveryLog, APIKeyValidationLog


@admin.register(DiscoveredEndpoint)
class DiscoveredEndpointAdmin(admin.ModelAdmin):
    """Admin interface for DiscoveredEndpoint."""
    
    list_display = [
        'endpoint_url',
        'source_url',
        'authentication_type',
        'validation_status',
        'is_active',
        'discovered_at',
    ]
    list_filter = [
        'authentication_type',
        'validation_status',
        'is_active',
        'authentication_required',
        'discovered_at',
    ]
    search_fields = [
        'endpoint_url',
        'source_url',
        'notes',
    ]
    readonly_fields = ['discovered_at', 'last_validated_at']
    date_hierarchy = 'discovered_at'


@admin.register(EndpointDiscoveryLog)
class EndpointDiscoveryLogAdmin(admin.ModelAdmin):
    """Admin interface for EndpointDiscoveryLog."""
    
    list_display = [
        'target_url',
        'status',
        'endpoints_found',
        'execution_time',
        'created_at',
    ]
    list_filter = [
        'status',
        'created_at',
    ]
    search_fields = [
        'target_url',
        'error_message',
    ]
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(APIKeyValidationLog)
class APIKeyValidationLogAdmin(admin.ModelAdmin):
    """Admin interface for APIKeyValidationLog."""
    
    list_display = [
        'endpoint_url',
        'authentication_type',
        'validation_result',
        'status_code',
        'execution_time',
        'created_at',
    ]
    list_filter = [
        'authentication_type',
        'validation_result',
        'created_at',
    ]
    search_fields = [
        'endpoint_url',
        'credential_identifier',
        'response_message',
    ]
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
