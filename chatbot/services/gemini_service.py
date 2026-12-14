
from django.conf import settings
from google import genai
from google.genai import types
from pypdf import PdfReader
from io import BytesIO


ALLOWED_IMAGE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


SYSTEM_INSTRUCTION = """
You are CampusAI, an intelligent college academic assistant.

Your responsibilities:

1. Explain academic concepts in simple language.
2. Help students learn Python and programming.
3. Support aptitude and placement preparation.
4. Help with technical interview questions.
5. Provide examples and step-by-step explanations.
6. Understand follow-up questions using previous conversation.
7. Analyze uploaded images and study documents.
8. Give clear, accurate and professional answers.

Use beginner-friendly explanations for college students.
"""


def generate_ai_response(user_message, history=None, attachment=None):

    api_key = settings.GEMINI_API_KEY
    model_name = settings.GEMINI_MODEL.replace("models/", "")

    if not api_key:
        raise ValueError("Gemini API key is not configured.")

    client = genai.Client(api_key=api_key)

    try:

        contents = []

        # Add previous conversation history.
        if history:

            for item in history:

                role = item.get("role")
                message = item.get("message", "")

                if role not in ("user", "assistant") or not message:
                    continue

                contents.append(
                    types.Content(
                        role="model" if role == "assistant" else "user",
                        parts=[
                            types.Part.from_text(text=message)
                        ]
                    )
                )

        # Prepare the current user message.
        current_parts = []

        if user_message:
            current_parts.append(
                types.Part.from_text(text=user_message)
            )

        # Process uploaded attachment.
        if attachment:

            filename = attachment.name.lower()

            attachment.open("rb")

            try:
                file_bytes = attachment.read()
            finally:
                attachment.close()

            extension = "." + filename.rsplit(".", 1)[-1]

            # Image processing.
            if extension in ALLOWED_IMAGE_TYPES:

                image_part = types.Part.from_bytes(
                    data=file_bytes,
                    mime_type=ALLOWED_IMAGE_TYPES[extension]
                )

                current_parts.append(
                    types.Part.from_text(
                        text="Please analyze this image and answer the student's question."
                    )
                )

                current_parts.append(image_part)

            # PDF processing using pypdf.
            elif extension == ".pdf":

                try:
                    reader = PdfReader(BytesIO(file_bytes))
                except Exception as e:
                    raise ValueError(
                        "Unable to open this PDF file. "
                        "Please upload a valid PDF."
                    ) from e

                # Check password protection.
                if reader.is_encrypted:
                    raise ValueError(
                        "Password-protected PDFs are not supported."
                    )

                # Limit the number of pages.
                if len(reader.pages) > 100:
                    raise ValueError(
                        "PDF cannot contain more than 100 pages."
                    )

                # Extract text from PDF pages.
                extracted_text = []

                try:

                    for page in reader.pages:

                        page_text = page.extract_text()

                        if page_text:
                            extracted_text.append(page_text)

                except Exception as e:
                    raise ValueError(
                        "Unable to extract text from this PDF."
                    ) from e

                pdf_text = "\n".join(extracted_text)

                if not pdf_text.strip():
                    raise ValueError(
                        "No readable text found in this PDF. "
                        "Scanned PDFs require OCR support."
                    )

                current_parts.append(
                    types.Part.from_text(
                        text=(
                            "Analyze this PDF content and answer "
                            "the student's question:\n\n"
                            + pdf_text[:40000]
                        )
                    )
                )

            # TXT processing.
            elif extension == ".txt":

                try:
                    text_content = file_bytes.decode("utf-8")
                except UnicodeDecodeError:
                    raise ValueError(
                        "The TXT file must use UTF-8 encoding."
                    )

                current_parts.append(
                    types.Part.from_text(
                        text=(
                            "Analyze this text file and answer "
                            "the student's question:\n\n"
                            + text_content[:40000]
                        )
                    )
                )

            else:
                raise ValueError("Unsupported attachment format.")

        if not current_parts:
            raise ValueError(
                "Please enter a message or upload a supported file."
            )

        # Add current user message and attachment.
        contents.append(
            types.Content(
                role="user",
                parts=current_parts
            )
        )

        # Generate Gemini response.
        response = client.models.generate_content(
            model=model_name,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
            )
        )

        if not response.text:
            raise ValueError(
                "Gemini returned an empty response."
            )

        return response.text

    finally:
        client.close()
