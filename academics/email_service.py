
from django.conf import settings
from django.core.mail import send_mail


def send_academic_notification(
    student,
    performance,
    internal_percentage,
    cgpa
):
    """
    Send academic performance emails to High, Medium and Low students.
    """

    performance = str(performance).strip().lower()

    # Validate performance category
    if performance not in ["high", "medium", "low"]:
        return False

    # Validate student email
    if not student.email:
        return False

    student_name = student.first_name or student.username

    # HIGH PERFORMANCE EMAIL
    if performance == "high":

        subject = "CampusAI - Excellent Academic Performance"

        message = f"""
Dear {student_name},

Congratulations!

Your academic performance is excellent. Keep maintaining
your consistency and continue working towards your goals.

YOUR ACADEMIC SUMMARY
---------------------
Performance Category: High
Current CGPA: {cgpa}
Internal Assessment: {internal_percentage}%

SUGGESTIONS TO MAINTAIN YOUR PERFORMANCE

1. Continue revising your subjects regularly.
2. Maintain your internal assessment marks.
3. Participate in academic activities.
4. Practice advanced technical concepts.
5. Prepare consistently for upcoming examinations.
6. Continue developing your technical skills.

Keep up your excellent work!

Best wishes,
CampusAI Academic Support Team
"""

    # MEDIUM PERFORMANCE EMAIL
    elif performance == "medium":

        subject = "CampusAI - Improve Your Academic Performance"

        message = f"""
Dear {student_name},

Your current academic performance is satisfactory,
but there is an opportunity to improve your results.

YOUR ACADEMIC SUMMARY
---------------------
Performance Category: Medium
Current CGPA: {cgpa}
Internal Assessment: {internal_percentage}%

SUGGESTIONS TO IMPROVE YOUR CGPA

1. Revise your subjects regularly.
2. Improve your internal assessment marks.
3. Complete assignments on time.
4. Practice previous semester question papers.
5. Follow a daily study timetable.
6. Focus more on difficult subjects.

Consistent effort can help you improve your
semester results and CGPA.

Best wishes,
CampusAI Academic Support Team
"""

    # LOW PERFORMANCE EMAIL
    else:

        subject = "CampusAI - Academic Improvement Required"

        message = f"""
Dear {student_name},

Your current academic performance requires additional
attention. Do not feel discouraged. You can improve
your results through consistent effort.

YOUR ACADEMIC SUMMARY
---------------------
Performance Category: Low
Current CGPA: {cgpa}
Internal Assessment: {internal_percentage}%

ACADEMIC IMPROVEMENT PLAN

1. Identify subjects where you have low marks.
2. Spend additional time studying difficult subjects.
3. Ask faculty members for academic guidance.
4. Improve your internal assessment marks.
5. Practice important questions regularly.
6. Revise your lessons every day.
7. Prepare a weekly study timetable.

Focus on improving your upcoming semester results
and gradually increasing your CGPA.

You can improve with consistent effort!

Best wishes,
CampusAI Academic Support Team
"""

    # Send email to the registered student email
    sent_count = send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[student.email],
        fail_silently=False,
    )

    return sent_count == 1
