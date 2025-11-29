"""
Task scoring and analysis module with advanced prioritization algorithms.
"""
from django.utils import timezone
from datetime import timedelta, datetime
from .models import Task, TaskScore


class TaskAnalyzer:
    """Advanced task analyzer with multiple scoring algorithms."""
    
    def __init__(self, strategy='smart-balance'):
        """
        Initialize analyzer with a strategy.
        
        Strategies:
        - smart-balance: Balance all factors (default)
        - fastest-wins: Prioritize low-effort tasks
        - high-impact: Prioritize importance over everything
        - deadline-driven: Prioritize urgency
        """
        self.strategy = strategy
        self.weights = {
            'smart-balance': {'importance': 0.4, 'urgency': 0.4, 'effort': 0.2},
            'fastest-wins': {'importance': 0.2, 'urgency': 0.2, 'effort': 0.6},
            'high-impact': {'importance': 0.7, 'urgency': 0.15, 'effort': 0.15},
            'deadline-driven': {'importance': 0.2, 'urgency': 0.7, 'effort': 0.1}
        }
    
    def calculate_urgency_score(self, due_date, completed=False):
        """
        Calculate urgency score (0-100) based on due date.
        
        Handles:
        - Past-due tasks (100)
        - Due today (90)
        - Due within 24 hours (90)
        - Due within 3 days (75)
        - Due within 7 days (50)
        - Due within 14 days (30)
        - Due later or no date (10)
        """
        if completed:
            return 0
        
        if not due_date:
            return 10
        
        # Handle string ISO format dates
        if isinstance(due_date, str):
            try:
                due_date = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
            except (ValueError, AttributeError):
                return 10
        
        now = timezone.now()
        time_until_due = due_date - now
        hours_until_due = time_until_due.total_seconds() / 3600
        
        if hours_until_due < 0:  # Past due
            # Escalate score based on how overdue
            days_overdue = abs(hours_until_due) / 24
            return min(100, 100 + (days_overdue * 5))
        elif hours_until_due < 24:  # Due today/tomorrow
            return 90
        elif hours_until_due < 72:  # Due within 3 days
            return 75
        elif hours_until_due < 168:  # Due within 7 days
            return 50
        elif hours_until_due < 336:  # Due within 14 days
            return 30
        else:  # Due later
            return 10
    
    def calculate_effort_score(self, estimated_hours):
        """
        Calculate effort score (0-100).
        Lower hours = higher effort score (quick wins).
        
        - 0.5 hours: 95
        - 1 hour: 90
        - 2 hours: 80
        - 4 hours: 60
        - 8 hours: 20
        - 16+ hours: 0
        """
        if not estimated_hours or estimated_hours <= 0:
            return 50  # Default medium effort
        
        # Formula: 100 - (hours * 5), capped at 0-100
        score = max(0, min(100, 100 - (estimated_hours * 5)))
        return score
    
    def calculate_importance_score(self, importance_rating):
        """
        Convert importance rating (1-10) to score (0-100).
        """
        if not importance_rating:
            return 50
        
        # Ensure rating is between 1-10
        rating = max(1, min(10, int(importance_rating)))
        return rating * 10
    
    def calculate_dependency_boost(self, task_obj):
        """
        Calculate boost based on how many tasks depend on this one.
        Tasks that block others should rank higher.
        
        Returns: 0-20 boost points
        """
        if not task_obj or not task_obj.id:
            return 0
        
        try:
            dependents_count = task_obj.dependents.filter(
                status__in=['pending', 'in_progress']
            ).count()
        except Exception:
            # Unsaved task or M2M not available
            return 0
        
        # Boost: 5 points per dependent task
        return min(20, dependents_count * 5)
    
    def detect_circular_dependencies(self, task_obj, visited=None):
        """
        Detect circular dependencies using DFS.
        
        Returns: list of task IDs in circular dependency, or empty list
        """
        # Skip for unsaved tasks (no ID yet)
        if not task_obj.id:
            return []
        
        if visited is None:
            visited = set()
        
        if task_obj.id in visited:
            return [task_obj.id]  # Found a cycle
        
        visited.add(task_obj.id)
        
        try:
            for dependency in task_obj.dependencies.all():
                cycle = self.detect_circular_dependencies(dependency, visited.copy())
                if cycle:
                    return cycle + [task_obj.id]
        except Exception:
            # M2M not available for unsaved objects, just skip
            pass
        
        return []
    
    def calculate_task_score(self, task_obj):
        """
        Calculate overall priority score for a task.
        
        Returns: dict with detailed scoring breakdown
        """
        completed = task_obj.status == 'completed'
        
        # Calculate component scores
        urgency = self.calculate_urgency_score(task_obj.due_date, completed)
        effort = self.calculate_effort_score(task_obj.estimated_hours)
        importance = self.calculate_importance_score(task_obj.importance)
        
        # Get weights for current strategy
        weights = self.weights.get(self.strategy, self.weights['smart-balance'])
        
        # Base score from weighted factors
        base_score = (
            importance * weights['importance'] +
            urgency * weights['urgency'] +
            effort * weights['effort']
        )
        
        # Apply dependency boost
        dep_boost = self.calculate_dependency_boost(task_obj)
        final_score = base_score + dep_boost
        
        # Cap at 100
        final_score = min(100, max(0, final_score))
        
        return {
            'importance': importance,
            'urgency': urgency,
            'effort': effort,
            'dependency_boost': dep_boost,
            'overall': final_score,
            'completed': completed
        }
    
    def generate_explanation(self, task_obj, scores):
        """
        Generate a human-readable explanation for the score.
        """
        if scores['completed']:
            return "Task is completed."
        
        factors = []
        
        # Urgency explanation
        if scores['urgency'] >= 90:
            factors.append("⏰ Very urgent (due soon or overdue)")
        elif scores['urgency'] >= 50:
            factors.append("📅 Moderately urgent")
        else:
            factors.append("📋 Not urgent")
        
        # Importance explanation
        if scores['importance'] >= 70:
            factors.append("⭐ Very important")
        elif scores['importance'] >= 40:
            factors.append("💡 Moderately important")
        else:
            factors.append("📌 Low importance")
        
        # Effort explanation
        if scores['effort'] >= 80:
            factors.append("🚀 Quick win (low effort)")
        elif scores['effort'] >= 50:
            factors.append("⚙️ Medium effort")
        else:
            factors.append("🏋️ High effort required")
        
        # Dependency explanation
        if scores['dependency_boost'] > 0:
            dependents = task_obj.dependents.filter(status__in=['pending', 'in_progress']).count()
            factors.append(f"🔗 Blocks {dependents} other task(s)")
        
        return " • ".join(factors)
    
    def analyze_tasks(self, task_list):
        """
        Analyze a list of tasks and return them sorted by priority.
        
        Args:
            task_list: List of Task objects or dict representations
        
        Returns:
            List of tasks with scores, sorted by priority (highest first)
        """
        analyzed = []
        
        for task in task_list:
            # Handle both Task objects and dicts
            if isinstance(task, Task):
                task_obj = task
            else:
                task_obj = task
            
            # Calculate scores
            scores = self.calculate_task_score(task_obj)
            explanation = self.generate_explanation(task_obj, scores)
            
            # Check for circular dependencies
            circular = self.detect_circular_dependencies(task_obj)
            
            analyzed.append({
                'task': task_obj,
                'scores': scores,
                'explanation': explanation,
                'has_circular_dependency': len(circular) > 0,
                'circular_path': circular if circular else None
            })
        
        # Sort by overall score (highest first)
        analyzed.sort(key=lambda x: x['scores']['overall'], reverse=True)
        
        return analyzed
    
    def get_top_suggestions(self, task_list, limit=3):
        """
        Get the top N tasks user should work on today.
        
        Filters out:
        - Completed tasks
        - Cancelled tasks
        - Tasks with circular dependencies
        
        Returns:
            List of top task recommendations with explanations
        """
        # Analyze all tasks
        analyzed = self.analyze_tasks(task_list)
        
        # Filter for actionable tasks
        actionable = [
            item for item in analyzed
            if not item['task'].status in ['completed', 'cancelled']
            and not item['has_circular_dependency']
        ]
        
        # Return top N
        return actionable[:limit]


def calculate_task_scores(task, strategy='smart-balance'):
    """
    Convenience function to calculate and save scores for a single task.
    """
    analyzer = TaskAnalyzer(strategy=strategy)
    scores = analyzer.calculate_task_score(task)
    explanation = analyzer.generate_explanation(task, scores)
    
    # Save to database
    score_obj, _ = TaskScore.objects.get_or_create(task=task)
    score_obj.complexity_score = scores['importance']
    score_obj.urgency_score = scores['urgency']
    score_obj.effort_score = scores['effort']
    score_obj.overall_score = scores['overall']
    score_obj.save()
    
    return score_obj

