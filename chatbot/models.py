
from django.db import models
from django.conf import settings


# ==========================================
# CONVERSATION MODEL
# ==========================================

class Conversation(models.Model):

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="chat_conversations"
    )

    title = models.CharField(
        max_length=200,
        default="New Conversation"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title


# ==========================================
# CHAT MESSAGE MODEL
# ==========================================

class ChatMessage(models.Model):

    ROLE_CHOICES = [
        ("user", "User"),
        ("assistant", "Assistant"),
    ]

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="chat_messages"
    )

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
        null=True,
        blank=True
    )

    message = models.TextField(
        blank=True
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES
    )

    attachment = models.FileField(
        upload_to="chatbot_attachments/",
        blank=True,
        null=True
    )

    feedback = models.CharField(
        max_length=10,
        choices=[
            ("like", "Like"),
            ("dislike", "Dislike"),
        ],
        blank=True,
        default=""
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.student} - {self.role}"
