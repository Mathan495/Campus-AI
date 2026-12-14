from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError, transaction
from collections import defaultdict
from decimal import Decimal
from django.db.models import Sum
from django.views.decorators.http import require_POST
from .email_service import send_academic_notification
from .models import SemesterRecord, SubjectResult, Subject, InternalAssessment
from .forms import SubjectResultForm
from .utils import calculate_cgpa, classify_student
from django.core.exceptions import ValidationError
from .assessment_forms import InternalAssessmentForm

# Create your views here.

@login_required
@require_POST
def send_performance_email(request):

    student = request.user

    # Get student's internal assessment records
    assessments = InternalAssessment.objects.filter(
        semester__student=student
    )

    totals = assessments.aggregate(
        obtained=Sum('marks_obtained'),
        maximum=Sum('maximum_marks')
    )

    obtained = totals['obtained'] or Decimal('0')
    maximum = totals['maximum'] or Decimal('0')

    if maximum <= 0:
        messages.error(
            request,
            'Add internal assessment records before requesting an email.'
        )
        return redirect('academics:student_performance')

    # Calculate internal percentage
    internal_percentage = round(
        (obtained / maximum) * 100,
        2
    )

    # Calculate CGPA
    cgpa = calculate_cgpa(student)

    # Get performance classification
    performance_data = classify_student(
        cgpa,
        internal_percentage
    )

    # Extract category from dictionary or string
    if isinstance(performance_data, dict):
        performance_category = performance_data.get('category', '')
    else:
        performance_category = performance_data

    performance_category = str(
        performance_category
    ).strip().lower()

    # Validate category
    if performance_category not in ['high', 'medium', 'low']:
        messages.error(
            request,
            'Unable to identify your academic performance category.'
        )
        return redirect('academics:student_performance')

    # Check student email
    if not student.email:
        messages.error(
            request,
            'Your registered email address is missing.'
        )
        return redirect('academics:student_performance')

    try:
        # Send category-specific email
        sent = send_academic_notification(
            student,
            performance_category,
            internal_percentage,
            cgpa
        )

        if sent:
            messages.success(
                request,
                f'{performance_category.title()} performance email '
                'sent successfully!'
            )
        else:
            messages.error(
                request,
                'Email was not sent. Please check your email service.'
            )

    except Exception:
        import logging
        logging.exception(
            'CampusAI academic performance email error'
        )

        messages.error(
            request,
            'Email sending failed. Check the VS Code terminal.'
        )

    return redirect('academics:student_performance')


@login_required
def academic_dashboard(request):

    profile = request.user.student_profile

    semesters = SemesterRecord.objects.filter(
        student=request.user
    ).prefetch_related('subject_results')

    context = {
        'semesters': semesters,
        'cgpa': calculate_cgpa(request.user),
        'profile': profile,
    }

    return render(request, 'academics/academic_dashboard.html', context)



@login_required
def add_subject_result(request):

    profile = request.user.student_profile

    selected_semester = request.GET.get(
        'semester',
        request.POST.get('semester', '1')
    )

    try:
        semester_number = int(selected_semester)

        if semester_number not in range(1, 9):
            raise ValueError

    except (ValueError, TypeError):
        messages.error(request, 'Invalid semester selected.')
        return redirect('academics:add_result')

    subjects = Subject.objects.filter(
        department=profile.department,
        semester_number=semester_number,
        regulation='R2021'
    ).order_by('subject_code')

    form = SubjectResultForm(
        request.POST or None,
        department=profile.department,
        semester_number=semester_number
    )

    subject_options = [
        {
            'id': subject.id,
            'code': subject.subject_code,
            'name': subject.subject_name,
            'credits': str(subject.credits)
        }
        for subject in subjects
    ]

    if request.method == 'POST' and form.is_valid():

        try:
            with transaction.atomic():

                semester, created = SemesterRecord.objects.get_or_create(
                    student=request.user,
                    semester_number=semester_number,
                    defaults={
                        'academic_year': '2026-2027'
                    }
                )

                result = form.save(commit=False)
                result.semester = semester
                result.save()

            messages.success(
                request,
                'Your subject result was saved successfully!'
            )

            return redirect(
                'academics:semester_detail',
                semester_id=semester.id
            )

        except IntegrityError:
            messages.error(
                request,
                'This subject result may already exist in this semester.'
            )

    context = {
        'form': form,
        'semester_choices': SemesterRecord.SEMESTER_CHOICES,
        'selected_semester': semester_number,
        'subject_options': subject_options,
    }

    return render(
        request,
        'academics/add_result.html',
        context
    )


