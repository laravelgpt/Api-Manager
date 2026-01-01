from django.db import models

class ApiLog(models.Model):
    api = models.ForeignKey('apis.Api', on_delete=models.CASCADE)
    request_method = models.CharField(max_length=10, default='GET')
    request_url = models.URLField(default='')
    request_headers = models.JSONField(blank=True, null=True)
    request_body = models.TextField(blank=True, null=True)
    request_params = models.JSONField(blank=True, null=True)
    status = models.IntegerField()
    response_headers = models.JSONField(blank=True, null=True)
    response_body = models.TextField()
    execution_time = models.FloatField(null=True, blank=True)  # in seconds
    error_message = models.TextField(blank=True, null=True)
    is_success = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        status_text = "Success" if self.is_success else "Failed"
        return f"{self.api.name} - {self.request_method} - {self.status} - {status_text}"

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'API Log'
        verbose_name_plural = 'API Logs'