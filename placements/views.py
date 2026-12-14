from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .services.code_executor import (
    execute_python_test_cases,
    CodeExecutionError,
)
import re
from django.db.models import Avg, Count
from .models import MockInterview, InterviewAnswer
from .services.interview_service import evaluate_interview_answer
from .services.interview_service import generate_interview_question
from .models import AptitudeQuestion, PracticeResult, TechnicalQuestion, CodingProblem, CodeSubmission,PlacementCompany, PlacementGoal

# Create your views here.

@login_required
def placement_dashboard(request):

    student = request.user

    # 1. Aptitude Practice Statistics
    aptitude_attempts = PracticeResult.objects.filter(
        student=student,
        practice_type="aptitude"
    ).count()

    # 2. Technical Practice Statistics
    technical_attempts = PracticeResult.objects.filter(
        student=student,
        practice_type="technical"
    ).count()

    # 3. Coding Practice Statistics
    coding_submissions = CodeSubmission.objects.filter(
        student=student
    ).count()

    # 4. Mock Interview Statistics
    mock_interviews = MockInterview.objects.filter(
        student=student
    ).count()

    completed_interviews = MockInterview.objects.filter(
        student=student,
        is_completed=True
    ).count()

    # 5. Placement Goal Statistics
    goals = PlacementGoal.objects.filter(
        student=student
    )

    total_goals = goals.count()

    completed_goals = goals.filter(
        is_completed=True
    ).count()

    pending_goals = total_goals - completed_goals

    # 6. Overall Goal Progress
    total_targets = sum(
        goal.target_count for goal in goals
    )

    total_completed = sum(
        goal.completed_count for goal in goals
    )

    overall_progress = 0

    if total_targets > 0:
        overall_progress = round(
            (total_completed / total_targets) * 100
        )

    # Dashboard Context
    context = {
        "aptitude_attempts": aptitude_attempts,
        "technical_attempts": technical_attempts,
        "coding_submissions": coding_submissions,
        "mock_interviews": mock_interviews,
        "completed_interviews": completed_interviews,
        "total_goals": total_goals,
        "completed_goals": completed_goals,
        "pending_goals": pending_goals,
        "overall_progress": overall_progress,
    }

    return render(
        request,
        "placement/dashboard.html",
        context
    )

@login_required
def aptitude_home(request):
    categories = [
        {
            "name": "Quantitative Aptitude",
            "slug": "quantitative",
            "icon": "🔢",
            "description": "Numbers, percentages, profit and loss, time and work."
        },
        {
            "name": "Logical Reasoning",
            "slug": "reasoning",
            "icon": "🧠",
            "description": "Number series, directions, puzzles and logical problems."
        },
        {
            "name": "Verbal Ability",
            "slug": "verbal",
            "icon": "📖",
            "description": "Grammar, vocabulary and reading comprehension."
        },
    ]

    return render(
        request,
        "placement/aptitude_home.html",
        {"categories": categories}
    )



@login_required
def aptitude_practice(request, category):

    valid_categories = [
        "quantitative",
        "reasoning",
        "verbal",
    ]

    if category not in valid_categories:
        messages.error(request, "Invalid aptitude category.")
        return redirect("placement:aptitude_home")

    session_key = f"aptitude_questions_{category}"

    # --------------------------------
    # HANDLE TEST SUBMISSION
    # --------------------------------

    if request.method == "POST":

        question_ids = request.session.get(session_key, [])

        if not question_ids:
            messages.warning(
                request,
                "Your quiz session has expired. Please start again."
            )
            return redirect("placement:aptitude_home")

        questions_by_id = {
            question.id: question
            for question in AptitudeQuestion.objects.filter(
                category=category,
                id__in=question_ids
            )
        }

        # Preserve the original question order
        questions = [
            questions_by_id[qid]
            for qid in question_ids
            if qid in questions_by_id
        ]

        if len(questions) != len(question_ids):
            request.session.pop(session_key, None)
            messages.error(
                request,
                "Some quiz questions are unavailable. Please try again."
            )
            return redirect("placement:aptitude_home")

        correct_count = 0
        results = []

        for question in questions:

            selected = request.POST.get(
                f"question_{question.id}", ""
            )

            is_correct = selected == question.correct_answer

            if is_correct:
                correct_count += 1

            results.append({
                "question": question,
                "selected": selected,
                "is_correct": is_correct,
            })

        total = len(questions)

        score = round(
            (correct_count / total) * 100, 2
        )

        PracticeResult.objects.create(
            student=request.user,
            practice_type="aptitude",
            total_questions=total,
            correct_answers=correct_count,
            score=score,
        )

        # Prevent resubmitting the same quiz
        request.session.pop(session_key, None)

        return render(
            request,
            "placement/aptitude_result.html",
            {
                "results": results,
                "total": total,
                "correct_count": correct_count,
                "score": score,
            }
        )

    # --------------------------------
    # START A NEW TEST
    # --------------------------------

    questions = list(
        AptitudeQuestion.objects.filter(
            category=category
        ).order_by("?")[:10]
    )

    if not questions:
        messages.warning(
            request,
            "No questions available in this category."
        )
        return redirect("placement:aptitude_home")

    # Save question IDs in the student's session
    request.session[session_key] = [
        question.id for question in questions
    ]

    return render(
        request,
        "placement/aptitude_practice.html",
        {
            "questions": questions,
            "category": category,
        }
    )

