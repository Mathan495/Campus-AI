from django.db import models

# Create your models here.
from django.contrib.auth.models import User


class StudentProfile(models.Model):

    DEPARTMENT_CHOICES = [
        ('CSE', 'Computer Science Engineering'),
        ('IT', 'Information Technology'),
        ('ECE', 'Electronics and Communication'),
        ('EEE', 'Electrical and Electronics'),
        ('MECH', 'Mechanical Engineering'),
        ('CIVIL', 'Civil Engineering'),
        ('OTHER', 'Other'),
    ]

    YEAR_CHOICES = [
        (1, 'First Year'),
        (2, 'Second Year'),
        (3, 'Third Year'),
        (4, 'Final Year'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='student_profile'
    )

    college_name = models.CharField(max_length=200)

    department = models.CharField(
        max_length=20,
        choices=DEPARTMENT_CHOICES
    )

    current_year = models.PositiveSmallIntegerField(
        choices=YEAR_CHOICES
    )

    parent_email = models.EmailField(
        blank=True,
        null=True
    )

    parent_phone = models.CharField(
        max_length=15,
        blank=True
    )

    parent_notifications_enabled = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username
