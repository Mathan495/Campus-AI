
from django.urls import path
from . import views

app_name = 'academics'

urlpatterns = [

    path(
        'dashboard/',
        views.academic_dashboard,
        name='dashboard'
    ),

    path(
        'add-result/',
        views.add_subject_result,
        name='add_result'
    ),

    path(
        'semester/<int:semester_id>/',
        views.semester_detail,
        name='semester_detail'
    ),
    path(
        'semester/<int:semester_id>/',
        views.semester_detail,
        name='semester_detail'
    ),
    path(
    'semester/<int:semester_id>/assessments/',
    views.internal_assessment_view,
    name='internal_assessments'
),
path(
    'semester/<int:semester_id>/analytics/',
    views.assessment_analytics,
    name='assessment_analytics'
),
path(
    'performance/',
    views.student_performance_view,
    name='student_performance'
),
path(
    'send-performance-email/',
    views.send_performance_email,
    name='send_performance_email'
),
]
