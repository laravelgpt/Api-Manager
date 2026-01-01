from django.db import models
from django.contrib.auth.models import User


class Collection(models.Model):
    """Collection Entity - Group related API requests into logical collections"""
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='collections')
    # team_reference = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)  # Optional team workspace assignment
    VISIBILITY_CHOICES = [
        ('public', 'Public'),
        ('private', 'Private'),
        ('team', 'Team-shared'),
    ]
    visibility = models.CharField(max_length=10, choices=VISIBILITY_CHOICES, default='private')
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)
    icon = models.CharField(max_length=50, blank=True, null=True)  # Optional custom icon identifier
    color_theme = models.CharField(max_length=20, blank=True, null=True)  # UI customization color
    version = models.CharField(max_length=20, default='1.0.0')  # Collection version number for tracking changes

    def __str__(self):
        return self.name


class Folder(models.Model):
    """Folder Entity - Organize requests within collections using nested folder structure"""
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name='folders')
    parent_folder = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='subfolders')  # For nested folder structure
    order_index = models.IntegerField(default=0)  # Display ordering within parent
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Request(models.Model):
    """Request Entity (Enhanced) - Store comprehensive HTTP request configuration"""
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name='requests')
    folder = models.ForeignKey(Folder, on_delete=models.SET_NULL, null=True, blank=True, related_name='requests')
    METHOD_CHOICES = [
        ('GET', 'GET'),
        ('POST', 'POST'),
        ('PUT', 'PUT'),
        ('PATCH', 'PATCH'),
        ('DELETE', 'DELETE'),
        ('HEAD', 'HEAD'),
        ('OPTIONS', 'OPTIONS'),
    ]
    method = models.CharField(max_length=10, choices=METHOD_CHOICES, default='GET')
    url = models.TextField()  # URL template with variable placeholders
    order_index = models.IntegerField(default=0)  # Display ordering
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)
    pre_request_script = models.TextField(blank=True, null=True)  # JavaScript code executed before request
    test_script = models.TextField(blank=True, null=True)  # JavaScript code executed after response
    request_timeout = models.IntegerField(default=30)  # Maximum execution time in seconds

    def __str__(self):
        return self.name


class RequestConfiguration(models.Model):
    """Request Configuration Entity - Store detailed request settings separate from main request entity"""
    id = models.AutoField(primary_key=True)
    request = models.OneToOneField(Request, on_delete=models.CASCADE, related_name='configuration')
    headers = models.JSONField(blank=True, null=True)  # JSON structure for request headers
    query_params = models.JSONField(blank=True, null=True)  # JSON structure for URL parameters
    path_variables = models.JSONField(blank=True, null=True)  # JSON structure for URL path variables
    BODY_TYPE_CHOICES = [
        ('none', 'none'),
        ('raw', 'raw'),
        ('form-data', 'form-data'),
        ('urlencoded', 'urlencoded'),
        ('binary', 'binary'),
        ('graphql', 'graphql'),
    ]
    body_type = models.CharField(max_length=20, choices=BODY_TYPE_CHOICES, default='none')
    body_content = models.TextField(blank=True, null=True)  # Raw body content
    form_data = models.JSONField(blank=True, null=True)  # JSON structure for multipart form data
    url_encoded_data = models.JSONField(blank=True, null=True)  # JSON structure for URL encoded data
    AUTH_TYPE_CHOICES = [
        ('none', 'none'),
        ('api-key', 'api-key'),
        ('bearer', 'bearer'),
        ('basic', 'basic'),
        ('oauth1', 'oauth1'),
        ('oauth2', 'oauth2'),
    ]
    auth_type = models.CharField(max_length=20, choices=AUTH_TYPE_CHOICES, default='none')
    auth_config = models.JSONField(blank=True, null=True)  # JSON structure for auth settings

    def __str__(self):
        return f"Config for {self.request.name}"