@login_required
def semester_detail(request, semester_id):

    semester = get_object_or_404(
        SemesterRecord,
        id=semester_id,
        student=request.user
    )

    results = semester.subject_results.all()

    sgpa = semester.calculate_sgpa()

    cgpa = calculate_cgpa(request.user)

    context = {
        'semester': semester,
        'results': results,
        'sgpa': sgpa,
        'cgpa': cgpa,
    }

    return render(
        request,
        'academics/semester_detail.html',
        context
    )


@login_required
def internal_assessment_view(request, semester_id):

    semester = get_object_or_404(
        SemesterRecord,
        id=semester_id,
        student=request.user
    )

    profile = request.user.student_profile

    assessments = InternalAssessment.objects.filter(
        semester=semester
    ).select_related('subject')

    form = InternalAssessmentForm(
        request.POST or None,
        department=profile.department,
        semester=semester
    )

    if request.method == 'POST' and form.is_valid():

        assessment = form.save(commit=False)
        assessment.semester = semester

        try:
            with transaction.atomic():

                assessment.full_clean()
                assessment.save()

            messages.success(
                request,
                'Internal assessment saved successfully!'
            )

            return redirect(
                'academics:internal_assessments',
                semester_id=semester.id
            )

        except ValidationError as error:

            for field, errors in error.message_dict.items():
                for error_message in errors:
                    form.add_error(field, error_message)

    context = {
        'semester': semester,
        'form': form,
        'assessments': assessments,
    }

    return render(
        request,
        'academics/internal_assessments.html',
        context
    )


@login_required
def assessment_analytics(request, semester_id):

    semester = get_object_or_404(
        SemesterRecord,
        id=semester_id,
        student=request.user
    )

    assessments = InternalAssessment.objects.filter(
        semester=semester
    ).select_related('subject')

    # Subject-wise analysis
    subject_data = defaultdict(
        lambda: {
            'code': '',
            'name': '',
            'obtained': Decimal('0'),
            'maximum': Decimal('0'),
            'count': 0,
        }
    )

    # Assessment-type analysis
    type_data = defaultdict(
        lambda: {
            'obtained': Decimal('0'),
            'maximum': Decimal('0'),
            'count': 0,
        }
    )

    for item in assessments:

        subject_key = item.subject_id

        subject = subject_data[subject_key]

        subject['code'] = item.subject.subject_code
        subject['name'] = item.subject.subject_name
        subject['obtained'] += item.marks_obtained
        subject['maximum'] += item.maximum_marks
        subject['count'] += 1

        assessment_type = item.assessment_type

        type_summary = type_data[assessment_type]

        type_summary['obtained'] += item.marks_obtained
        type_summary['maximum'] += item.maximum_marks
        type_summary['count'] += 1

    # Calculate subject percentages
    subject_results = []

    for subject in subject_data.values():

        percentage = (
            subject['obtained'] /
            subject['maximum'] * 100
        )

        percentage = round(percentage, 2)

        subject['percentage'] = percentage

        if percentage >= 75:
            subject['category'] = 'High'

        elif percentage >= 50:
            subject['category'] = 'Medium'

        else:
            subject['category'] = 'Low'

        subject_results.append(subject)

    # Sort subjects by performance
    subject_results.sort(
        key=lambda x: x['percentage'],
        reverse=True
    )

    # Calculate overall percentage
    total_obtained = sum(
        (x['obtained'] for x in subject_data.values()),
        Decimal('0')
    )

    total_maximum = sum(
        (x['maximum'] for x in subject_data.values()),
        Decimal('0')
    )

    overall_percentage = (
        round(total_obtained / total_maximum * 100, 2)
        if total_maximum > 0
        else Decimal('0')
    )

    if overall_percentage >= 75:
        overall_category = 'High'

    elif overall_percentage >= 50:
        overall_category = 'Medium'

    else:
        overall_category = 'Low'

    # Assessment type summaries
    type_results = []

    for key, value in type_data.items():

        percentage = (
            round(value['obtained'] / value['maximum'] * 100, 2)
            if value['maximum'] > 0
            else Decimal('0')
        )

        type_results.append({
            'name': dict(
                InternalAssessment.ASSESSMENT_CHOICES
            ).get(key, key),
            'obtained': value['obtained'],
            'maximum': value['maximum'],
            'count': value['count'],
            'percentage': percentage,
        })

    highest_subject = (
        subject_results[0]
        if subject_results else None
    )

    lowest_subject = (
        subject_results[-1]
        if subject_results else None
    )

    context = {
        'semester': semester,
        'overall_percentage': overall_percentage,
        'overall_category': overall_category,
        'subject_results': subject_results,
        'type_results': type_results,
        'total_assessments': assessments.count(),
        'total_subjects': len(subject_results),
        'highest_subject': highest_subject,
        'lowest_subject': lowest_subject,
    }

    return render(
        request,
        'academics/assessment_analytics.html',
        context
    )


