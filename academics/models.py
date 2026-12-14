from django.db import models

# Create your models here.

from django.contrib.auth.models import User


class SemesterRecord(models.Model):

    SEMESTER_CHOICES = [
        (1, 'Semester 1'),
        (2, 'Semester 2'),
        (3, 'Semester 3'),
        (4, 'Semester 4'),
        (5, 'Semester 5'),
        (6, 'Semester 6'),
        (7, 'Semester 7'),
        (8, 'Semester 8'),
    ]

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='semester_records'
    )

    semester_number = models.PositiveSmallIntegerField(
        choices=SEMESTER_CHOICES
    )

    academic_year = models.CharField(
        max_length=20,
        help_text="Example: 2025-2026"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['semester_number']
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'semester_number'],
                name='unique_student_semester'
            )
        ]

    def __str__(self):
        return f"{self.student.username} - Semester {self.semester_number}"

    def calculate_sgpa(self):

        results = self.subject_results.exclude(
            grade__in=['RA', 'SA', 'W']
        )

        total_credits = sum(
            result.credits for result in results
        )

        total_points = sum(
            result.credits * result.grade_point
            for result in results
        )

        if total_credits == 0:
            return 0.00

        return round(total_points / total_credits, 2)

class Subject(models.Model):

    DEPARTMENT_CHOICES = [
        ('CSE', 'Computer Science Engineering'),
        ('IT', 'Information Technology'),
        ('ECE', 'Electronics and Communication'),
        ('EEE', 'Electrical and Electronics'),
        ('MECH', 'Mechanical Engineering'),
        ('CIVIL', 'Civil Engineering'),
    ]

    department = models.CharField(
        max_length=20,
        choices=DEPARTMENT_CHOICES
    )

    semester_number = models.PositiveSmallIntegerField(
        choices=SemesterRecord.SEMESTER_CHOICES
    )

    subject_code = models.CharField(max_length=20)

    subject_name = models.CharField(max_length=200)

    credits = models.DecimalField(
        max_digits=4,
        decimal_places=1
    )

    regulation = models.CharField(
        max_length=20,
        default='R2021'
    )

    class Meta:
        ordering = ['semester_number', 'subject_code']

        constraints = [
            models.UniqueConstraint(
                fields=[
                    'department',
                    'semester_number',
                    'subject_code',
                    'regulation'
                ],
                name='unique_department_semester_subject'
            )
        ]

    def __str__(self):
        return f"{self.subject_code} - {self.subject_name}"

class SubjectResult(models.Model):

    GRADE_CHOICES = [
        ('O', 'O - Outstanding'),
        ('A+', 'A+ - Excellent'),
        ('A', 'A - Very Good'),
        ('B+', 'B+ - Good'),
        ('B', 'B - Average'),
        ('C', 'C - Satisfactory'),
        ('RA', 'RA - Re-appearance'),
        ('SA', 'SA - Shortage of Attendance'),
        ('W', 'W - Withdrawal'),
    ]

    GRADE_POINTS = {
        'O': 10,
        'A+': 9,
        'A': 8,
        'B+': 7,
        'B': 6,
        'C': 5,
        'RA': 0,
        'SA': 0,
        'W': 0,
    }
    subject = models.ForeignKey(
    Subject,
    on_delete=models.PROTECT,
    null=True,
    blank=True,
    related_name='results'
)
    semester = models.ForeignKey(
        SemesterRecord,
        on_delete=models.CASCADE,
        related_name='subject_results'
    )

    subject_code = models.CharField(max_length=20)

    subject_name = models.CharField(max_length=200)

    credits = models.DecimalField(
        max_digits=4,
        decimal_places=1
    )

    marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True
    )

    grade = models.CharField(
        max_length=3,
        choices=GRADE_CHOICES
    )

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def grade_point(self):
        return self.GRADE_POINTS[self.grade]

    class Meta:
        ordering = ['subject_code']
        constraints = [
            models.UniqueConstraint(
                fields=['semester', 'subject_code'],
                name='unique_subject_per_semester'
            )
        ]

    def __str__(self):
        return f"{self.subject_code} - {self.subject_name}"


from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError


class InternalAssessment(models.Model):

    ASSESSMENT_CHOICES = [
        ('TEST1', 'Internal Test 1'),
        ('TEST2', 'Internal Test 2'),
        ('TEST3', 'Internal Test 3'),
        ('ASSIGNMENT', 'Assignment'),
        ('QUIZ', 'Quiz'),
        ('LAB', 'Lab Assessment'),
    ]

    semester = models.ForeignKey(
        SemesterRecord,
        on_delete=models.CASCADE,
        related_name='internal_assessments'
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name='internal_assessments'
    )

    assessment_type = models.CharField(
        max_length=20,
        choices=ASSESSMENT_CHOICES
    )

    marks_obtained = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    maximum_marks = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )

    assessment_date = models.DateField(
        null=True,
        blank=True
    )

    remarks = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['semester__semester_number', 'subject__subject_code']

    def clean(self):

        super().clean()

        if self.marks_obtained is not None and self.maximum_marks is not None:

            if self.maximum_marks <= 0:
                raise ValidationError(
                    "Maximum marks must be greater than zero."
                )

            if self.marks_obtained > self.maximum_marks:
                raise ValidationError(
                    "Obtained marks cannot exceed maximum marks."
                )

        if self.semester_id and self.subject_id:

            if self.semester.semester_number != self.subject.semester_number:
                raise ValidationError(
                    "Subject does not belong to the selected semester."
                )

    @property
    def percentage(self):

        if self.maximum_marks:
            return round(
                (self.marks_obtained / self.maximum_marks) * 100,
                2
            )

        return 0

    def __str__(self):

        return (
            f"{self.semester.student.username} - "
            f"{self.subject.subject_code} - "
            f"{self.get_assessment_type_display()}"
        )