class Environment(models.Model):
    """Environment Entity - Manage different execution contexts (development, staging, production)"""
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='environments')
    # workspace_reference = models.ForeignKey('Workspace', on_delete=models.SET_NULL, null=True, blank=True)  # Optional workspace assignment
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=False)  # Whether currently selected
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Variable(models.Model):
    """Variable Entity - Store reusable variable definitions"""
    id = models.AutoField(primary_key=True)
    key = models.CharField(max_length=100)  # Variable name
    value = models.TextField()  # Current value
    initial_value = models.TextField(blank=True, null=True)  # Default value (for sharing without exposing secrets)
    VARIABLE_TYPE_CHOICES = [
        ('string', 'string'),
        ('number', 'number'),
        ('boolean', 'boolean'),
        ('secret', 'secret'),
    ]
    variable_type = models.CharField(max_length=20, choices=VARIABLE_TYPE_CHOICES, default='string')
    SCOPE_CHOICES = [
        ('global', 'global'),
        ('collection', 'collection'),
        ('environment', 'environment'),
        ('local', 'local'),
    ]
    scope = models.CharField(max_length=20, choices=SCOPE_CHOICES, default='global')
    scope_reference_id = models.IntegerField(null=True, blank=True)  # ID of collection or environment if applicable
    description = models.TextField(blank=True, null=True)  # Variable purpose
    is_enabled = models.BooleanField(default=True)  # Whether variable is active
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.key} ({self.scope})"


class RequestHistory(models.Model):
    """Request History Entity (Enhanced) - Track all executed requests with complete context"""
    id = models.AutoField(primary_key=True)
    request = models.ForeignKey(Request, on_delete=models.CASCADE, null=True, blank=True, related_name='histories')  # Original request if from collection
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='request_histories')  # User who executed request
    execution_timestamp = models.DateTimeField(auto_now_add=True)  # When request was executed
    http_method = models.CharField(max_length=10)  # Actual method used
    full_url = models.TextField()  # Complete URL after variable substitution
    request_headers = models.JSONField(blank=True, null=True)  # JSON of sent headers
    request_body = models.TextField(blank=True, null=True)  # Actual sent body
    query_params = models.JSONField(blank=True, null=True)  # Actual query params
    status_code = models.IntegerField()  # HTTP response status
    response_headers = models.JSONField(blank=True, null=True)  # JSON of response headers
    response_body = models.TextField()  # Complete response content
    response_size = models.IntegerField()  # Size in bytes
    execution_time = models.FloatField()  # Duration in milliseconds
    is_success = models.BooleanField()  # Whether request succeeded
    error_message = models.TextField(blank=True, null=True)  # Error details if failed
    environment = models.ForeignKey(Environment, on_delete=models.SET_NULL, null=True, blank=True, related_name='histories')  # Environment used during execution
    variable_snapshot = models.JSONField(blank=True, null=True)  # JSON of all variables at execution time

    class Meta:
        ordering = ['-execution_timestamp']

    def __str__(self):
        return f"History for {self.request.name if self.request else 'External Request'} at {self.execution_timestamp}"


class ResponseExample(models.Model):
    """Response Example Entity - Store example responses for documentation and testing"""
    id = models.AutoField(primary_key=True)
    request = models.ForeignKey(Request, on_delete=models.CASCADE, related_name='examples')  # Associated request
    name = models.CharField(max_length=100)  # Example name
    description = models.TextField(blank=True, null=True)  # Example purpose
    status_code = models.IntegerField()  # Example status code
    response_headers = models.JSONField()  # JSON headers
    response_body = models.TextField()  # Example body content
    created_at = models.DateTimeField(auto_now_add=True)  # Creation time
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_examples')  # User who created example

    def __str__(self):
        return f"{self.name} for {self.request.name}"


class Api(models.Model):
    """Legacy Api model - kept for backward compatibility"""
    name = models.CharField(max_length=100)
    endpoint = models.URLField()
    method = models.CharField(
        max_length=10,
        choices=[
            ('GET','GET'),
            ('POST','POST'),
            ('PUT','PUT'),
            ('PATCH','PATCH'),
            ('DELETE','DELETE')
        ]
    )
    headers = models.JSONField(blank=True, null=True)
    body = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class TestSuite(models.Model):
    """Test Suite Entity - Group tests for collection runner execution"""
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)  # Suite name
    description = models.TextField(blank=True, null=True)  # Suite purpose
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name='test_suites')  # Collection to test
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='test_suites')  # User reference
    environment = models.ForeignKey(Environment, on_delete=models.SET_NULL, null=True, blank=True, related_name='test_suites')  # Default environment
    configuration = models.JSONField()  # JSON for test settings (iterations, delay, data file)
    created_at = models.DateTimeField(auto_now_add=True)  # Creation time
    modified_at = models.DateTimeField(auto_now=True)  # Last update time

    def __str__(self):
        return self.name