@login_required
def technical_home(request):

    subjects = [
        {
            "name": "Python",
            "slug": "python",
            "icon": "🐍",
            "description": "Python programming and fundamentals."
        },
        {
            "name": "SQL",
            "slug": "sql",
            "icon": "🗄️",
            "description": "SQL queries and database operations."
        },
        {
            "name": "DBMS",
            "slug": "dbms",
            "icon": "📚",
            "description": "Database management concepts."
        },
        {
            "name": "OOP",
            "slug": "oops",
            "icon": "🧩",
            "description": "Object-oriented programming."
        },
        {
            "name": "Operating Systems",
            "slug": "os",
            "icon": "💻",
            "description": "Operating system fundamentals."
        },
        {
            "name": "Computer Networks",
            "slug": "cn",
            "icon": "🌐",
            "description": "Networking concepts and protocols."
        },
    ]

    return render(
        request,
        "placement/technical_home.html",
        {"subjects": subjects}
    )


@login_required
def technical_practice(request, subject):

    valid_subjects = [
        "python", "sql", "dbms", "oops", "os", "cn"
    ]

    if subject not in valid_subjects:
        messages.error(request, "Invalid technical subject.")
        return redirect("placement:technical_home")

    session_key = f"technical_questions_{subject}"

    if request.method == "POST":

        question_ids = request.session.get(session_key, [])

        if not question_ids:
            messages.warning(
                request,
                "Your quiz session has expired. Please start again."
            )
            return redirect("placement:technical_home")

        question_map = {
            q.id: q
            for q in TechnicalQuestion.objects.filter(
                subject=subject,
                id__in=question_ids
            )
        }

        questions = [
            question_map[qid]
            for qid in question_ids
            if qid in question_map
        ]

        if len(questions) != len(question_ids):
            request.session.pop(session_key, None)
            messages.error(
                request,
                "Some questions are unavailable. Please try again."
            )
            return redirect("placement:technical_home")

        correct_count = 0
        results = []

        for question in questions:

            selected = request.POST.get(
                f"question_{question.id}", ""
            )

            is_correct = selected == question.correct_answer

            if is_correct:
                correct_count += 1

            results.append({
                "question": question,
                "selected": selected,
                "is_correct": is_correct,
            })

        total = len(questions)
        score = round((correct_count / total) * 100, 2)

        PracticeResult.objects.create(
            student=request.user,
            practice_type="technical",
            total_questions=total,
            correct_answers=correct_count,
            score=score,
        )

        request.session.pop(session_key, None)

        return render(
            request,
            "placement/technical_result.html",
            {
                "results": results,
                "total": total,
                "correct_count": correct_count,
                "score": score,
            }
        )

    questions = list(
        TechnicalQuestion.objects.filter(
            subject=subject
        ).order_by("?")[:10]
    )

    if not questions:
        messages.warning(
            request,
            "No questions are available for this subject yet."
        )
        return redirect("placement:technical_home")

    request.session[session_key] = [
        question.id for question in questions
    ]

    return render(
        request,
        "placement/technical_practice.html",
        {
            "questions": questions,
            "subject": subject,
        }
    )

@login_required
def coding_home(request):

    problems = CodingProblem.objects.all().order_by(
        "difficulty", "id"
    )

    return render(
        request,
        "placement/coding_home.html",
        {
            "problems": problems
        }
    )



