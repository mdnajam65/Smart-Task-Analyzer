"""
Serializers for the tasks application.
"""
from rest_framework import serializers
from .models import Task, TaskScore


class TaskScoreSerializer(serializers.ModelSerializer):
    """Serializer for TaskScore model."""
    class Meta:
        model = TaskScore
        fields = [
            'id',
            'task',
            'strategy',
            'urgency_score',
            'importance_score',
            'effort_score',
            'dependency_boost',
            'overall_score',
            'explanation',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TaskSerializer(serializers.ModelSerializer):
    """Serializer for Task model."""
    score = TaskScoreSerializer(source='taskscore_set', many=True, read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id',
            'title',
            'description',
            'priority',
            'status',
            'importance',
            'due_date',
            'estimated_hours',
            'actual_hours',
            'dependencies',
            'score',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_importance(self, value):
        """Validate importance is between 1 and 10."""
        if value is not None and (value < 1 or value > 10):
            raise serializers.ValidationError(
                "Importance must be between 1 and 10."
            )
        return value
    
    def validate_estimated_hours(self, value):
        """Validate estimated hours is positive."""
        if value is not None and value < 0:
            raise serializers.ValidationError(
                "Estimated hours must be a positive number."
            )
        return value
    
    def validate_priority(self, value):
        """Validate priority is one of allowed choices."""
        if value not in ['low', 'medium', 'high']:
            raise serializers.ValidationError(
                "Priority must be 'low', 'medium', or 'high'."
            )
        return value


class TaskAnalysisSerializer(serializers.Serializer):
    """Serializer for task analysis request/response."""
    tasks = TaskSerializer(many=True)
    strategy = serializers.ChoiceField(
        choices=['smart-balance', 'fastest-wins', 'high-impact', 'deadline-driven'],
        default='smart-balance'
    )
    
    def validate_tasks(self, value):
        """Validate that tasks list is not empty."""
        if not value:
            raise serializers.ValidationError(
                "At least one task is required for analysis."
            )
        return value