class TestExecution(models.Model):
    """Test Execution Entity - Record test suite run results"""
    id = models.AutoField(primary_key=True)
    test_suite = models.ForeignKey(TestSuite, on_delete=models.CASCADE, related_name='executions')  # Parent suite
    started_at = models.DateTimeField(auto_now_add=True)  # Execution start time
    completed_at = models.DateTimeField(null=True, blank=True)  # Execution end time
    total_requests = models.IntegerField(default=0)  # Number of requests executed
    passed_requests = models.IntegerField(default=0)  # Number of successful requests
    failed_requests = models.IntegerField(default=0)  # Number of failed requests
    total_assertions = models.IntegerField(default=0)  # Number of test assertions
    passed_assertions = models.IntegerField(default=0)  # Number passing assertions
    failed_assertions = models.IntegerField(default=0)  # Number failing assertions
    STATUS_CHOICES = [
        ('running', 'running'),
        ('completed', 'completed'),
        ('failed', 'failed'),
        ('cancelled', 'cancelled'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='running')  # Execution status
    error_summary = models.JSONField(blank=True, null=True)  # JSON of all errors
    execution_environment = models.ForeignKey(Environment, on_delete=models.SET_NULL, null=True, blank=True)  # Environment used

    def __str__(self):
        return f"{self.test_suite.name} execution at {self.started_at}"


class TestResult(models.Model):
    """Test Result Entity - Individual request test result within execution"""
    id = models.AutoField(primary_key=True)
    test_execution = models.ForeignKey(TestExecution, on_delete=models.CASCADE, related_name='test_results')  # Parent execution
    request = models.ForeignKey(Request, on_delete=models.CASCADE, related_name='test_results')  # Request tested
    request_order = models.IntegerField()  # Sequence in execution
    status_code = models.IntegerField()  # Response status
    execution_time = models.FloatField()  # Request duration
    assertions_passed = models.IntegerField(default=0)  # Number passing
    assertions_failed = models.IntegerField(default=0)  # Number failing
    assertion_details = models.JSONField(blank=True, null=True)  # JSON of all assertion results
    error_message = models.TextField(blank=True, null=True)  # Failure details if applicable
    response_snapshot = models.JSONField(blank=True, null=True)  # JSON of key response data

    def __str__(self):
        return f"Result for {self.request.name} in execution {self.test_execution.id}"


class Monitor(models.Model):
    """Monitor Entity - Schedule periodic API health checks"""
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)  # Monitor name
    description = models.TextField(blank=True, null=True)  # Monitor purpose
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name='monitors')  # Collection to monitor
    environment = models.ForeignKey(Environment, on_delete=models.SET_NULL, null=True, blank=True, related_name='monitors')  # Environment for execution
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='monitors')  # User reference
    schedule = models.CharField(max_length=100)  # Cron expression or interval
    is_active = models.BooleanField(default=True)  # Whether monitor is running
    last_run = models.DateTimeField(null=True, blank=True)  # Timestamp of last execution
    next_run = models.DateTimeField(null=True, blank=True)  # Timestamp of next scheduled run
    notification_settings = models.JSONField()  # JSON for alert configuration
    created_at = models.DateTimeField(auto_now_add=True)  # Creation time
    modified_at = models.DateTimeField(auto_now=True)  # Last update time

    def __str__(self):
        return self.name


class MonitorResult(models.Model):
    """Monitor Result Entity - Record monitor execution results"""
    id = models.AutoField(primary_key=True)
    monitor = models.ForeignKey(Monitor, on_delete=models.CASCADE, related_name='results')  # Parent monitor
    execution_timestamp = models.DateTimeField(auto_now_add=True)  # When monitor ran
    total_requests = models.IntegerField()  # Number executed
    passed_requests = models.IntegerField()  # Number successful
    failed_requests = models.IntegerField()  # Number failed
    average_response_time = models.FloatField()  # Mean execution time
    STATUS_CHOICES = [
        ('success', 'success'),
        ('partial_failure', 'partial_failure'),
        ('failure', 'failure'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='success')  # Execution status
    error_summary = models.JSONField(blank=True, null=True)  # JSON of failures
    notifications_sent = models.BooleanField(default=False)  # Whether alerts were triggered

    def __str__(self):
        return f"Result for {self.monitor.name} at {self.execution_timestamp}"


class Workspace(models.Model):
    """Workspace Entity - Team collaboration environment"""
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)  # Workspace name
    description = models.TextField(blank=True, null=True)  # Workspace purpose
    WORKSPACE_TYPE_CHOICES = [
        ('personal', 'personal'),
        ('team', 'team'),
        ('public', 'public'),
    ]
    type = models.CharField(max_length=20, choices=WORKSPACE_TYPE_CHOICES, default='personal')
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_workspaces')  # User reference
    created_at = models.DateTimeField(auto_now_add=True)  # Creation time
    modified_at = models.DateTimeField(auto_now=True)  # Last update time

    def __str__(self):
        return self.name


