from rest_framework.routers import DefaultRouter
from .views import ApiViewSet, CollectionViewSet, FolderViewSet, RequestViewSet, RequestConfigurationViewSet, EnvironmentViewSet, VariableViewSet, RequestHistoryViewSet, ResponseExampleViewSet, TestSuiteViewSet, TestExecutionViewSet, TestResultViewSet, MonitorViewSet, MonitorResultViewSet, WorkspaceViewSet, WorkspaceMemberViewSet, CommentViewSet, DocumentationViewSet, ApiVersionViewSet, MockServerViewSet, MockRequestMatchViewSet

router = DefaultRouter()
router.register('apis', ApiViewSet)
router.register('collections', CollectionViewSet)
router.register('folders', FolderViewSet)
router.register('requests', RequestViewSet)
router.register('request-configurations', RequestConfigurationViewSet)
router.register('environments', EnvironmentViewSet)
router.register('variables', VariableViewSet)
router.register('request-histories', RequestHistoryViewSet)
router.register('response-examples', ResponseExampleViewSet)
router.register('test-suites', TestSuiteViewSet)
router.register('test-executions', TestExecutionViewSet)
router.register('test-results', TestResultViewSet)
router.register('monitors', MonitorViewSet)
router.register('monitor-results', MonitorResultViewSet)
router.register('workspaces', WorkspaceViewSet)
router.register('workspace-members', WorkspaceMemberViewSet)
router.register('comments', CommentViewSet)
router.register('documentations', DocumentationViewSet)
router.register('api-versions', ApiVersionViewSet)
router.register('mock-servers', MockServerViewSet)
router.register('mock-request-matches', MockRequestMatchViewSet)

urlpatterns = router.urls