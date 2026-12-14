
from django import forms
from .models import LearningMaterial
from academics.models import Subject


class LearningMaterialForm(forms.ModelForm):

    department = forms.ChoiceField(
        choices=Subject._meta.get_field('department').choices,
        label='Department'
    )

    regulation = forms.ChoiceField(
        choices=[
            ('R2021', 'Regulation 2021'),
            ('R2025', 'Regulation 2025'),
        ],
        label='Regulation'
    )

    semester_number = forms.ChoiceField(
        choices=Subject._meta.get_field('semester_number').choices,
        label='Semester'
    )

    subject = forms.ModelChoiceField(
        queryset=Subject.objects.none(),
        label='Subject'
    )

    class Meta:
        model = LearningMaterial
        fields = [
            'subject',
            'title',
            'description',
            'file',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter material title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter material description'
            }),
            'file': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,application/pdf'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['department'].widget.attrs.update({
            'class': 'form-control',
            'id': 'id_department'
        })

        self.fields['regulation'].widget.attrs.update({
            'class': 'form-control',
            'id': 'id_regulation'
        })

        self.fields['semester_number'].widget.attrs.update({
            'class': 'form-control',
            'id': 'id_semester_number'
        })

        self.fields['subject'].widget.attrs.update({
            'class': 'form-control',
            'id': 'id_subject'
        })

        # Make all subjects available for client-side filtering.
        self.fields['subject'].queryset = Subject.objects.all().order_by(
            'subject_code'
        )

    def clean_file(self):
        uploaded_file = self.cleaned_data.get('file')

        if uploaded_file:
            if not uploaded_file.name.lower().endswith('.pdf'):
                raise forms.ValidationError(
                    'Only PDF files are allowed.'
                )

            if uploaded_file.size > 10 * 1024 * 1024:
                raise forms.ValidationError(
                    'PDF file size must not exceed 10 MB.'
                )

        return uploaded_file

    def clean(self):
        cleaned_data = super().clean()

        department = cleaned_data.get('department')
        regulation = cleaned_data.get('regulation')
        semester_number = cleaned_data.get('semester_number')
        subject = cleaned_data.get('subject')

        if subject:
            if (
                str(subject.department) != str(department)
                or str(subject.regulation) != str(regulation)
                or str(subject.semester_number) != str(semester_number)
            ):
                raise forms.ValidationError(
                    'Selected subject does not match the chosen '
                    'department, regulation and semester.'
                )

        return cleaned_data
