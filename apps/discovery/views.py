"""Views for discovery app."""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q, Count
from .models import DiscoveredEndpoint, EndpointDiscoveryLog, APIKeyValidationLog
from .serializers import (
    DiscoveredEndpointSerializer,
    EndpointDiscoveryLogSerializer,
    APIKeyValidationLogSerializer,
    DiscoveryInitiateSerializer,
    APIKeyValidationSerializer
)
from .discovery_service import DiscoveryService
from .validation_service import APIKeyValidationService


class DiscoveredEndpointViewSet(viewsets.ModelViewSet):
    """ViewSet for DiscoveredEndpoint model."""
    
    queryset = DiscoveredEndpoint.objects.all()
    serializer_class = DiscoveredEndpointSerializer
    
    def get_queryset(self):
        """Filter queryset based on query parameters."""
        queryset = super().get_queryset()
        
        # Filter by source URL
        source_url = self.request.query_params.get('source_url')
        if source_url:
            queryset = queryset.filter(source_url__icontains=source_url)
        
        # Filter by authentication required
        auth_required = self.request.query_params.get('authentication_required')
        if auth_required is not None:
            auth_required_bool = auth_required.lower() in ['true', '1', 'yes']
            queryset = queryset.filter(authentication_required=auth_required_bool)
        
        # Filter by validation status
        validation_status = self.request.query_params.get('validation_status')
        if validation_status:
            queryset = queryset.filter(validation_status=validation_status)
        
        # Filter by active status
        is_active = self.request.query_params.get('is_active')
        if is_active is not None:
            is_active_bool = is_active.lower() in ['true', '1', 'yes']
            queryset = queryset.filter(is_active=is_active_bool)
        
        # Ordering
        ordering = self.request.query_params.get('ordering', '-discovered_at')
        queryset = queryset.order_by(ordering)
        
        return queryset


class EndpointDiscoveryLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for EndpointDiscoveryLog model (read-only)."""
    
    queryset = EndpointDiscoveryLog.objects.all()
    serializer_class = EndpointDiscoveryLogSerializer
    
    def get_queryset(self):
        """Filter queryset based on query parameters."""
        queryset = super().get_queryset()
        
        # Filter by target URL
        target_url = self.request.query_params.get('target_url')
        if target_url:
            queryset = queryset.filter(target_url__icontains=target_url)
        
        # Filter by status
        log_status = self.request.query_params.get('status')
        if log_status:
            queryset = queryset.filter(status=log_status)
        
        # Filter by date range
        date_from = self.request.query_params.get('date_from')
        if date_from:
            queryset = queryset.filter(created_at__gte=date_from)
        
        date_to = self.request.query_params.get('date_to')
        if date_to:
            queryset = queryset.filter(created_at__lte=date_to)
        
        return queryset


class APIKeyValidationLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for APIKeyValidationLog model (read-only)."""
    
    queryset = APIKeyValidationLog.objects.all()
    serializer_class = APIKeyValidationLogSerializer
    
    def get_queryset(self):
        """Filter queryset based on query parameters."""
        queryset = super().get_queryset()
        
        # Filter by endpoint URL
        endpoint_url = self.request.query_params.get('endpoint_url')
        if endpoint_url:
            queryset = queryset.filter(endpoint_url__icontains=endpoint_url)
        
        # Filter by validation result
        validation_result = self.request.query_params.get('validation_result')
        if validation_result:
            queryset = queryset.filter(validation_result=validation_result)
        
        # Filter by date range
        date_from = self.request.query_params.get('date_from')
        if date_from:
            queryset = queryset.filter(created_at__gte=date_from)
        
        date_to = self.request.query_params.get('date_to')
        if date_to:
            queryset = queryset.filter(created_at__lte=date_to)
        
        return queryset


class DiscoveryActionViewSet(viewsets.ViewSet):
    """ViewSet for discovery actions."""
    
    @action(detail=False, methods=['post'])
    def initiate(self, request):
        """Initiate endpoint discovery."""
        serializer = DiscoveryInitiateSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        # Extract validated data
        target_url = serializer.validated_data['target_url']
        discovery_depth = serializer.validated_data.get('discovery_depth', 1)
        include_external = serializer.validated_data.get('include_external', False)
        authentication_hints = serializer.validated_data.get('authentication_hints', [])
        
        # Initiate discovery
        discovery_service = DiscoveryService()
        result = discovery_service.discover_endpoints(
            target_url=target_url,
            discovery_depth=discovery_depth,
            include_external=include_external,
            authentication_hints=authentication_hints
        )
        
        return Response(result, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def validate_key(self, request):
        """Validate API key."""
        serializer = APIKeyValidationSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        # Extract validated data
        endpoint_url = serializer.validated_data['endpoint_url']
        authentication_type = serializer.validated_data['authentication_type']
        credentials = serializer.validated_data['credentials']
        discovered_endpoint_id = serializer.validated_data.get('discovered_endpoint_id')
        
        # Validate credentials
        validation_service = APIKeyValidationService()
        result = validation_service.validate_credentials(
            endpoint_url=endpoint_url,
            authentication_type=authentication_type,
            credentials=credentials,
            discovered_endpoint_id=discovered_endpoint_id
        )
        
        return Response(result, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get discovery and validation statistics."""
        
        # Count discoveries
        total_discoveries = EndpointDiscoveryLog.objects.count()
        successful_discoveries = EndpointDiscoveryLog.objects.filter(
            status=EndpointDiscoveryLog.STATUS_SUCCESS
        ).count()
        
        # Count endpoints
        total_endpoints = DiscoveredEndpoint.objects.count()
        active_endpoints = DiscoveredEndpoint.objects.filter(is_active=True).count()
        
        # Count validations
        total_validations = APIKeyValidationLog.objects.count()
        successful_validations = APIKeyValidationLog.objects.filter(
            validation_result=APIKeyValidationLog.RESULT_VALID
        ).count()
        
        # Endpoints by authentication type
        endpoints_by_auth_type = DiscoveredEndpoint.objects.values(
            'authentication_type'
        ).annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Recent discovery success rate (last 10 discoveries)
        recent_discoveries = EndpointDiscoveryLog.objects.order_by('-created_at')[:10]
        recent_success_count = sum(
            1 for d in recent_discoveries 
            if d.status == EndpointDiscoveryLog.STATUS_SUCCESS
        )
        recent_success_rate = (
            (recent_success_count / len(recent_discoveries) * 100) 
            if recent_discoveries else 0
        )
        
        return Response({
            'total_discoveries': total_discoveries,
            'successful_discoveries': successful_discoveries,
            'total_endpoints_discovered': total_endpoints,
            'active_endpoints': active_endpoints,
            'total_validations': total_validations,
            'successful_validations': successful_validations,
            'endpoints_by_auth_type': list(endpoints_by_auth_type),
            'recent_discovery_success_rate': round(recent_success_rate, 2),
        })
