"""Serializers for discovery models."""

from rest_framework import serializers
from .models import DiscoveredEndpoint, EndpointDiscoveryLog, APIKeyValidationLog


class DiscoveredEndpointSerializer(serializers.ModelSerializer):
    """Serializer for DiscoveredEndpoint model."""
    
    class Meta:
        model = DiscoveredEndpoint
        fields = [
            'id',
            'source_url',
            'endpoint_url',
            'http_methods',
            'discovery_method',
            'authentication_required',
            'authentication_type',
            'validation_status',
            'notes',
            'is_active',
            'discovered_at',
            'last_validated_at',
        ]
        read_only_fields = ['id', 'discovered_at']


class EndpointDiscoveryLogSerializer(serializers.ModelSerializer):
    """Serializer for EndpointDiscoveryLog model."""
    
    class Meta:
        model = EndpointDiscoveryLog
        fields = [
            'id',
            'target_url',
            'discovery_method',
            'endpoints_found',
            'execution_time',
            'status',
            'error_message',
            'metadata',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class APIKeyValidationLogSerializer(serializers.ModelSerializer):
    """Serializer for APIKeyValidationLog model."""
    
    discovered_endpoint_id = serializers.IntegerField(
        source='discovered_endpoint.id',
        read_only=True,
        allow_null=True
    )
    
    class Meta:
        model = APIKeyValidationLog
        fields = [
            'id',
            'discovered_endpoint_id',
            'endpoint_url',
            'authentication_type',
            'credential_identifier',
            'validation_result',
            'status_code',
            'response_message',
            'execution_time',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class DiscoveryInitiateSerializer(serializers.Serializer):
    """Serializer for initiating discovery."""
    
    target_url = serializers.URLField(required=True)
    discovery_depth = serializers.IntegerField(default=1, min_value=0, max_value=3)
    include_external = serializers.BooleanField(default=False)
    authentication_hints = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        allow_empty=True
    )


class APIKeyValidationSerializer(serializers.Serializer):
    """Serializer for API key validation."""
    
    endpoint_url = serializers.URLField(required=True)
    authentication_type = serializers.ChoiceField(
        choices=[
            ('api_key', 'API Key'),
            ('bearer', 'Bearer Token'),
            ('basic', 'Basic Auth'),
            ('oauth', 'OAuth'),
            ('custom', 'Custom'),
        ],
        required=True
    )
    credentials = serializers.JSONField(required=True)
    discovered_endpoint_id = serializers.IntegerField(required=False, allow_null=True)
"""Serializers for discovery models."""

from rest_framework import serializers
from .models import DiscoveredEndpoint, EndpointDiscoveryLog, APIKeyValidationLog


class DiscoveredEndpointSerializer(serializers.ModelSerializer):
    """Serializer for DiscoveredEndpoint model."""
    
    class Meta:
        model = DiscoveredEndpoint
        fields = [
            'id',
            'source_url',
            'endpoint_url',
            'http_methods',
            'discovery_method',
            'authentication_required',
            'authentication_type',
            'validation_status',
            'notes',
            'is_active',
            'discovered_at',
            'last_validated_at',
        ]
        read_only_fields = ['id', 'discovered_at']


class EndpointDiscoveryLogSerializer(serializers.ModelSerializer):
    """Serializer for EndpointDiscoveryLog model."""
    
    class Meta:
        model = EndpointDiscoveryLog
        fields = [
            'id',
            'target_url',
            'discovery_method',
            'endpoints_found',
            'execution_time',
            'status',
            'error_message',
            'metadata',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class APIKeyValidationLogSerializer(serializers.ModelSerializer):
    """Serializer for APIKeyValidationLog model."""
    
    discovered_endpoint_id = serializers.IntegerField(
        source='discovered_endpoint.id',
        read_only=True,
        allow_null=True
    )
    
    class Meta:
        model = APIKeyValidationLog
        fields = [
            'id',
            'discovered_endpoint_id',
            'endpoint_url',
            'authentication_type',
            'credential_identifier',
            'validation_result',
            'status_code',
            'response_message',
            'execution_time',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']


class DiscoveryInitiateSerializer(serializers.Serializer):
    """Serializer for initiating discovery."""
    
    target_url = serializers.URLField(required=True)
    discovery_depth = serializers.IntegerField(default=1, min_value=0, max_value=3)
    include_external = serializers.BooleanField(default=False)
    authentication_hints = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        allow_empty=True
    )


class APIKeyValidationSerializer(serializers.Serializer):
    """Serializer for API key validation."""
    
    endpoint_url = serializers.URLField(required=True)
    authentication_type = serializers.ChoiceField(
        choices=[
            ('api_key', 'API Key'),
            ('bearer', 'Bearer Token'),
            ('basic', 'Basic Auth'),
            ('oauth', 'OAuth'),
            ('custom', 'Custom'),
        ],
        required=True
    )
    credentials = serializers.JSONField(required=True)
    discovered_endpoint_id = serializers.IntegerField(required=False, allow_null=True)
