
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

from .models import StudentProfile


class StudentRegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    college_name = forms.CharField(max_length=200)

    department = forms.ChoiceField(
        choices=StudentProfile.DEPARTMENT_CHOICES
    )

    current_year = forms.ChoiceField(
        choices=StudentProfile.YEAR_CHOICES
    )

    parent_email = forms.EmailField(required=False)

    parent_phone = forms.CharField(
        max_length=15,
        required=False
    )

    class Meta:
        model = User

        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2',
        ]

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "This email is already registered."
            )

        return email

    def save(self, commit=True):
        user = super().save(commit=False)

        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']

        if commit:
            user.save()

            StudentProfile.objects.create(
                user=user,
                college_name=self.cleaned_data['college_name'],
                department=self.cleaned_data['department'],
                current_year=int(self.cleaned_data['current_year']),
                parent_email=self.cleaned_data['parent_email'] or None,
                parent_phone=self.cleaned_data['parent_phone']
            )

        return user
