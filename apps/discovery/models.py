from django.db import models


class DiscoveredEndpoint(models.Model):
    """Model representing API endpoints found through automated discovery."""
    
    # Authentication type choices
    AUTH_TYPE_API_KEY = 'api_key'
    AUTH_TYPE_BEARER = 'bearer'
    AUTH_TYPE_BASIC = 'basic'
    AUTH_TYPE_OAUTH = 'oauth'
    AUTH_TYPE_CUSTOM = 'custom'
    AUTH_TYPE_UNKNOWN = 'unknown'
    
    AUTH_TYPE_CHOICES = [
        (AUTH_TYPE_API_KEY, 'API Key'),
        (AUTH_TYPE_BEARER, 'Bearer Token'),
        (AUTH_TYPE_BASIC, 'Basic Auth'),
        (AUTH_TYPE_OAUTH, 'OAuth'),
        (AUTH_TYPE_CUSTOM, 'Custom'),
        (AUTH_TYPE_UNKNOWN, 'Unknown'),
    ]
    
    # Validation status choices
    STATUS_PENDING = 'pending'
    STATUS_VALID = 'valid'
    STATUS_INVALID = 'invalid'
    STATUS_NOT_TESTED = 'not_tested'
    STATUS_ERROR = 'error'
    
    VALIDATION_STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_VALID, 'Valid'),
        (STATUS_INVALID, 'Invalid'),
        (STATUS_NOT_TESTED, 'Not Tested'),
        (STATUS_ERROR, 'Error'),
    ]
    
    source_url = models.URLField(help_text="Website or page from which endpoint was discovered")
    endpoint_url = models.URLField(help_text="The discovered API endpoint URL")
    http_methods = models.JSONField(
        blank=True, 
        null=True, 
        help_text="List of HTTP methods detected for this endpoint"
    )
    discovery_method = models.TextField(
        blank=True, 
        null=True, 
        help_text="Method used to discover this endpoint"
    )
    authentication_required = models.BooleanField(
        default=False, 
        help_text="Whether authentication is required"
    )
    authentication_type = models.CharField(
        max_length=20,
        choices=AUTH_TYPE_CHOICES,
        blank=True,
        null=True,
        help_text="Type of authentication detected"
    )
    validation_status = models.CharField(
        max_length=20,
        choices=VALIDATION_STATUS_CHOICES,
        default=STATUS_PENDING,
        help_text="Status of credential validation"
    )
    notes = models.TextField(
        blank=True, 
        null=True, 
        help_text="Additional metadata or observations"
    )
    is_active = models.BooleanField(
        default=True, 
        help_text="Whether endpoint is currently active"
    )
    discovered_at = models.DateTimeField(
        auto_now_add=True, 
        help_text="Timestamp when endpoint was discovered"
    )
    last_validated_at = models.DateTimeField(
        blank=True, 
        null=True, 
        help_text="Timestamp of most recent validation attempt"
    )
    
    class Meta:
        ordering = ['-discovered_at']
        verbose_name = 'Discovered Endpoint'
        verbose_name_plural = 'Discovered Endpoints'
        indexes = [
            models.Index(fields=['source_url']),
            models.Index(fields=['validation_status']),
            models.Index(fields=['discovered_at']),
        ]
    
    def __str__(self):
        return f"{self.endpoint_url} (from {self.source_url})"


