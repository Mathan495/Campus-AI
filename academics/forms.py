
from django import forms
from .models import Subject, SubjectResult


class SubjectResultForm(forms.ModelForm):

    subject = forms.ModelChoiceField(
        queryset=Subject.objects.none(),
        empty_label="-- Select Subject --",
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'id_subject'
        })
    )

    class Meta:
        model = SubjectResult

        fields = [
            'subject',
            'marks',
            'grade'
        ]

        widgets = {
            'marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter examination marks',
                'min': '0',
                'max': '100',
                'step': '0.01'
            }),

            'grade': forms.Select(attrs={
                'class': 'form-control'
            })
        }

    def __init__(
        self,
        *args,
        department=None,
        semester_number=None,
        **kwargs
    ):

        super().__init__(*args, **kwargs)

        if department and semester_number:
            self.fields['subject'].queryset = Subject.objects.filter(
                department=department,
                semester_number=semester_number,
                regulation='R2021'
            )

    def clean_marks(self):

        marks = self.cleaned_data.get('marks')

        if marks is not None and not 0 <= marks <= 100:
            raise forms.ValidationError(
                "Marks must be between 0 and 100."
            )

        return marks

    def save(self, commit=True):

        result = super().save(commit=False)

        subject = self.cleaned_data['subject']

        result.subject = subject
        result.subject_code = subject.subject_code
        result.subject_name = subject.subject_name
        result.credits = subject.credits

        if commit:
            result.save()

        return result
