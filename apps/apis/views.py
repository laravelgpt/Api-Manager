from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
from django.db import models
from .models import Api, Collection, Folder, Request, RequestConfiguration, Environment, Variable, RequestHistory, ResponseExample, TestSuite, TestExecution, TestResult, Monitor, MonitorResult, Workspace, WorkspaceMember, Comment, Documentation, ApiVersion, MockServer, MockRequestMatch
from .serializers import ApiSerializer, CollectionSerializer, FolderSerializer, RequestSerializer, RequestConfigurationSerializer, CollectionWithRequestsSerializer, EnvironmentSerializer, VariableSerializer, RequestHistorySerializer, ResponseExampleSerializer, TestSuiteSerializer, TestExecutionSerializer, TestResultSerializer, MonitorSerializer, MonitorResultSerializer, WorkspaceSerializer, WorkspaceMemberSerializer, CommentSerializer, DocumentationSerializer, ApiVersionSerializer, MockServerSerializer, MockRequestMatchSerializer
from .services import test_api


class ApiViewSet(ModelViewSet):
    queryset = Api.objects.all()
    serializer_class = ApiSerializer
    
    @action(detail=True, methods=['post'])
    def test(self, request, pk=None):
        api = self.get_object()
        # Get custom parameters from request
        custom_headers = request.data.get('headers', None)
        custom_body = request.data.get('body', None)
        custom_params = request.data.get('params', None)
        
        result = test_api(api, custom_headers=custom_headers, custom_body=custom_body, custom_params=custom_params)
        return Response(result, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def test_external(self, request):
        """Test an external API endpoint without saving it to the database"""
        endpoint = request.data.get('endpoint')
        method = request.data.get('method', 'GET').upper()
        headers = request.data.get('headers', {})
        body = request.data.get('body', None)
        params = request.data.get('params', None)
        
        if not endpoint:
            return Response({'error': 'Endpoint is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Create a temporary API object for testing
        class TempApi:
            def __init__(self, endpoint, method):
                self.endpoint = endpoint
                self.method = method
                self.headers = None
                self.body = None
                self.name = f"Temporary {method} Request"
        
        temp_api = TempApi(endpoint, method)
        result = test_api(temp_api, custom_headers=headers, custom_body=body, custom_params=params)
        return Response(result, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def test_history(self, request):
        """Get recent API test history"""
        from apps.logs.models import ApiLog
        logs = ApiLog.objects.select_related('api').order_by('-created_at')[:50]  # Last 50 logs
        
        history = []
        for log in logs:
            history.append({
                'id': log.id,
                'api_name': log.api.name if log.api else 'External API',
                'method': log.request_method,
                'url': log.request_url,
                'status': log.status,
                'execution_time': log.execution_time,
                'is_success': log.is_success,
                'created_at': log.created_at,
                'error_message': log.error_message
            })
        
        return Response({'history': history})


class CollectionViewSet(ModelViewSet):
    queryset = Collection.objects.all()
    serializer_class = CollectionSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Collection.objects.filter(owner=user)
        return Collection.objects.none()
    
    @action(detail=True, methods=['get'])
    def with_requests(self, request, pk=None):
        collection = self.get_object()
        serializer = CollectionWithRequestsSerializer(collection)
        return Response(serializer.data)


class FolderViewSet(ModelViewSet):
    queryset = Folder.objects.all()
    serializer_class = FolderSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Folder.objects.filter(collection__owner=user)
        return Folder.objects.none()


class RequestViewSet(ModelViewSet):
    queryset = Request.objects.all()
    serializer_class = RequestSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Request.objects.filter(collection__owner=user)
        return Request.objects.none()
    
    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        request_obj = self.get_object()
        
        # Get environment from request if provided
        environment_id = request.data.get('environment_id')
        environment = None
        if environment_id:
            try:
                from .models import Environment
                environment = Environment.objects.get(id=environment_id, owner=request.user)
            except Environment.DoesNotExist:
                return Response({'error': 'Environment not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Execute the request with variables
        from .services import execute_request_with_variables
        result = execute_request_with_variables(
            request_obj,
            environment=environment,
            user=request.user
        )
        
        return Response(result, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def run_collection(self, request):
        """Execute all requests in a collection"""
        collection_id = request.data.get('collection_id')
        environment_id = request.data.get('environment_id')
        
        if not collection_id:
            return Response({'error': 'Collection ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            from .models import Collection, Environment
            collection = Collection.objects.get(id=collection_id, owner=request.user)
            
            environment = None
            if environment_id:
                environment = Environment.objects.get(id=environment_id, owner=request.user)
                
        except Collection.DoesNotExist:
            return Response({'error': 'Collection not found'}, status=status.HTTP_404_NOT_FOUND)
        except Environment.DoesNotExist:
            return Response({'error': 'Environment not found'}, status=status.HTTP_404_NOT_FOUND)
        
        # Get all requests in the collection
        requests = collection.requests.all().order_by('order_index')
        
        results = []
        for req in requests:
            from .services import execute_request_with_variables
            result = execute_request_with_variables(
                req,
                environment=environment,
                user=request.user
            )
            results.append({
                'request_id': req.id,
                'request_name': req.name,
                'result': result
            })
        
        return Response({'results': results}, status=status.HTTP_200_OK)


class RequestConfigurationViewSet(ModelViewSet):
    queryset = RequestConfiguration.objects.all()
    serializer_class = RequestConfigurationSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return RequestConfiguration.objects.filter(request__collection__owner=user)
        return RequestConfiguration.objects.none()


class EnvironmentViewSet(ModelViewSet):
    queryset = Environment.objects.all()
    serializer_class = EnvironmentSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Environment.objects.filter(owner=user)
        return Environment.objects.none()


class VariableViewSet(ModelViewSet):
    queryset = Variable.objects.all()
    serializer_class = VariableSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Variable.objects.filter(
                models.Q(owner=user) | 
                models.Q(scope='global')
            )
        return Variable.objects.filter(scope='global')


class RequestHistoryViewSet(ModelViewSet):
    queryset = RequestHistory.objects.all()
    serializer_class = RequestHistorySerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return RequestHistory.objects.filter(user=user)
        return RequestHistory.objects.none()
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        user = request.user
        if not user.is_authenticated:
            return Response([], status=status.HTTP_401_UNAUTHORIZED)
        
        recent_histories = RequestHistory.objects.filter(user=user).order_by('-execution_timestamp')[:50]
        serializer = self.get_serializer(recent_histories, many=True)
        return Response(serializer.data)


class ResponseExampleViewSet(ModelViewSet):
    queryset = ResponseExample.objects.all()
    serializer_class = ResponseExampleSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return ResponseExample.objects.filter(
                models.Q(created_by=user) | 
                models.Q(request__collection__owner=user)
            )
        return ResponseExample.objects.none()


class TestSuiteViewSet(ModelViewSet):
    queryset = TestSuite.objects.all()
    serializer_class = TestSuiteSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return TestSuite.objects.filter(owner=user)
        return TestSuite.objects.none()


class TestExecutionViewSet(ModelViewSet):
    queryset = TestExecution.objects.all()
    serializer_class = TestExecutionSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return TestExecution.objects.filter(
                models.Q(test_suite__owner=user) | 
                models.Q(test_suite__collection__owner=user)
            )
        return TestExecution.objects.none()


class TestResultViewSet(ModelViewSet):
    queryset = TestResult.objects.all()
    serializer_class = TestResultSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return TestResult.objects.filter(
                models.Q(test_execution__test_suite__owner=user) | 
                models.Q(test_execution__test_suite__collection__owner=user)
            )
        return TestResult.objects.none()


class MonitorViewSet(ModelViewSet):
    queryset = Monitor.objects.all()
    serializer_class = MonitorSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Monitor.objects.filter(owner=user)
        return Monitor.objects.none()


class MonitorResultViewSet(ModelViewSet):
    queryset = MonitorResult.objects.all()
    serializer_class = MonitorResultSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return MonitorResult.objects.filter(
                models.Q(monitor__owner=user) | 
                models.Q(monitor__collection__owner=user)
            )
        return MonitorResult.objects.none()


class WorkspaceViewSet(ModelViewSet):
    queryset = Workspace.objects.all()
    serializer_class = WorkspaceSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Workspace.objects.filter(
                models.Q(owner=user) | 
                models.Q(members__user=user)
            ).distinct()
        return Workspace.objects.none()


class WorkspaceMemberViewSet(ModelViewSet):
    queryset = WorkspaceMember.objects.all()
    serializer_class = WorkspaceMemberSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return WorkspaceMember.objects.filter(
                models.Q(user=user) | 
                models.Q(workspace__owner=user)
            )
        return WorkspaceMember.objects.none()


class CommentViewSet(ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Comment.objects.filter(
                models.Q(user=user) | 
                models.Q(request__collection__owner=user)
            )
        return Comment.objects.none()


class DocumentationViewSet(ModelViewSet):
    queryset = Documentation.objects.all()
    serializer_class = DocumentationSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return Documentation.objects.filter(
                models.Q(author=user) | 
                models.Q(collection__owner=user)
            ).distinct()
        return Documentation.objects.none()


class ApiVersionViewSet(ModelViewSet):
    queryset = ApiVersion.objects.all()
    serializer_class = ApiVersionSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return ApiVersion.objects.filter(
                models.Q(created_by=user) | 
                models.Q(collection__owner=user)
            ).distinct()
        return ApiVersion.objects.none()


class MockServerViewSet(ModelViewSet):
    queryset = MockServer.objects.all()
    serializer_class = MockServerSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return MockServer.objects.filter(
                models.Q(owner=user) | 
                models.Q(collection__owner=user)
            ).distinct()
        return MockServer.objects.none()


class MockRequestMatchViewSet(ModelViewSet):
    queryset = MockRequestMatch.objects.all()
    serializer_class = MockRequestMatchSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            return MockRequestMatch.objects.filter(
                models.Q(mock_server__owner=user) | 
                models.Q(request__collection__owner=user)
            ).distinct()
        return MockRequestMatch.objects.none()