@login_required
def coding_detail(request, problem_id):
    problem = get_object_or_404(CodingProblem, id=problem_id)

    execution_result = None

    if request.method == "POST":
        source_code = request.POST.get("source_code", "").strip()

        if not source_code:
            messages.error(
                request,
                "Please write your Python code before submitting."
            )

        elif len(source_code) > 50000:
            messages.error(
                request,
                "Code is too long. Maximum size is 50,000 characters."
            )

        else:
            test_cases = list(
                problem.test_cases.filter(is_hidden=False).order_by("id")
            )

            # Include hidden test cases in evaluation,
            # but do not expose their inputs or expected outputs.
            all_test_cases = list(
                problem.test_cases.all().order_by("id")
            )

            if not all_test_cases:
                messages.warning(
                    request,
                    "No test cases are available for this problem. "
                    "Please add test cases in Django Admin."
                )

            else:
                try:
                    result = execute_python_test_cases(
                        source_code=source_code,
                        test_cases=all_test_cases,
                    )

                    if result["all_passed"]:
                        submission_status = "accepted"
                    elif any(
                        item["status_id"] not in (3, 4)
                        for item in result["results"]
                    ):
                        submission_status = "error"
                    else:
                        submission_status = "wrong_answer"

                    CodeSubmission.objects.create(
                        student=request.user,
                        problem=problem,
                        source_code=source_code,
                        language="python",
                        status=submission_status,
                    )

                    # Only expose non-hidden test case details.
                    visible_results = [
                        item
                        for item, test_case in zip(
                            result["results"],
                            all_test_cases
                        )
                        if not test_case.is_hidden
                    ]

                    execution_result = {
                        "results": visible_results,
                        "passed": result["passed"],
                        "total": result["total"],
                        "failed": result["failed"],
                        "all_passed": result["all_passed"],
                        "submission_status": submission_status,
                    }

                except CodeExecutionError as error:
                    messages.error(request, str(error))

    return render(
        request,
        "placement/coding_detail.html",
        {
            "problem": problem,
            "execution_result": execution_result,
        }
    )


@login_required
def coding_history(request):
    submissions = CodeSubmission.objects.filter(
        student=request.user
    ).select_related(
        "problem"
    ).order_by("-submitted_at")

    return render(
        request,
        "placement/coding_history.html",
        {
            "submissions": submissions
        }
    )


@login_required
def coding_progress(request):
    submissions = CodeSubmission.objects.filter(
        student=request.user
    )

    total_submissions = submissions.count()

    accepted_submissions = submissions.filter(
        status="accepted"
    ).count()

    wrong_submissions = submissions.filter(
        status="wrong_answer"
    ).count()

    error_submissions = submissions.filter(
        status="error"
    ).count()

    acceptance_rate = (
        round((accepted_submissions / total_submissions) * 100, 2)
        if total_submissions else 0
    )

    # Count distinct problems with at least one accepted submission.
    solved_problem_ids = submissions.filter(
        status="accepted"
    ).values_list("problem_id", flat=True).distinct()

    solved_problems = CodingProblem.objects.filter(
        id__in=solved_problem_ids
    )

    easy_solved = solved_problems.filter(
        difficulty="easy"
    ).count()

    medium_solved = solved_problems.filter(
        difficulty="medium"
    ).count()

    hard_solved = solved_problems.filter(
        difficulty="hard"
    ).count()

    context = {
        "total_submissions": total_submissions,
        "accepted_submissions": accepted_submissions,
        "wrong_submissions": wrong_submissions,
        "error_submissions": error_submissions,
        "acceptance_rate": acceptance_rate,
        "easy_solved": easy_solved,
        "medium_solved": medium_solved,
        "hard_solved": hard_solved,
        "total_solved": solved_problems.count(),
    }

    return render(
        request,
        "placement/coding_progress.html",
        context
    )


@login_required
def company_preparation(request):
    companies = PlacementCompany.objects.filter(
        is_active=True
    ).order_by("name")

    return render(
        request,
        "placement/company_preparation.html",
        {
            "companies": companies
        }
    )


@login_required
def company_detail(request, company_id):
    company = get_object_or_404(
        PlacementCompany,
        id=company_id,
        is_active=True
    )

    return render(
        request,
        "placement/company_detail.html",
        {
            "company": company
        }
    )


