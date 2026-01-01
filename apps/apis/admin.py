from django.contrib import admin
from .models import Api, Collection, Folder, Request, RequestConfiguration, Environment, Variable, RequestHistory, ResponseExample, TestSuite, TestExecution, TestResult, Monitor, MonitorResult, Workspace, WorkspaceMember, Comment, Documentation, ApiVersion, MockServer, MockRequestMatch

@admin.register(Api)
class ApiAdmin(admin.ModelAdmin):
    list_display = ['name', 'endpoint', 'method', 'created_at']
    list_filter = ['method', 'created_at']
    search_fields = ['name', 'endpoint']
    readonly_fields = ['created_at']

@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner', 'visibility', 'created_at']
    list_filter = ['visibility', 'created_at']
    search_fields = ['name', 'owner__username']
    readonly_fields = ['created_at', 'modified_at']

@admin.register(Folder)
class FolderAdmin(admin.ModelAdmin):
    list_display = ['name', 'collection', 'parent_folder']
    list_filter = ['collection']
    search_fields = ['name', 'collection__name']

@admin.register(Request)
class RequestAdmin(admin.ModelAdmin):
    list_display = ['name', 'method', 'collection', 'folder', 'created_at']
    list_filter = ['method', 'collection', 'folder', 'created_at']
    search_fields = ['name', 'url', 'collection__name']
    readonly_fields = ['created_at', 'modified_at']

@admin.register(RequestConfiguration)
class RequestConfigurationAdmin(admin.ModelAdmin):
    list_display = ['request', 'body_type', 'auth_type']
    list_filter = ['body_type', 'auth_type']
    search_fields = ['request__name']

@admin.register(Environment)
class EnvironmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'owner__username']
    readonly_fields = ['created_at', 'modified_at']

@admin.register(Variable)
class VariableAdmin(admin.ModelAdmin):
    list_display = ['key', 'value', 'scope', 'variable_type', 'is_enabled']
    list_filter = ['scope', 'variable_type', 'is_enabled']
    search_fields = ['key', 'value']
    readonly_fields = ['created_at', 'modified_at']

@admin.register(RequestHistory)
class RequestHistoryAdmin(admin.ModelAdmin):
    list_display = ['request', 'user', 'status_code', 'execution_time', 'execution_timestamp']
    list_filter = ['status_code', 'is_success', 'execution_timestamp']
    search_fields = ['request__name', 'user__username']
    readonly_fields = ['execution_timestamp']

@admin.register(ResponseExample)
class ResponseExampleAdmin(admin.ModelAdmin):
    list_display = ['name', 'request', 'status_code', 'created_at']
    list_filter = ['status_code', 'created_at']
    search_fields = ['name', 'request__name']
    readonly_fields = ['created_at']

@admin.register(TestSuite)
class TestSuiteAdmin(admin.ModelAdmin):
    list_display = ['name', 'collection', 'owner', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'collection__name', 'owner__username']
    readonly_fields = ['created_at', 'modified_at']

@admin.register(TestExecution)
class TestExecutionAdmin(admin.ModelAdmin):
    list_display = ['test_suite', 'status', 'total_requests', 'started_at']
    list_filter = ['status', 'started_at']
    search_fields = ['test_suite__name']
    readonly_fields = ['started_at', 'completed_at']

@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display = ['request', 'test_execution', 'status_code', 'execution_time']
    list_filter = ['status_code']
    search_fields = ['request__name', 'test_execution__test_suite__name']

@admin.register(Monitor)
class MonitorAdmin(admin.ModelAdmin):
    list_display = ['name', 'collection', 'is_active', 'owner', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'collection__name', 'owner__username']
    readonly_fields = ['created_at', 'modified_at', 'last_run', 'next_run']

@admin.register(MonitorResult)
class MonitorResultAdmin(admin.ModelAdmin):
    list_display = ['monitor', 'status', 'total_requests', 'execution_timestamp']
    list_filter = ['status', 'execution_timestamp']
    search_fields = ['monitor__name']
    readonly_fields = ['execution_timestamp']

@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = ['name', 'type', 'owner', 'created_at']
    list_filter = ['type', 'created_at']
    search_fields = ['name', 'owner__username']
    readonly_fields = ['created_at', 'modified_at']

@admin.register(WorkspaceMember)
class WorkspaceMemberAdmin(admin.ModelAdmin):
    list_display = ['workspace', 'user', 'role', 'joined_at']
    list_filter = ['role', 'joined_at']
    search_fields = ['workspace__name', 'user__username']
    readonly_fields = ['joined_at']

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['request', 'user', 'content', 'is_resolved', 'created_at']
    list_filter = ['is_resolved', 'created_at']
    search_fields = ['content', 'request__name', 'user__username']
    readonly_fields = ['created_at', 'modified_at']

@admin.register(Documentation)
class DocumentationAdmin(admin.ModelAdmin):
    list_display = ['title', 'collection', 'is_published', 'created_at']
    list_filter = ['is_published', 'created_at']
    search_fields = ['title', 'collection__name']
    readonly_fields = ['created_at', 'modified_at']

@admin.register(ApiVersion)
class ApiVersionAdmin(admin.ModelAdmin):
    list_display = ['collection', 'version_number', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['version_number', 'collection__name']
    readonly_fields = ['created_at']

@admin.register(MockServer)
class MockServerAdmin(admin.ModelAdmin):
    list_display = ['name', 'collection', 'is_active', 'base_url', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'base_url', 'collection__name']
    readonly_fields = ['created_at', 'request_count']

@admin.register(MockRequestMatch)
class MockRequestMatchAdmin(admin.ModelAdmin):
    list_display = ['request', 'mock_server', 'match_path', 'response_status', 'is_active']
    list_filter = ['response_status', 'is_active', 'match_type']
    search_fields = ['request__name', 'mock_server__name', 'match_path']