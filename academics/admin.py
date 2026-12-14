from django.contrib import admin

# Register your models here.

from .models import SemesterRecord, SubjectResult, Subject
from .models import InternalAssessment

class SubjectResultInline(admin.TabularInline):
    model = SubjectResult
    extra = 1


@admin.register(SemesterRecord)
class SemesterRecordAdmin(admin.ModelAdmin):

    list_display = [
        'student',
        'semester_number',
        'academic_year',
        'get_sgpa'
    ]

    list_filter = [
        'semester_number',
        'academic_year'
    ]

    search_fields = [
        'student__username',
        'student__email'
    ]

    inlines = [SubjectResultInline]

    def get_sgpa(self, obj):
        return obj.calculate_sgpa()

    get_sgpa.short_description = 'SGPA'


from django.contrib import admin

from .models import (
    SemesterRecord,
    Subject,
    SubjectResult,
    InternalAssessment
)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):

    list_display = [
        'subject_code',
        'subject_name',
        'department',
        'semester_number',
        'credits',
        'regulation'
    ]

    list_filter = [
        'department',
        'semester_number',
        'regulation'
    ]

    search_fields = [
        'subject_code',
        'subject_name'
    ]
    
@admin.register(InternalAssessment)
class InternalAssessmentAdmin(admin.ModelAdmin):

    list_display = [
        'semester',
        'subject',
        'assessment_type',
        'marks_obtained',
        'maximum_marks',
        'assessment_date'
    ]

    list_filter = [
        'assessment_type',
        'semester__semester_number',
        'assessment_date'
    ]

    search_fields = [
        'subject__subject_code',
        'subject__subject_name',
        'semester__student__username'
    ]