@login_required
def company_aptitude_practice(request, company_id):
    company = get_object_or_404(
        PlacementCompany,
        id=company_id,
        is_active=True
    )

    session_key = f"company_aptitude_{company.id}"

    # STEP 1: Load questions
    if request.method == "GET":

        questions = list(
            AptitudeQuestion.objects.filter(
                companies=company
            ).order_by("?")[:10]
        )

        if not questions:
            messages.warning(
                request,
                "No aptitude questions are assigned to this company."
            )

            return redirect(
                "placement:company_detail",
                company_id=company.id
            )

        question_ids = [question.id for question in questions]

        request.session[session_key] = question_ids

        return render(
            request,
            "placement/company_aptitude_practice.html",
            {
                "company": company,
                "questions": questions,
            }
        )

    # STEP 2: Retrieve quiz questions from session
    question_ids = request.session.get(session_key, [])

    if not question_ids:
        messages.error(
            request,
            "Your quiz session has expired. Please start again."
        )

        return redirect(
            "placement:company_aptitude_practice",
            company_id=company.id
        )

    question_map = {
        question.id: question
        for question in AptitudeQuestion.objects.filter(
            id__in=question_ids,
            companies=company
        )
    }

    questions = [
        question_map[qid]
        for qid in question_ids
        if qid in question_map
    ]

    if not questions:
        messages.error(request, "No valid questions found.")

        return redirect(
            "placement:company_detail",
            company_id=company.id
        )

    # STEP 3: Validate answers
    correct = 0
    answers = {}

    for question in questions:

        selected = request.POST.get(
            f"question_{question.id}", ""
        ).upper()

        if selected not in ("A", "B", "C", "D"):
            selected = ""

        answers[question.id] = selected

        if selected == question.correct_answer:
            correct += 1

    # STEP 4: Calculate score
    total = len(questions)

    score = round(
        (correct / total) * 100, 2
    )

    # STEP 5: Save practice result
    PracticeResult.objects.create(
        student=request.user,
        company=company,
        practice_type="aptitude",
        total_questions=total,
        correct_answers=correct,
        score=score
    )

    # STEP 6: Prepare answer review
    review = [
        {
            "question": question,
            "selected": answers[question.id],
            "is_correct": (
                answers[question.id] == question.correct_answer
            ),
        }
        for question in questions
    ]

    # STEP 7: Clear completed quiz session
    request.session.pop(session_key, None)

    # STEP 8: Display result
    return render(
        request,
        "placement/company_practice_result.html",
        {
            "company": company,
            "review": review,
            "correct": correct,
            "total": total,
            "score": score,
            "practice_type": "Aptitude",
        }
    )


@login_required
def company_technical_practice(request, company_id):
    company = get_object_or_404(
        PlacementCompany,
        id=company_id,
        is_active=True
    )

    session_key = f"company_technical_{company.id}"

    # STEP 1: Load questions
    if request.method == "GET":

        questions = list(
            TechnicalQuestion.objects.filter(
                companies=company
            ).order_by("?")[:10]
        )

        if not questions:
            messages.warning(
                request,
                "No technical questions are assigned to this company."
            )

            return redirect(
                "placement:company_detail",
                company_id=company.id
            )

        question_ids = [question.id for question in questions]

        request.session[session_key] = question_ids

        return render(
            request,
            "placement/company_technical_practice.html",
            {
                "company": company,
                "questions": questions,
            }
        )

    # STEP 2: Retrieve quiz questions from session
    question_ids = request.session.get(session_key, [])

    if not question_ids:
        messages.error(
            request,
            "Your quiz session has expired. Please start again."
        )

        return redirect(
            "placement:company_technical_practice",
            company_id=company.id
        )

    question_map = {
        question.id: question
        for question in TechnicalQuestion.objects.filter(
            id__in=question_ids,
            companies=company
        )
    }

    questions = [
        question_map[qid]
        for qid in question_ids
        if qid in question_map
    ]

    if not questions:
        messages.error(request, "No valid questions found.")

        return redirect(
            "placement:company_detail",
            company_id=company.id
        )

    # STEP 3: Validate answers
    correct = 0
    answers = {}

    for question in questions:

        selected = request.POST.get(
            f"question_{question.id}", ""
        ).upper()

        if selected not in ("A", "B", "C", "D"):
            selected = ""

        answers[question.id] = selected

        if selected == question.correct_answer:
            correct += 1

    # STEP 4: Calculate score
    total = len(questions)

    score = round(
        (correct / total) * 100, 2
    )

    # STEP 5: Save practice result
    PracticeResult.objects.create(
        student=request.user,
        company=company,
        practice_type="technical",
        total_questions=total,
        correct_answers=correct,
        score=score
    )

    # STEP 6: Prepare answer review
    review = [
        {
            "question": question,
            "selected": answers[question.id],
            "is_correct": (
                answers[question.id] == question.correct_answer
            ),
        }
        for question in questions
    ]

    # STEP 7: Clear completed quiz session
    request.session.pop(session_key, None)

    # STEP 8: Display result
    return render(
        request,
        "placement/company_practice_result.html",
        {
            "company": company,
            "review": review,
            "correct": correct,
            "total": total,
            "score": score,
            "practice_type": "Technical",
        }
    )


