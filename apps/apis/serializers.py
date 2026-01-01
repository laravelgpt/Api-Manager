from rest_framework import serializers
from .models import Api, Collection, Folder, Request, RequestConfiguration, Environment, Variable, RequestHistory, ResponseExample, TestSuite, TestExecution, TestResult, Monitor, MonitorResult, Workspace, WorkspaceMember, Comment, Documentation, ApiVersion, MockServer, MockRequestMatch

class ApiSerializer(serializers.ModelSerializer):
    class Meta:
        model = Api
        fields = '__all__'

class CollectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Collection
        fields = '__all__'
        read_only_fields = ('owner', 'created_at', 'modified_at')

    def create(self, validated_data):
        # Ensure owner is set to current user
        user = self.context['request'].user if self.context.get('request') else None
        if user:
            validated_data['owner'] = user
        return super().create(validated_data)

class FolderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Folder
        fields = '__all__'
        read_only_fields = ('created_at', 'modified_at')

class RequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Request
        fields = '__all__'
        read_only_fields = ('created_at', 'modified_at')

class RequestConfigurationSerializer(serializers.ModelSerializer):
    class Meta:
        model = RequestConfiguration
        fields = '__all__'

class CollectionWithRequestsSerializer(serializers.ModelSerializer):
    requests = RequestSerializer(many=True, read_only=True)
    folders = FolderSerializer(many=True, read_only=True)
    
    class Meta:
        model = Collection
        fields = '__all__'
        read_only_fields = ('owner', 'created_at', 'modified_at')

class EnvironmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Environment
        fields = '__all__'
        read_only_fields = ('owner', 'created_at', 'modified_at')

    def create(self, validated_data):
        # Ensure owner is set to current user
        user = self.context['request'].user if self.context.get('request') else None
        if user:
            validated_data['owner'] = user
        return super().create(validated_data)

class VariableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Variable
        fields = '__all__'
        read_only_fields = ('created_at', 'modified_at')

class RequestHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = RequestHistory
        fields = '__all__'
        read_only_fields = ('user', 'execution_timestamp')

class ResponseExampleSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResponseExample
        fields = '__all__'
        read_only_fields = ('created_at', 'created_by')

class TestSuiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestSuite
        fields = '__all__'
        read_only_fields = ('owner', 'created_at', 'modified_at')

    def create(self, validated_data):
        # Ensure owner is set to current user
        user = self.context['request'].user if self.context.get('request') else None
        if user:
            validated_data['owner'] = user
        return super().create(validated_data)

class TestExecutionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestExecution
        fields = '__all__'
        read_only_fields = ('started_at', 'completed_at')

class TestResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestResult
        fields = '__all__'
        read_only_fields = ()

class MonitorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Monitor
        fields = '__all__'
        read_only_fields = ('owner', 'created_at', 'modified_at', 'last_run', 'next_run')

    def create(self, validated_data):
        # Ensure owner is set to current user
        user = self.context['request'].user if self.context.get('request') else None
        if user:
            validated_data['owner'] = user
        return super().create(validated_data)

class MonitorResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = MonitorResult
        fields = '__all__'
        read_only_fields = ('execution_timestamp',)

class WorkspaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workspace
        fields = '__all__'
        read_only_fields = ('owner', 'created_at', 'modified_at')

    def create(self, validated_data):
        # Ensure owner is set to current user
        user = self.context['request'].user if self.context.get('request') else None
        if user:
            validated_data['owner'] = user
        return super().create(validated_data)

class WorkspaceMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkspaceMember
        fields = '__all__'
        read_only_fields = ('joined_at',)

class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = '__all__'
        read_only_fields = ('user', 'created_at', 'modified_at')

class DocumentationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Documentation
        fields = '__all__'
        read_only_fields = ('author', 'created_at', 'modified_at')

    def create(self, validated_data):
        # Ensure author is set to current user
        user = self.context['request'].user if self.context.get('request') else None
        if user:
            validated_data['author'] = user
        return super().create(validated_data)

class ApiVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApiVersion
        fields = '__all__'
        read_only_fields = ('created_at', 'created_by')

    def create(self, validated_data):
        # Ensure created_by is set to current user
        user = self.context['request'].user if self.context.get('request') else None
        if user:
            validated_data['created_by'] = user
        return super().create(validated_data)

class MockServerSerializer(serializers.ModelSerializer):
    class Meta:
        model = MockServer
        fields = '__all__'
        read_only_fields = ('owner', 'created_at', 'request_count')

    def create(self, validated_data):
        # Ensure owner is set to current user
        user = self.context['request'].user if self.context.get('request') else None
        if user:
            validated_data['owner'] = user
        return super().create(validated_data)

class MockRequestMatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = MockRequestMatch
        fields = '__all__'
        read_only_fields = ()