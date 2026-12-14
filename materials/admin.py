from django.contrib import admin
from .models import LearningMaterial

# Register your models here.

@admin.register(LearningMaterial)
class LearningMaterialAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'subject',
        'uploaded_by',
        'uploaded_at',
    )

    list_filter = (
        'subject__department',
        'subject__semester_number',
        'uploaded_at',
    )

    search_fields = (
        'title',
        'description',
        'subject__subject_name',
        'subject__subject_code',
    )

    readonly_fields = ('uploaded_at',)

    ordering = ('-uploaded_at',)