@login_required
def company_performance(request):
    results = PracticeResult.objects.filter(
        student=request.user,
        company__isnull=False
    ).select_related(
        "company"
    ).order_by("-attempted_at")

    total_attempts = results.count()

    average_score = (
        round(
            sum(item.score for item in results) / total_attempts,
            2
        )
        if total_attempts else 0
    )

    company_results = {}

    for result in results:
        name = result.company.name

        if name not in company_results:
            company_results[name] = {
                "attempts": 0,
                "total_score": 0,
                "best_score": 0,
            }

        company_results[name]["attempts"] += 1
        company_results[name]["total_score"] += result.score

        company_results[name]["best_score"] = max(
            company_results[name]["best_score"],
            result.score
        )

    for name, data in company_results.items():
        data["average_score"] = round(
            data["total_score"] / data["attempts"], 2
        )

    return render(
        request,
        "placement/company_performance.html",
        {
            "results": results,
            "total_attempts": total_attempts,
            "average_score": average_score,
            "company_results": company_results,
        }
    )

@login_required
def start_mock_interview(request):

    if request.method == "POST":

        category = request.POST.get("category")
        difficulty = request.POST.get("difficulty")

        valid_categories = [
            "HR", "Python", "SQL", "AI/ML", "Full Stack"
        ]

        valid_difficulties = [
            "Beginner", "Intermediate", "Advanced"
        ]

        if category not in valid_categories:
            messages.error(request, "Please select a valid interview category.")
            return render(request, "placement/mock_interview_setup.html")

        if difficulty not in valid_difficulties:
            messages.error(request, "Please select a valid difficulty level.")
            return render(request, "placement/mock_interview_setup.html")

        interview = MockInterview.objects.create(
            student=request.user,
            category=category,
            difficulty=difficulty,
            total_questions=5
        )

        try:
            question = generate_interview_question(
                category=category,
                difficulty=difficulty
            )

            interview.current_question = question
            interview.questions_asked = [question]
            interview.save()

            return redirect("placements:mock_interview_room", interview_id=interview.id)

        except Exception as e:
            print("MOCK INTERVIEW ERROR:", repr(e))

            interview.delete()

            messages.error(
                request,
                "Unable to generate an interview question. Check the VS Code terminal for details."
            )

    return render(request, "placement/mock_interview_setup.html")

@login_required
def submit_mock_interview_answer(request, interview_id):

    interview = get_object_or_404(
        MockInterview,
        id=interview_id,
        student=request.user
    )

    if request.method != "POST":
        return redirect("placements:mock_interview")

    student_answer = request.POST.get("student_answer", "").strip()

    if not student_answer:
        messages.error(request, "Please enter your answer.")
        return redirect(
            "placements:mock_interview_room",
            interview_id=interview.id
        )

    # Prevent submitting the same question more than once
    already_answered = interview.answers.filter(
        question=interview.current_question
    ).exists()

    if already_answered:
        messages.info(request, "You have already submitted this answer.")
        return redirect(
            "placements:mock_interview_room",
            interview_id=interview.id
        )

    try:
        feedback = evaluate_interview_answer(
            category=interview.category,
            difficulty=interview.difficulty,
            question=interview.current_question,
            student_answer=student_answer
        )

        # Extract score from Gemini's response
        match = re.search(
            r"Score:\s*(\d+(?:\.\d+)?)\s*(?:/\s*10)?",
            feedback,
            re.IGNORECASE
        )

        score = float(match.group(1)) if match else 0
        score = max(0, min(score, 10))

        InterviewAnswer.objects.create(
            interview=interview,
            question=interview.current_question,
            student_answer=student_answer,
            ai_feedback=feedback,
            score=score
        )

        interview.score = score
        interview.save()

        return redirect(
            "placements:mock_interview_room",
            interview_id=interview.id
        )

    except Exception as e:
        messages.error(
            request,
            "Unable to evaluate your answer. Please try again."
        )
        return redirect(
            "placements:mock_interview_room",
            interview_id=interview.id
        )

