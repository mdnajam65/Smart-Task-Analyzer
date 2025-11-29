"""
Models for the tasks application.
"""
from django.db import models
from django.contrib.auth.models import User


class Task(models.Model):
    """Model to represent a task."""
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='medium'
    )
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='pending'
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    due_date = models.DateTimeField(null=True, blank=True)
    estimated_hours = models.FloatField(null=True, blank=True)
    actual_hours = models.FloatField(null=True, blank=True)
    importance = models.IntegerField(default=5, help_text="Importance rating 1-10")
    dependencies = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='dependents')
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class TaskScore(models.Model):
    """Model to store task analysis scores."""
    task = models.OneToOneField(Task, on_delete=models.CASCADE, related_name='score')
    complexity_score = models.FloatField(default=0.0)
    urgency_score = models.FloatField(default=0.0)
    effort_score = models.FloatField(default=0.0)
    overall_score = models.FloatField(default=0.0)
    calculated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Score for {self.task.title}"
