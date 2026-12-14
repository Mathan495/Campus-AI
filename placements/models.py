
from django.db import models
from django.conf import settings


# ==========================================
# 1. APTITUDE QUESTIONS
# ==========================================

class AptitudeQuestion(models.Model):

    CATEGORY_CHOICES = [
        ("quantitative", "Quantitative Aptitude"),
        ("reasoning", "Logical Reasoning"),
        ("verbal", "Verbal Ability"),
    ]

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES
    )

    question = models.TextField()

    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    option_d = models.CharField(max_length=255)

    correct_answer = models.CharField(
        max_length=1,
        choices=[
            ("A", "Option A"),
            ("B", "Option B"),
            ("C", "Option C"),
            ("D", "Option D"),
        ]
    )

    explanation = models.TextField(blank=True)

    difficulty = models.CharField(
        max_length=20,
        choices=[
            ("easy", "Easy"),
            ("medium", "Medium"),
            ("hard", "Hard"),
        ],
        default="easy"
    )

    companies = models.ManyToManyField(
    "PlacementCompany",
    blank=True,
    related_name="aptitude_questions")

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question[:60]


# ==========================================
# 2. TECHNICAL MCQ QUESTIONS
# ==========================================

class TechnicalQuestion(models.Model):

    SUBJECT_CHOICES = [
        ("python", "Python"),
        ("sql", "SQL"),
        ("dbms", "DBMS"),
        ("oops", "Object Oriented Programming"),
        ("os", "Operating Systems"),
        ("cn", "Computer Networks"),
    ]

    subject = models.CharField(
        max_length=20,
        choices=SUBJECT_CHOICES
    )

    question = models.TextField()

    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    option_d = models.CharField(max_length=255)

    correct_answer = models.CharField(
        max_length=1,
        choices=[
            ("A", "Option A"),
            ("B", "Option B"),
            ("C", "Option C"),
            ("D", "Option D"),
        ]
    )

    explanation = models.TextField(blank=True)

    difficulty = models.CharField(
        max_length=20,
        choices=[
            ("easy", "Easy"),
            ("medium", "Medium"),
            ("hard", "Hard"),
        ],
        default="easy"
    )

    companies = models.ManyToManyField(
    "PlacementCompany",
    blank=True,
    related_name="technical_mcq_questions")

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.subject}: {self.question[:50]}"


# ==========================================
# 3. PYTHON CODING PROBLEMS
# ==========================================

class CodingProblem(models.Model):

    DIFFICULTY_CHOICES = [
        ("easy", "Easy"),
        ("medium", "Medium"),
        ("hard", "Hard"),
    ]

    title = models.CharField(max_length=200)

    description = models.TextField()

    input_format = models.TextField(blank=True)

    output_format = models.TextField(blank=True)

    sample_input = models.TextField(blank=True)

    sample_output = models.TextField(blank=True)

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES,
        default="easy"
    )

    constraints = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# ==========================================
# 4. STUDENT PRACTICE RESULTS
# ==========================================

class PracticeResult(models.Model):

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="placement_results"
    )

    practice_type = models.CharField(
        max_length=30,
        choices=[
            ("aptitude", "Aptitude"),
            ("technical", "Technical MCQ"),
            ("coding", "Python Coding"),
        ]
    )

    total_questions = models.PositiveIntegerField(default=0)

    correct_answers = models.PositiveIntegerField(default=0)

    score = models.FloatField(default=0)

    attempted_at = models.DateTimeField(auto_now_add=True)

    company = models.ForeignKey(
    "PlacementCompany",
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name="practice_results")

    def __str__(self):
        return f"{self.student} - {self.practice_type}"


class CodeSubmission(models.Model):

    STATUS_CHOICES = [
        ("submitted", "Submitted"),
        ("accepted", "Accepted"),
        ("wrong_answer", "Wrong Answer"),
        ("error", "Runtime Error"),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="coding_submissions"
    )

    problem = models.ForeignKey(
        CodingProblem,
        on_delete=models.CASCADE,
        related_name="submissions"
    )

    source_code = models.TextField()

    language = models.CharField(
        max_length=20,
        default="python"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="submitted"
    )

    submitted_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.student} - {self.problem.title}"


class CodingTestCase(models.Model):
    problem = models.ForeignKey(
        CodingProblem,
        on_delete=models.CASCADE,
        related_name="test_cases"
    )

    input_data = models.TextField(blank=True)
    expected_output = models.TextField()

    is_hidden = models.BooleanField(
        default=False,
        help_text="Hidden test cases are not displayed to students."
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Test Case - {self.problem.title}"


class PlacementCompany(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    aptitude_topics = models.TextField(blank=True)
    technical_topics = models.TextField(blank=True)
    interview_topics = models.TextField(blank=True)

    website = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class MockInterview(models.Model):

    CATEGORY_CHOICES = [
        ("HR", "HR Interview"),
        ("Python", "Python"),
        ("SQL", "SQL and DBMS"),
        ("AI/ML", "AI and Machine Learning"),
        ("Full Stack", "Full Stack Development"),
    ]

    DIFFICULTY_CHOICES = [
        ("Beginner", "Beginner"),
        ("Intermediate", "Intermediate"),
        ("Advanced", "Advanced"),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="mock_interviews"
    )

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES
    )

    difficulty = models.CharField(
        max_length=20,
        choices=DIFFICULTY_CHOICES
    )

    total_questions = models.PositiveIntegerField(default=5)

    score = models.FloatField(default=0)
    current_question = models.TextField(blank=True)
    questions_asked = models.JSONField(default=list, blank=True)

    is_completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student} - {self.category} Interview"


class InterviewAnswer(models.Model):

    interview = models.ForeignKey(
        MockInterview,
        on_delete=models.CASCADE,
        related_name="answers"
    )

    question = models.TextField()

    student_answer = models.TextField()

    ai_feedback = models.TextField(blank=True)

    score = models.FloatField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.interview.category} - Answer"

class PlacementGoal(models.Model):

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="placement_goals"
    )

    title = models.CharField(max_length=200)

    category = models.CharField(
        max_length=50,
        choices=[
            ("aptitude", "Aptitude"),
            ("technical", "Technical"),
            ("coding", "Coding"),
            ("interview", "Mock Interview"),
        ]
    )

    target_count = models.PositiveIntegerField()

    completed_count = models.PositiveIntegerField(default=0)

    target_date = models.DateField()

    is_completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title