class WorkspaceMember(models.Model):
    """Workspace Member Entity - Manage workspace access and permissions"""
    id = models.AutoField(primary_key=True)
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, related_name='members')  # Parent workspace
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workspace_memberships')  # Member user
    ROLE_CHOICES = [
        ('viewer', 'viewer'),
        ('editor', 'editor'),
        ('admin', 'admin'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='viewer')  # Role in workspace
    joined_at = models.DateTimeField(auto_now_add=True)  # When user was added
    invited_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='invited_members')  # User who added member

    class Meta:
        unique_together = ('workspace', 'user')  # Each user can only be once in a workspace

    def __str__(self):
        return f"{self.user.username} in {self.workspace.name} as {self.role}"


class Comment(models.Model):
    """Comment Entity - Enable feedback and discussion on requests"""
    id = models.AutoField(primary_key=True)
    request = models.ForeignKey(Request, on_delete=models.CASCADE, related_name='comments')  # Associated request
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')  # Comment author
    content = models.TextField()  # Comment text
    parent_comment = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')  # For threaded replies
    created_at = models.DateTimeField(auto_now_add=True)  # Creation time
    modified_at = models.DateTimeField(auto_now=True)  # Last edit time
    is_resolved = models.BooleanField(default=False)  # Whether comment thread is closed

    def __str__(self):
        return f"Comment by {self.user.username} on {self.request.name}"


class Documentation(models.Model):
    """Documentation Entity - Store API documentation content"""
    id = models.AutoField(primary_key=True)
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name='documentations')  # Associated collection
    title = models.CharField(max_length=200)  # Documentation title
    content = models.TextField()  # Markdown documentation content
    order_index = models.IntegerField(default=0)  # Display ordering
    is_published = models.BooleanField(default=False)  # Whether publicly visible
    created_at = models.DateTimeField(auto_now_add=True)  # Creation time
    modified_at = models.DateTimeField(auto_now=True)  # Last update time
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documentations')  # Author reference

    def __str__(self):
        return self.title


class ApiVersion(models.Model):
    """API Version Entity - Track API versioning"""
    id = models.AutoField(primary_key=True)
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name='api_versions')  # Parent collection
    version_number = models.CharField(max_length=50)  # Semantic version string
    release_notes = models.TextField()  # Markdown release notes
    is_active = models.BooleanField(default=False)  # Whether version is current
    created_at = models.DateTimeField(auto_now_add=True)  # Release time
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_api_versions')  # User reference

    def __str__(self):
        return f"{self.collection.name} v{self.version_number}"


class MockServer(models.Model):
    """Mock Server Entity - Configure mock API server"""
    id = models.AutoField(primary_key=True)
    collection = models.ForeignKey(Collection, on_delete=models.CASCADE, related_name='mock_servers')  # Collection to mock
    name = models.CharField(max_length=100)  # Mock server name
    base_url = models.URLField(unique=True)  # Generated mock server URL
    is_active = models.BooleanField(default=False)  # Whether mock is running
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mock_servers')  # User reference
    created_at = models.DateTimeField(auto_now_add=True)  # Creation time
    request_count = models.IntegerField(default=0)  # Total requests served

    def __str__(self):
        return self.name


class MockRequestMatch(models.Model):
    """Mock Request Match Entity - Define mock response matching rules"""
    id = models.AutoField(primary_key=True)
    mock_server = models.ForeignKey(MockServer, on_delete=models.CASCADE, related_name='request_matches')  # Parent mock server
    request = models.ForeignKey(Request, on_delete=models.CASCADE, related_name='mock_matches')  # Request to mock
    MATCH_TYPE_CHOICES = [
        ('exact', 'exact'),
        ('regex', 'regex'),
        ('wildcard', 'wildcard'),
    ]
    match_type = models.CharField(max_length=20, choices=MATCH_TYPE_CHOICES, default='exact')  # Match method
    match_path = models.CharField(max_length=500)  # URL path pattern
    match_headers = models.JSONField(blank=True, null=True)  # JSON header matching rules
    match_body = models.JSONField(blank=True, null=True)  # Body matching rules
    response_status = models.IntegerField(default=200)  # Status code to return
    response_headers = models.JSONField()  # JSON headers to return
    response_body = models.TextField()  # Body content to return
    delay = models.IntegerField(default=0)  # Artificial delay in milliseconds
    is_active = models.BooleanField(default=True)  # Whether rule is enabled

    def __str__(self):
        return f"Mock for {self.request.name} on {self.mock_server.name}"


