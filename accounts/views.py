from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User

from .forms import StudentRegistrationForm

# Create your views here.
def home_view(request):
    return render(request, 'index.html')

def register_view(request):

    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            messages.success(
                request,
                'Your account has been created successfully. Please log in.'
            )

            return redirect('accounts:login')

    else:
        form = StudentRegistrationForm()

    return render(request, 'register.html', {'form': form})


def login_view(request):

    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':

        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')

        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            user = None

        authenticated_user = None

        if user:
            authenticated_user = authenticate(
                request,
                username=user.username,
                password=password
            )

        if authenticated_user is not None:

            login(request, authenticated_user)

            return redirect('accounts:dashboard')

        messages.error(
            request,
            'Invalid email address or password.'
        )
        if user.is_superuser:
            return redirect("admin:dashboard")

        return redirect("accounts:dashboard")

    return render(request, 'login.html')


@login_required
def dashboard_view(request):
    # Redirect administrators to Django Admin
    if request.user.is_superuser:
        return redirect("admin:index")

    # Check whether the student profile exists
    if not hasattr(request.user, "student_profile"):

        messages.error(
            request,
            "Your student profile is missing. "
            "Please contact the administrator."
        )

        return redirect("home")

    profile = request.user.student_profile

    context = {
    'student': request.user,
    'profile': profile,
    'display_name': (
        request.user.get_full_name().strip()
        or request.user.username
    ),
}
    return render(request, 'dashboard.html', context)


@login_required
def logout_view(request):

    if request.method == 'POST':
        logout(request)
        return redirect('accounts:login')

    return redirect('accounts:dashboard')
