
from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    path('', views.chat_view, name='chat'),
    path(
        "attachment/<int:message_id>/",
        views.view_attachment,
        name="view_attachment"
    ),
    path(
    "feedback/<int:message_id>/",
    views.submit_feedback,
    name="submit_feedback"
    ),
    path(
        "delete/<int:conversation_id>/",
        views.delete_conversation,
        name="delete_conversation"
    ),
]
