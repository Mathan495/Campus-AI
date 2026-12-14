
from decimal import Decimal, ROUND_HALF_UP


def calculate_cgpa(student):

    results = []

    semester_records = student.semester_records.all()

    for semester in semester_records:

        semester_results = semester.subject_results.exclude(
            grade__in=['RA', 'SA', 'W']
        )

        results.extend(semester_results)

    total_credits = Decimal('0')
    total_points = Decimal('0')

    for result in results:

        credits = result.credits
        grade_point = Decimal(str(result.grade_point))

        total_credits += credits
        total_points += credits * grade_point

    if total_credits == 0:
        return Decimal('0.00')

    cgpa = total_points / total_credits

    return cgpa.quantize(
        Decimal('0.01'),
        rounding=ROUND_HALF_UP
    )


from decimal import Decimal


# CampusAI configurable performance thresholds

HIGH_CGPA = Decimal('7.50')
MEDIUM_CGPA = Decimal('5.00')

HIGH_INTERNAL = Decimal('75.00')
MEDIUM_INTERNAL = Decimal('50.00')


def classify_student(cgpa, internal_percentage):

    cgpa = Decimal(str(cgpa or 0))
    internal_percentage = Decimal(
        str(internal_percentage or 0)
    )

    if (
        cgpa < MEDIUM_CGPA
        or internal_percentage < MEDIUM_INTERNAL
    ):
        return {
            'category': 'Low',
            'level': 'Priority Support',
            'message': (
                'Your academic performance needs immediate attention. '
                'Follow a structured study plan and seek faculty support.'
            ),
            'color': 'danger'
        }

    elif (
        cgpa < HIGH_CGPA
        or internal_percentage < HIGH_INTERNAL
    ):
        return {
            'category': 'Medium',
            'level': 'Needs Improvement',
            'message': (
                'Your performance is progressing. Focus on weaker '
                'subjects and improve your internal assessment scores.'
            ),
            'color': 'warning'
        }

    else:
        return {
            'category': 'High',
            'level': 'Good Performance',
            'message': (
                'Your academic performance is good. Maintain consistency '
                'and continue preparing for placements.'
            ),
            'color': 'success'
        }
