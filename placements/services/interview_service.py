
from chatbot.services.gemini_service import generate_ai_response


def generate_interview_question(
    category,
    difficulty,
    previous_questions=None
):
    previous_questions = previous_questions or []

    previous_text = "\n".join(
        f"- {question}" for question in previous_questions
    )

    prompt = f"""
You are an experienced technical interviewer conducting
a professional mock interview for a college student.

Interview Category: {category}
Difficulty Level: {difficulty}

Previously asked questions:
{previous_text if previous_text else "No previous questions."}

Your task:
1. Generate exactly ONE interview question.
2. Make it relevant to the selected interview category.
3. Match the selected difficulty level.
4. Avoid repeating previous questions.
5. Use clear and professional language.
6. Do not provide the answer or explanation.
7. Return only the interview question.
"""

    return generate_ai_response(prompt)


def evaluate_interview_answer(
    category,
    difficulty,
    question,
    student_answer
):
    prompt = f"""
You are an experienced technical interviewer.

Evaluate the student's mock interview answer.

Interview Category: {category}
Difficulty: {difficulty}

Interview Question:
{question}

Student Answer:
{student_answer}

Evaluate the answer using these criteria:

1. Technical correctness.
2. Clarity of explanation.
3. Relevance to the question.
4. Completeness.

Provide your response in this format:

Score: [Score out of 10]

Feedback:
[Explain what was correct and what needs improvement.]

Strengths:
[List the positive points.]

Areas for Improvement:
[List the missing or incorrect points.]

Suggested Answer:
[Provide a clear and accurate example answer.]

Keep the feedback beginner-friendly and constructive.
Do not award marks for information that the student
has not explained.
"""

    return generate_ai_response(prompt)
