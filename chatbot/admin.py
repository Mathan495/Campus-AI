from django.contrib import admin
from .models import ChatMessage

# Register your models here.

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'role',
        'created_at',
    )

    list_filter = (
        'role',
        'created_at',
    )

    search_fields = (
        'student__username',
        'message',
    )

    ordering = ('-created_at',)