@login_required
def mock_interview_room(request, interview_id):

    interview = get_object_or_404(
        MockInterview,
        id=interview_id,
        student=request.user
    )

    latest_answer = interview.answers.filter(
        question=interview.current_question
    ).first()

    return render(
        request,
        "placement/mock_interview_room.html",
        {
            "interview": interview,
            "latest_answer": latest_answer
        }
    )

@login_required
def next_mock_interview_question(request, interview_id):

    interview = get_object_or_404(
        MockInterview,
        id=interview_id,
        student=request.user
    )

    if request.method != "POST":
        return redirect(
            "placements:mock_interview_room",
            interview_id=interview.id
        )

    # Check whether the current question has been answered
    answered = interview.answers.filter(
        question=interview.current_question
    ).exists()

    if not answered:
        messages.error(
            request,
            "Please submit your current answer first."
        )
        return redirect(
            "placements:mock_interview_room",
            interview_id=interview.id
        )

    # Check interview completion
    if interview.answers.count() >= interview.total_questions:
        interview.is_completed = True
        interview.save()

        return redirect(
            "placements:mock_interview_result",
            interview_id=interview.id
        )

    try:
        question = generate_interview_question(
            category=interview.category,
            difficulty=interview.difficulty,
            previous_questions=interview.questions_asked
        )

        interview.current_question = question
        interview.questions_asked.append(question)
        interview.save()

        return redirect(
            "placements:mock_interview_room",
            interview_id=interview.id
        )

    except Exception as e:
        print("NEXT QUESTION ERROR:", repr(e))

        messages.error(
            request,
            "Unable to generate the next question. Please try again later."
        )

        return redirect(
            "placements:mock_interview_room",
            interview_id=interview.id
        )

@login_required
def mock_interview_result(request, interview_id):

    interview = get_object_or_404(
        MockInterview,
        id=interview_id,
        student=request.user
    )

    answers = interview.answers.all().order_by("created_at")

    total_answered = answers.count()

    if total_answered < interview.total_questions:
        messages.warning(
            request,
            "Complete all interview questions to view your final result."
        )
        return redirect(
            "placements:mock_interview_room",
            interview_id=interview.id
        )

    total_score = sum(answer.score for answer in answers)

    average_score = (
        total_score / total_answered
        if total_answered else 0
    )

    percentage = (
        (total_score / (total_answered * 10)) * 100
        if total_answered else 0
    )

    interview.is_completed = True
    interview.score = total_score
    interview.save()

    context = {
        "interview": interview,
        "answers": answers,
        "total_answered": total_answered,
        "total_score": total_score,
        "average_score": round(average_score, 2),
        "percentage": round(percentage, 2),
    }

    return render(
        request,
        "placement/mock_interview_result.html",
        context
    )

@login_required
def mock_interview_history(request):

    interviews = MockInterview.objects.filter(
        student=request.user
    ).order_by("-created_at")

    interview_history = []

    for interview in interviews:

        answers = interview.answers.all()

        total_answered = answers.count()

        total_score = sum(
            answer.score for answer in answers
        )

        average_score = (
            total_score / total_answered
            if total_answered > 0 else 0
        )

        percentage = (
            (total_score / (total_answered * 10)) * 100
            if total_answered > 0 else 0
        )

        interview_history.append({
            "interview": interview,
            "total_answered": total_answered,
            "total_score": round(total_score, 2),
            "average_score": round(average_score, 2),
            "percentage": round(percentage, 2),
        })

    return render(
        request,
        "placement/mock_interview_history.html",
        {
            "interview_history": interview_history,
        }
    )

