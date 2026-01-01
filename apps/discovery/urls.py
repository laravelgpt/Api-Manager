"""URL configuration for discovery app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    DiscoveredEndpointViewSet,
    EndpointDiscoveryLogViewSet,
    APIKeyValidationLogViewSet,
    DiscoveryActionViewSet
)

router = DefaultRouter()
router.register(r'endpoints', DiscoveredEndpointViewSet, basename='discovered-endpoint')
router.register(r'logs', EndpointDiscoveryLogViewSet, basename='discovery-log')
router.register(r'validations', APIKeyValidationLogViewSet, basename='validation-log')
router.register(r'actions', DiscoveryActionViewSet, basename='discovery-action')

urlpatterns = [
    path('', include(router.urls)),
]
