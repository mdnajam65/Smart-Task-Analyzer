"""
Tests for the tasks application.
"""
from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from .models import Task, TaskScore
from .scoring import calculate_task_scores


class TaskModelTest(TestCase):
    """Test cases for Task model."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_create_task(self):
        """Test creating a task."""
        task = Task.objects.create(
            title='Test Task',
            description='Test Description',
            user=self.user,
            priority='high'
        )
        self.assertEqual(task.title, 'Test Task')
        self.assertEqual(task.status, 'pending')
    
    def test_task_string_representation(self):
        """Test task string representation."""
        task = Task.objects.create(
            title='Test Task',
            user=self.user
        )
        self.assertEqual(str(task), 'Test Task')


class TaskScoreTest(TestCase):
    """Test cases for task scoring."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_calculate_score(self):
        """Test score calculation."""
        task = Task.objects.create(
            title='Test Task',
            description='A' * 200,
            user=self.user,
            priority='high',
            estimated_hours=5,
            due_date=timezone.now() + timedelta(days=2)
        )
        
        score = calculate_task_scores(task)
        
        self.assertIsNotNone(score)
        self.assertGreater(score.overall_score, 0)
        self.assertLessEqual(score.overall_score, 100)
