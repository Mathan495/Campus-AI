
from pathlib import Path

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404, HttpResponseRedirect
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import ChatMessage, Conversation
from .services.gemini_service import generate_ai_response


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

ALLOWED_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".pdf",
    ".txt",
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

ALLOWED_CONTENT_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".pdf": "application/pdf",
    ".txt": "text/plain",
}


# --------------------------------------------------
# CHAT VIEW
# --------------------------------------------------

@login_required
def chat_view(request):

    conversation_id = (
        request.GET.get("conversation")
        or request.POST.get("conversation_id")
    )

    # Open an existing conversation
    if conversation_id:

        conversation = get_object_or_404(
            Conversation,
            id=conversation_id,
            student=request.user
        )

    # Create a new conversation only when New Chat is clicked
    elif request.method == "GET" and request.GET.get("new") == "1":

        conversation = Conversation.objects.create(
            student=request.user,
            title="New Conversation"
        )

        # Redirect to its permanent URL.
        # Refreshing this URL will not create another conversation.
        return redirect(
            f"{reverse('chatbot:chat')}?conversation={conversation.id}"
        )

    else:

        # Open the latest existing conversation
        conversation = Conversation.objects.filter(
            student=request.user
        ).order_by("-updated_at").first()

        # Create the first conversation only if none exists
        if conversation is None:

            conversation = Conversation.objects.create(
                student=request.user,
                title="New Conversation"
            )

            return redirect(
                f"{reverse('chatbot:chat')}?conversation={conversation.id}"
            )

    # --------------------------------------------------
    # HANDLE USER MESSAGE
    # --------------------------------------------------

    if request.method == "POST":

        user_message = request.POST.get("message", "").strip()
        attachment = request.FILES.get("attachment")

        if not user_message and not attachment:

            messages.warning(
                request,
                "Please enter a message or upload a file."
            )

            return redirect(
                f"{reverse('chatbot:chat')}?conversation={conversation.id}"
            )

        # Validate attachment
        if attachment:

            filename = attachment.name.lower()

            extension = (
                Path(filename).suffix
                if "." in filename
                else ""
            )

            if extension not in ALLOWED_EXTENSIONS:

                messages.error(
                    request,
                    "Only JPG, JPEG, PNG, WEBP, PDF and TXT files are allowed."
                )

                return redirect(
                    f"{reverse('chatbot:chat')}?conversation={conversation.id}"
                )

            if attachment.size > MAX_FILE_SIZE:

                messages.error(
                    request,
                    "File size must not exceed 10 MB."
                )

                return redirect(
                    f"{reverse('chatbot:chat')}?conversation={conversation.id}"
                )

        # Save user message
        user_chat = ChatMessage.objects.create(
            student=request.user,
            conversation=conversation,
            message=user_message,
            role="user",
            attachment=attachment
        )

        # Generate conversation title from first message
        if (
            conversation.title == "New Conversation"
            and user_message
        ):

            conversation.title = user_message[:50]

        conversation.save()

        # Generate Gemini AI response
        try:

            ai_response = generate_ai_response(
                user_message,
                attachment=(
                    user_chat.attachment
                    if attachment
                    else None
                )
            )

            # Save assistant response
            ChatMessage.objects.create(
                student=request.user,
                conversation=conversation,
                message=ai_response,
                role="assistant"
            )

            conversation.save()

        except Exception as error:

            print("CampusAI Gemini Error:", error)

            messages.error(
                request,
                "CampusAI could not process your request. Please try again."
            )

        return redirect(
            f"{reverse('chatbot:chat')}?conversation={conversation.id}"
        )

    # --------------------------------------------------
    # LOAD CONVERSATION HISTORY
    # --------------------------------------------------

    chat_messages = ChatMessage.objects.filter(
        student=request.user,
        conversation=conversation
    ).order_by("created_at")

    # Load sidebar conversations
    conversations = Conversation.objects.filter(
        student=request.user
    ).order_by("-updated_at")

    context = {
        "conversation": conversation,
        "conversations": conversations,
        "chat_messages": chat_messages,
    }

    return render(
        request,
        "chatbot/chat.html",
        context
    )


# --------------------------------------------------
# DELETE CONVERSATION
# --------------------------------------------------

@login_required
@require_POST
def delete_conversation(request, conversation_id):

    conversation = get_object_or_404(
        Conversation,
        id=conversation_id,
        student=request.user
    )

    conversation.delete()

    messages.success(
        request,
        "Conversation deleted successfully."
    )

    # Open another existing conversation if available
    remaining_conversation = Conversation.objects.filter(
        student=request.user
    ).order_by("-updated_at").first()

    if remaining_conversation:

        return redirect(
            f"{reverse('chatbot:chat')}?conversation={remaining_conversation.id}"
        )

    # No conversation remains.
    # Return to the chatbot; it will create the first new conversation.
    return redirect("chatbot:chat")


# --------------------------------------------------
# LIKE / DISLIKE FEEDBACK
# --------------------------------------------------

@login_required
@require_POST
def submit_feedback(request, message_id):

    feedback = request.POST.get("feedback")

    if feedback not in ["like", "dislike"]:

        messages.error(
            request,
            "Invalid feedback."
        )

        return redirect("chatbot:chat")

    chat_message = get_object_or_404(
        ChatMessage,
        id=message_id,
        student=request.user,
        role="assistant"
    )

    chat_message.feedback = feedback

    chat_message.save(
        update_fields=["feedback"]
    )

    messages.success(
        request,
        "Thank you for your feedback!"
    )

    if chat_message.conversation_id:

        return redirect(
            f"{reverse('chatbot:chat')}?conversation={chat_message.conversation_id}"
        )

    return redirect("chatbot:chat")


# --------------------------------------------------
# VIEW / PREVIEW ATTACHMENT
# --------------------------------------------------

@login_required
def view_attachment(request, message_id):

    chat_message = get_object_or_404(
        ChatMessage,
        id=message_id,
        student=request.user,
        role="user"
    )

    if not chat_message.attachment:

        raise Http404("No attachment found.")

    file_path = Path(chat_message.attachment.name)

    extension = file_path.suffix.lower()

    content_type = ALLOWED_CONTENT_TYPES.get(extension)

    if not content_type:

        raise Http404("Unsupported attachment format.")

    try:

        file_handle = chat_message.attachment.open("rb")

    except (FileNotFoundError, OSError):

        raise Http404("Attachment file is unavailable.")

    response = FileResponse(
        file_handle,
        content_type=content_type
    )

    response["Content-Disposition"] = (
        f'inline; filename="{file_path.name}"'
    )

    return response
