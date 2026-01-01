from django.contrib import admin
from .models import ApiLog

@admin.register(ApiLog)
class ApiLogAdmin(admin.ModelAdmin):
    list_display = ['api', 'request_method', 'status', 'is_success', 'execution_time', 'created_at']
    list_filter = ['is_success', 'status', 'request_method', 'created_at']
    search_fields = ['api__name', 'response_body', 'request_url', 'error_message']
    readonly_fields = ['created_at']
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('api')