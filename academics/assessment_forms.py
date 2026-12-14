
from django import forms
from .models import InternalAssessment, Subject


class InternalAssessmentForm(forms.ModelForm):

    class Meta:
        model = InternalAssessment

        fields = [
            'subject',
            'assessment_type',
            'marks_obtained',
            'maximum_marks',
            'assessment_date',
            'remarks',
        ]

        widgets = {
            'subject': forms.Select(attrs={
                'class': 'form-control'
            }),

            'assessment_type': forms.Select(attrs={
                'class': 'form-control'
            }),

            'marks_obtained': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter obtained marks',
                'min': '0',
                'step': '0.01'
            }),

            'maximum_marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter maximum marks',
                'min': '0.01',
                'step': '0.01'
            }),

            'assessment_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Optional remarks'
            }),
        }

    def __init__(self, *args, department=None,
                 semester=None, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields['subject'].queryset = Subject.objects.none()

        if department and semester:
            self.fields['subject'].queryset = Subject.objects.filter(
                department=department,
                semester_number=semester.semester_number,
                regulation='R2021'
            ).order_by('subject_code')

    def clean(self):

        cleaned_data = super().clean()

        marks = cleaned_data.get('marks_obtained')
        maximum = cleaned_data.get('maximum_marks')
        subject = cleaned_data.get('subject')

        if marks is not None and maximum is not None:

            if maximum <= 0:
                self.add_error(
                    'maximum_marks',
                    'Maximum marks must be greater than zero.'
                )

            elif marks > maximum:
                self.add_error(
                    'marks_obtained',
                    'Obtained marks cannot exceed maximum marks.'
                )

        if subject and self.fields['subject'].queryset is not None:
            if not self.fields['subject'].queryset.filter(
                pk=subject.pk
            ).exists():
                self.add_error(
                    'subject',
                    'Select a valid subject for this semester.'
                )

        return cleaned_data
