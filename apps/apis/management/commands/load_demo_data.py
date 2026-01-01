from django.core.management.base import BaseCommand
from apps.apis.models import Api
from apps.logs.models import ApiLog

class Command(BaseCommand):
    help = 'Load demo data for API Manager'

    def handle(self, *args, **options):
        self.stdout.write('Loading demo data...')
        
        # Clear existing data
        Api.objects.all().delete()
        ApiLog.objects.all().delete()
        
        # Create sample APIs for testing
        sample_apis = [
            {
                'name': 'JSONPlaceholder GET',
                'endpoint': 'https://jsonplaceholder.typicode.com/posts/1',
                'method': 'GET',
                'headers': {},
                'body': None
            },
            {
                'name': 'JSONPlaceholder POST',
                'endpoint': 'https://jsonplaceholder.typicode.com/posts',
                'method': 'POST',
                'headers': {'Content-Type': 'application/json'},
                'body': {
                    'title': 'Test Post',
                    'body': 'This is a test post',
                    'userId': 1
                }
            },
            {
                'name': 'HTTPBin GET',
                'endpoint': 'https://httpbin.org/get',
                'method': 'GET',
                'headers': {},
                'body': None
            },
            {
                'name': 'HTTPBin POST',
                'endpoint': 'https://httpbin.org/post',
                'method': 'POST',
                'headers': {'Content-Type': 'application/json'},
                'body': {
                    'message': 'Hello from API Manager',
                    'timestamp': '2026-01-01T00:00:00Z'
                }
            },
            {
                'name': 'HTTPBin Headers Test',
                'endpoint': 'https://httpbin.org/headers',
                'method': 'GET',
                'headers': {
                    'Authorization': 'Bearer test-token-123',
                    'X-Custom-Header': 'Custom Value'
                },
                'body': None
            }
        ]
        
        for api_data in sample_apis:
            Api.objects.create(
                name=api_data['name'],
                endpoint=api_data['endpoint'],
                method=api_data['method'],
                headers=api_data['headers'],
                body=api_data['body']
            )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully loaded {len(sample_apis)} sample APIs')
        )
        
        # Create some sample logs to demonstrate the logging system
        from django.utils import timezone
        import random
        
        apis = Api.objects.all()
        methods = ['GET', 'POST', 'PUT', 'DELETE', 'PATCH']
        status_codes = [200, 201, 400, 401, 404, 500]
        
        for i in range(20):  # Create 20 sample logs
            api = random.choice(apis)
            status = random.choice(status_codes)
            is_success = 200 <= status < 300
            
            ApiLog.objects.create(
                api=api,
                request_method=api.method,
                request_url=api.endpoint,
                request_headers=api.headers,
                request_body=str(api.body) if api.body else None,
                request_params=None,
                status=status,
                response_headers={'Content-Type': 'application/json'},
                response_body='{"message": "Sample response"}',
                execution_time=random.uniform(0.1, 2.0),
                is_success=is_success,
                error_message=None if is_success else 'Sample error message',
                created_at=timezone.now()
            )
        
        self.stdout.write(
            self.style.SUCCESS('Successfully created sample logs')
        )
        
        self.stdout.write(
            self.style.SUCCESS('Demo data loaded successfully!')
        )