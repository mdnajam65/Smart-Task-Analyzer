"""
Views for the tasks application with advanced task analysis.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Task, TaskScore
from .serializers import TaskSerializer, TaskScoreSerializer, TaskAnalysisSerializer
from .scoring import TaskAnalyzer, calculate_task_scores


class TaskViewSet(viewsets.ModelViewSet):
    """ViewSet for Task model with analysis capabilities."""
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Return tasks for the current user."""
        return Task.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Create a task and calculate its score."""
        task = serializer.save(user=self.request.user)
        calculate_task_scores(task, strategy='smart-balance')
    
    def perform_update(self, serializer):
        """Update a task and recalculate its score."""
        task = serializer.save()
        calculate_task_scores(task, strategy='smart-balance')
    
    @action(detail=False, methods=['post'])
    def analyze(self, request):
        """
        Analyze a list of tasks and return them sorted by priority.
        
        Expected POST body:
        {
            "tasks": [
                {
                    "title": "Fix bug",
                    "due_date": "2025-11-30T18:00:00Z",
                    "estimated_hours": 3,
                    "importance": 8,
                    "description": "..."
                }
            ],
            "strategy": "smart-balance"  // optional
        }
        
        Returns:
        {
            "strategy": "smart-balance",
            "analyzed_tasks": [
                {
                    "task": {...},
                    "scores": {
                        "importance": 80,
                        "urgency": 75,
                        "effort": 40,
                        "dependency_boost": 0,
                        "overall": 65
                    },
                    "explanation": "⏰ Very urgent • ⭐ Very important • 🚀 Quick win",
                    "rank": 1
                }
            ]
        }
        """
        try:
            data = request.data
            strategy = data.get('strategy', 'smart-balance')
            tasks_data = data.get('tasks', [])
            
            if not tasks_data:
                return Response(
                    {'error': 'No tasks provided'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validate strategy
            valid_strategies = ['smart-balance', 'fastest-wins', 'high-impact', 'deadline-driven']
            if strategy not in valid_strategies:
                return Response(
                    {'error': f'Invalid strategy. Must be one of: {", ".join(valid_strategies)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Create Task objects from data
            task_objects = []
            errors = []
            
            for idx, task_data in enumerate(tasks_data):
                try:
                    # Validate required fields
                    if not task_data.get('title'):
                        errors.append(f"Task {idx + 1}: Missing 'title' field")
                        continue
                    
                    # Create temporary task object for analysis
                    task_kwargs = {
                        'title': task_data.get('title'),
                        'description': task_data.get('description', ''),
                        'due_date': task_data.get('due_date'),
                        'estimated_hours': task_data.get('estimated_hours'),
                        'importance': task_data.get('importance', 5),
                        'status': task_data.get('status', 'pending'),
                    }
                    # Only attach a user if the requester is authenticated
                    if hasattr(request, 'user') and getattr(request.user, 'is_authenticated', False):
                        task_kwargs['user'] = request.user

                    task = Task(**task_kwargs)
                    task_objects.append((task, task_data))
                except Exception as e:
                    errors.append(f"Task {idx + 1}: {str(e)}")
            
            if not task_objects:
                return Response(
                    {'errors': errors},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Analyze tasks
            analyzer = TaskAnalyzer(strategy=strategy)
            analyzed = analyzer.analyze_tasks([t[0] for t in task_objects])
            
            # Format response
            response_data = []
            for rank, item in enumerate(analyzed, 1):
                response_data.append({
                    'rank': rank,
                    'task': {
                        'title': item['task'].title,
                        'description': item['task'].description,
                        'due_date': item['task'].due_date,
                        'estimated_hours': item['task'].estimated_hours,
                        'importance': item['task'].importance,
                        'status': item['task'].status
                    },
                    'scores': item['scores'],
                    'explanation': item['explanation'],
                    'has_circular_dependency': item['has_circular_dependency'],
                    'circular_path': item['circular_path']
                })
            
            return Response({
                'strategy': strategy,
                'total_tasks': len(task_objects),
                'analyzed_tasks': response_data,
                'errors': errors if errors else None
            })
        
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=False, methods=['get'])
    def suggest(self, request):
        """
        Get the top 3 tasks the user should work on today.
        
        Query parameters:
        - limit: Number of suggestions (default: 3)
        - strategy: Sorting strategy (default: smart-balance)
        
        Returns:
        {
            "suggestions": [
                {
                    "rank": 1,
                    "task": {...},
                    "scores": {...},
                    "explanation": "...",
                    "why_recommended": "This task is..."
                }
            ]
        }
        """
        try:
            limit = int(request.query_params.get('limit', 3))
            strategy = request.query_params.get('strategy', 'smart-balance')
            
            # Validate strategy
            valid_strategies = ['smart-balance', 'fastest-wins', 'high-impact', 'deadline-driven']
            if strategy not in valid_strategies:
                return Response(
                    {'error': f'Invalid strategy. Must be one of: {", ".join(valid_strategies)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Get user's tasks
            tasks = self.get_queryset()
            
            if not tasks.exists():
                return Response({
                    'strategy': strategy,
                    'suggestions': [],
                    'message': 'No tasks found. Create some tasks to get suggestions!'
                })
            
            # Analyze and get suggestions
            analyzer = TaskAnalyzer(strategy=strategy)
            suggestions = analyzer.get_top_suggestions(tasks, limit=limit)
            
            # Format response
            response_data = []
            why_reasons = {
                'smart-balance': 'This task balances urgency, importance, and effort.',
                'fastest-wins': 'This task is quick to complete and builds momentum.',
                'high-impact': 'This task has high importance and significant value.',
                'deadline-driven': 'This task has an upcoming deadline that needs attention.'
            }
            
            for rank, item in enumerate(suggestions, 1):
                response_data.append({
                    'rank': rank,
                    'task': TaskSerializer(item['task']).data,
                    'scores': item['scores'],
                    'explanation': item['explanation'],
                    'why_recommended': why_reasons.get(strategy, 'Top priority for you today.')
                })
            
            return Response({
                'strategy': strategy,
                'total_tasks': tasks.count(),
                'suggestions': response_data
            })
        
        except ValueError:
            return Response(
                {'error': 'Invalid limit parameter. Must be an integer.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'])
    def calculate_score(self, request, pk=None):
        """Manually calculate task score."""
        task = self.get_object()
        strategy = request.data.get('strategy', 'smart-balance')
        calculate_task_scores(task, strategy=strategy)
        serializer = self.get_serializer(task)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get task statistics for current user."""
        tasks = self.get_queryset()
        stats = {
            'total_tasks': tasks.count(),
            'pending': tasks.filter(status='pending').count(),
            'in_progress': tasks.filter(status='in_progress').count(),
            'completed': tasks.filter(status='completed').count(),
            'cancelled': tasks.filter(status='cancelled').count(),
            'total_estimated_hours': sum(
                [t.estimated_hours or 0 for t in tasks]
            ),
            'total_actual_hours': sum(
                [t.actual_hours or 0 for t in tasks]
            ),
            'average_importance': round(
                sum([t.importance or 0 for t in tasks]) / max(tasks.count(), 1), 2
            ) if tasks.count() > 0 else 0,
            'high_priority_tasks': tasks.filter(priority='high').count(),
        }
        return Response(stats)