@login_required
def student_performance_view(request):

    student = request.user

    # Retrieve all internal assessments of this student
    assessments = InternalAssessment.objects.filter(
        semester__student=student
    ).select_related('subject', 'semester')

    # Calculate overall internal performance
    totals = assessments.aggregate(
        obtained=Sum('marks_obtained'),
        maximum=Sum('maximum_marks')
    )

    total_obtained = totals['obtained'] or Decimal('0')
    total_maximum = totals['maximum'] or Decimal('0')

    internal_percentage = (
        total_obtained / total_maximum * 100
        if total_maximum > 0
        else Decimal('0')
    )

    internal_percentage = round(internal_percentage, 2)

    # Calculate overall CGPA
    cgpa = calculate_cgpa(student)

    # Classification
    if total_maximum > 0:
        performance = classify_student(
            cgpa,
            internal_percentage
        )
    else:
        performance = {
            'category': 'Not Evaluated',
            'level': 'Insufficient Data',
            'message': (
                'Add internal assessment records to generate '
                'your academic performance classification.'
            ),
            'color': 'secondary'
        }

    # Subject-wise performance
    subject_summary = []

    for subject_id in assessments.values_list(
        'subject_id',
        flat=True
    ).distinct():

        subject_assessments = assessments.filter(
            subject_id=subject_id
        )

        subject_totals = subject_assessments.aggregate(
            obtained=Sum('marks_obtained'),
            maximum=Sum('maximum_marks')
        )

        obtained = subject_totals['obtained'] or Decimal('0')
        maximum = subject_totals['maximum'] or Decimal('0')

        percentage = (
            round(obtained / maximum * 100, 2)
            if maximum > 0
            else Decimal('0')
        )

        subject = subject_assessments.first().subject

        if percentage < 50:
            category = 'Low'
        elif percentage < 75:
            category = 'Medium'
        else:
            category = 'High'

        subject_summary.append({
            'code': subject.subject_code,
            'name': subject.subject_name,
            'percentage': percentage,
            'category': category
        })

    subject_summary.sort(
        key=lambda item: item['percentage']
    )

    context = {
        'cgpa': cgpa,
        'internal_percentage': internal_percentage,
        'total_assessments': assessments.count(),
        'total_obtained': total_obtained,
        'total_maximum': total_maximum,
        'performance': performance,
        'subject_summary': subject_summary,
    }

    return render(
        request,
        'academics/student_performance.html',
        context
    )