@login_required
def mock_interview_performance(request):

    interviews = MockInterview.objects.filter(
        student=request.user
    )

    total_attempts = interviews.count()

    completed_interviews = interviews.filter(
        is_completed=True
    ).count()

    in_progress = total_attempts - completed_interviews

    total_score = 0
    total_possible = 0

    category_performance = []

    categories = [
        "HR",
        "Python",
        "SQL",
        "AI/ML",
        "Full Stack"
    ]

    for category in categories:

        category_interviews = interviews.filter(
            category=category,
            is_completed=True
        )

        category_score = 0
        category_possible = 0
        category_count = category_interviews.count()

        for interview in category_interviews:

            answers = interview.answers.all()

            for answer in answers:
                category_score += answer.score
                category_possible += 10

        total_score += category_score
        total_possible += category_possible

        category_average = (
            (category_score / category_possible) * 100
            if category_possible else 0
        )

        category_performance.append({
            "category": category,
            "attempts": category_count,
            "average": round(category_average, 2),
        })

    overall_average = (
        (total_score / total_possible) * 100
        if total_possible else 0
    )

    context = {
        "total_attempts": total_attempts,
        "completed_interviews": completed_interviews,
        "in_progress": in_progress,
        "overall_average": round(overall_average, 2),
        "category_performance": category_performance,
    }

    return render(
        request,
        "placement/mock_interview_performance.html",
        context
    )

@login_required
def mock_interview_recommendations(request):

    categories = {
        "HR": [
            "Self Introduction",
            "Strengths and Weaknesses",
            "Career Goals",
            "Teamwork",
            "Problem Solving"
        ],

        "Python": [
            "Python Data Types",
            "Lists and Dictionaries",
            "Functions",
            "OOP Concepts",
            "Exception Handling"
        ],

        "SQL": [
            "SQL Queries",
            "Joins",
            "Normalization",
            "Primary and Foreign Keys",
            "Subqueries"
        ],

        "AI/ML": [
            "Machine Learning Basics",
            "Supervised Learning",
            "Unsupervised Learning",
            "Model Evaluation",
            "Neural Networks"
        ],

        "Full Stack": [
            "HTML and CSS",
            "JavaScript",
            "Python Django",
            "Database Integration",
            "Web Application Architecture"
        ]
    }

    recommendations = []

    for category, topics in categories.items():

        interviews = MockInterview.objects.filter(
            student=request.user,
            category=category,
            is_completed=True
        )

        scores = []

        for interview in interviews:
            for answer in interview.answers.all():
                scores.append(answer.score)

        if not scores:
            continue

        average = sum(scores) / len(scores)

        if average < 6:
            status = "Needs Improvement"
            suggestion = "Focus on the fundamentals and practise more questions."

        elif average < 8:
            status = "Good Progress"
            suggestion = "Revise important concepts and improve answer clarity."

        else:
            status = "Strong Performance"
            suggestion = "Continue practising advanced interview questions."

        recommendations.append({
            "category": category,
            "average": round(average, 2),
            "status": status,
            "suggestion": suggestion,
            "topics": topics
        })

    recommendations.sort(
        key=lambda item: item["average"]
    )

    return render(
        request,
        "placement/mock_interview_recommendations.html",
        {
            "recommendations": recommendations
        }
    )

@login_required
def placement_preparation_overview(request):

    student = request.user

    aptitude_results = PracticeResult.objects.filter(
        student=student,
        practice_type="aptitude"
    )

    technical_results = PracticeResult.objects.filter(
        student=student,
        practice_type="technical"
    )

    coding_submissions = CodeSubmission.objects.filter(
        student=student
    )

    accepted_submissions = coding_submissions.filter(
        status="accepted"
    )

    interviews = MockInterview.objects.filter(
        student=student
    )

    completed_interviews = interviews.filter(
        is_completed=True
    )

    interview_scores = []

    for interview in completed_interviews:
        answers = interview.answers.all()

        if answers.exists():
            interview_scores.extend(
                answer.score for answer in answers
            )

    context = {
        "aptitude_attempts": aptitude_results.count(),
        "aptitude_average": aptitude_results.aggregate(
            average=Avg("score")
        )["average"] or 0,

        "technical_attempts": technical_results.count(),
        "technical_average": technical_results.aggregate(
            average=Avg("score")
        )["average"] or 0,

        "coding_submissions": coding_submissions.count(),
        "accepted_submissions": accepted_submissions.count(),

        "total_interviews": interviews.count(),
        "completed_interviews": completed_interviews.count(),

        "interview_average": (
            sum(interview_scores) / len(interview_scores)
            if interview_scores else 0
        ),
    }

    return render(
        request,
        "placement/placement_preparation_overview.html",
        context
    )

from django.utils import timezone
from django.db.models import Sum