class EndpointDiscoveryLog(models.Model):
    """Model tracking each discovery operation performed on a target website."""
    
    # Status choices
    STATUS_SUCCESS = 'success'
    STATUS_PARTIAL = 'partial_success'
    STATUS_FAILED = 'failed'
    STATUS_IN_PROGRESS = 'in_progress'
    
    STATUS_CHOICES = [
        (STATUS_SUCCESS, 'Success'),
        (STATUS_PARTIAL, 'Partial Success'),
        (STATUS_FAILED, 'Failed'),
        (STATUS_IN_PROGRESS, 'In Progress'),
    ]
    
    target_url = models.URLField(help_text="URL of the website being scanned")
    discovery_method = models.TextField(
        blank=True, 
        null=True, 
        help_text="Primary discovery strategy used"
    )
    endpoints_found = models.IntegerField(
        default=0, 
        help_text="Count of endpoints discovered"
    )
    execution_time = models.FloatField(
        blank=True, 
        null=True, 
        help_text="Time taken for discovery operation in seconds"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_IN_PROGRESS,
        help_text="Outcome status of discovery operation"
    )
    error_message = models.TextField(
        blank=True, 
        null=True, 
        help_text="Error details if discovery failed"
    )
    metadata = models.JSONField(
        blank=True, 
        null=True, 
        help_text="Additional discovery configuration and results"
    )
    created_at = models.DateTimeField(
        auto_now_add=True, 
        help_text="Timestamp when discovery was initiated"
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Endpoint Discovery Log'
        verbose_name_plural = 'Endpoint Discovery Logs'
        indexes = [
            models.Index(fields=['target_url']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Discovery of {self.target_url} - {self.status} ({self.endpoints_found} found)"


class APIKeyValidationLog(models.Model):
    """Model recording each attempt to validate API credentials against an endpoint."""
    
    # Authentication type choices (reuse from DiscoveredEndpoint)
    AUTH_TYPE_API_KEY = 'api_key'
    AUTH_TYPE_BEARER = 'bearer'
    AUTH_TYPE_BASIC = 'basic'
    AUTH_TYPE_OAUTH = 'oauth'
    AUTH_TYPE_CUSTOM = 'custom'
    AUTH_TYPE_UNKNOWN = 'unknown'
    
    AUTH_TYPE_CHOICES = [
        (AUTH_TYPE_API_KEY, 'API Key'),
        (AUTH_TYPE_BEARER, 'Bearer Token'),
        (AUTH_TYPE_BASIC, 'Basic Auth'),
        (AUTH_TYPE_OAUTH, 'OAuth'),
        (AUTH_TYPE_CUSTOM, 'Custom'),
        (AUTH_TYPE_UNKNOWN, 'Unknown'),
    ]
    
    # Validation result choices
    RESULT_VALID = 'valid'
    RESULT_INVALID = 'invalid'
    RESULT_ERROR = 'error'
    RESULT_TIMEOUT = 'timeout'
    RESULT_UNAUTHORIZED = 'unauthorized'
    RESULT_FORBIDDEN = 'forbidden'
    
    VALIDATION_RESULT_CHOICES = [
        (RESULT_VALID, 'Valid'),
        (RESULT_INVALID, 'Invalid'),
        (RESULT_ERROR, 'Error'),
        (RESULT_TIMEOUT, 'Timeout'),
        (RESULT_UNAUTHORIZED, 'Unauthorized'),
        (RESULT_FORBIDDEN, 'Forbidden'),
    ]
    
    discovered_endpoint = models.ForeignKey(
        DiscoveredEndpoint,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='validations',
        help_text="Reference to DiscoveredEndpoint if applicable"
    )
    endpoint_url = models.URLField(help_text="URL where validation was attempted")
    authentication_type = models.CharField(
        max_length=20,
        choices=AUTH_TYPE_CHOICES,
        help_text="Type of authentication being validated"
    )
    credential_identifier = models.TextField(
        blank=True, 
        null=True, 
        help_text="Masked or hashed identifier for the credential"
    )
    validation_result = models.CharField(
        max_length=20,
        choices=VALIDATION_RESULT_CHOICES,
        help_text="Outcome of validation attempt"
    )
    status_code = models.IntegerField(
        blank=True, 
        null=True, 
        help_text="HTTP status code received"
    )
    response_message = models.TextField(
        blank=True, 
        null=True, 
        help_text="Response body or error message"
    )
    execution_time = models.FloatField(
        blank=True, 
        null=True, 
        help_text="Time taken for validation request in seconds"
    )
    created_at = models.DateTimeField(
        auto_now_add=True, 
        help_text="Timestamp of validation attempt"
    )
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'API Key Validation Log'
        verbose_name_plural = 'API Key Validation Logs'
        indexes = [
            models.Index(fields=['endpoint_url']),
            models.Index(fields=['validation_result']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Validation of {self.endpoint_url} - {self.validation_result}"
