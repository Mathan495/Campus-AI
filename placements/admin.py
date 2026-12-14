from django.contrib import admin

# Register your models here.

from .models import (
    AptitudeQuestion,
    TechnicalQuestion,
    CodingProblem,
    PracticeResult,
    CodeSubmission,
    CodingTestCase, 
    PlacementCompany,
    MockInterview, 
    InterviewAnswer,
    PlacementGoal
)


@admin.register(AptitudeQuestion)
class AptitudeQuestionAdmin(admin.ModelAdmin):
    list_display = (
        "question",
        "category",
        "difficulty",
        "correct_answer",
    )
    list_filter = ("category", "difficulty")
    search_fields = ("question",)


@admin.register(TechnicalQuestion)
class TechnicalQuestionAdmin(admin.ModelAdmin):
    list_display = (
        "question",
        "subject",
        "difficulty",
        "correct_answer",
    )
    list_filter = ("subject", "difficulty")
    search_fields = ("question",)


@admin.register(CodingProblem)
class CodingProblemAdmin(admin.ModelAdmin):
    list_display = ("title", "difficulty", "created_at")
    list_filter = ("difficulty",)
    search_fields = ("title",)


@admin.register(PracticeResult)
class PracticeResultAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "practice_type",
        "score",
        "attempted_at",
    )
    list_filter = ("practice_type",)

@admin.register(CodeSubmission)
class CodeSubmissionAdmin(admin.ModelAdmin):

    list_display = (
        "student",
        "problem",
        "language",
        "status",
        "submitted_at",
    )

    list_filter = (
        "status",
        "language",
        "submitted_at",
    )

    search_fields = (
        "student__username",
        "problem__title",
    )

    readonly_fields = ("submitted_at",)

admin.site.register(CodingTestCase)
admin.site.register(PlacementCompany)
admin.site.register(MockInterview)
admin.site.register(InterviewAnswer)
admin.site.register(PlacementGoal)