@login_required
def placement_goals(request):
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        category = request.POST.get("category")
        target_count = request.POST.get("target_count")
        target_date = request.POST.get("target_date")

        valid_categories = [
            "aptitude", "technical", "coding", "interview"
        ]

        try:
            target_count = int(target_count)
            parsed_date = date.fromisoformat(target_date)

            if not title:
                raise ValueError

            if category not in valid_categories:
                raise ValueError

            if target_count <= 0 or parsed_date < date.today():
                raise ValueError

            PlacementGoal.objects.create(
                student=request.user,
                title=title,
                category=category,
                target_count=target_count,
                target_date=parsed_date
            )

            messages.success(request, "Goal created successfully.")
            return redirect("placements:placement_goals")

        except (ValueError, TypeError):
            messages.error(request, "Please enter valid goal details.")

    goals = PlacementGoal.objects.filter(
        student=request.user
    ).order_by("-created_at")

    total_goals = goals.count()
    completed_goals = goals.filter(is_completed=True).count()
    pending_goals = total_goals - completed_goals

    total_targets = goals.aggregate(
        total=Sum("target_count")
    )["total"] or 0

    total_completed = goals.aggregate(
        total=Sum("completed_count")
    )["total"] or 0

    overall_progress = 0

    if total_targets > 0:
        overall_progress = round(
            (total_completed / total_targets) * 100
        )

    categories = [
        ("aptitude", "Aptitude"),
        ("technical", "Technical"),
        ("coding", "Coding"),
        ("interview", "Mock Interview"),
    ]

    category_progress = []

    for category_value, category_name in categories:
        category_goals = goals.filter(category=category_value)

        target = category_goals.aggregate(
            total=Sum("target_count")
        )["total"] or 0

        completed = category_goals.aggregate(
            total=Sum("completed_count")
        )["total"] or 0

        percentage = round((completed / target) * 100) if target else 0

        category_progress.append({
            "name": category_name,
            "target": target,
            "completed": completed,
            "percentage": percentage
        })

    context = {
        "goals": goals,
        "today": date.today(),
        "total_goals": total_goals,
        "completed_goals": completed_goals,
        "pending_goals": pending_goals,
        "overall_progress": overall_progress,
        "category_progress": category_progress,
    }

    return render(
        request,
        "placement/placement_goals.html",
        context
    )

@login_required
def update_goal_progress(request, goal_id):

    goal = get_object_or_404(
        PlacementGoal,
        id=goal_id,
        student=request.user
    )

    if request.method == "POST":

        try:
            completed_count = int(
                request.POST.get("completed_count", 0)
            )

            if completed_count < 0:
                raise ValueError

            if completed_count > goal.target_count:
                messages.error(
                    request,
                    "Completed count cannot exceed the target."
                )
            else:
                goal.completed_count = completed_count

                goal.is_completed = (
                    completed_count >= goal.target_count
                )

                goal.save()

                messages.success(
                    request,
                    "Goal progress updated successfully."
                )

        except (ValueError, TypeError):
            messages.error(
                request,
                "Please enter a valid completed count."
            )

    return redirect("placements:placement_goals")

from datetime import date
@login_required
def edit_placement_goal(request, goal_id):
    goal = get_object_or_404(
        PlacementGoal,
        id=goal_id,
        student=request.user
    )

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        category = request.POST.get("category")
        target_count = request.POST.get("target_count")
        target_date = request.POST.get("target_date")

        valid_categories = [
            "aptitude", "technical", "coding", "interview"
        ]

        try:
            target_count = int(target_count)
            parsed_date = date.fromisoformat(target_date)

            if not title:
                raise ValueError("Goal title is required.")

            if category not in valid_categories:
                raise ValueError("Select a valid category.")

            if target_count <= 0:
                raise ValueError("Target count must be greater than zero.")

            if target_count < goal.completed_count:
                raise ValueError(
                    "Target count cannot be less than completed progress."
                )

            goal.title = title
            goal.category = category
            goal.target_count = target_count
            goal.target_date = parsed_date
            goal.is_completed = goal.completed_count >= target_count
            goal.save()

            messages.success(request, "Goal updated successfully.")
            return redirect("placements:placement_goals")

        except (ValueError, TypeError):
            messages.error(request, "Please enter valid goal details.")

    return render(
        request,
        "placement/placement_goal_edit.html",
        {"goal": goal}
    )


@login_required
def delete_placement_goal(request, goal_id):
    if request.method == "POST":
        goal = get_object_or_404(
            PlacementGoal,
            id=goal_id,
            student=request.user
        )
        goal.delete()
        messages.success(request, "Goal deleted successfully.")

    return redirect("placements:placement_goals")