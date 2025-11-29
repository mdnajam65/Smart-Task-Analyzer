"""
Utility functions for the tasks application.
"""
from django.utils import timezone
from datetime import timedelta
from .models import Task


def get_overdue_tasks(user):
    """Get all overdue tasks for a user."""
    now = timezone.now()
    return Task.objects.filter(
        user=user,
        due_date__lt=now,
        status__in=['pending', 'in_progress']
    )


def get_high_priority_tasks(user, limit=10):
    """Get high priority tasks for a user."""
    return Task.objects.filter(
        user=user,
        priority='high',
        status__in=['pending', 'in_progress']
    )[:limit]


def get_tasks_due_soon(user, days=7):
    """Get tasks due within specified days."""
    now = timezone.now()
    future = now + timedelta(days=days)
    return Task.objects.filter(
        user=user,
        due_date__gte=now,
        due_date__lte=future,
        status__in=['pending', 'in_progress']
    )


def calculate_total_hours(tasks):
    """Calculate total estimated and actual hours for tasks."""
    total_estimated = sum(
        [t.estimated_hours or 0 for t in tasks]
    )
    total_actual = sum(
        [t.actual_hours or 0 for t in tasks]
    )
    return total_estimated, total_actual
