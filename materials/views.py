from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.shortcuts import render, redirect

from .forms import LearningMaterialForm
from .models import LearningMaterial
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404

# Create your views here.

@login_required
def learning_materials_view(request):

    student = request.user

    materials = LearningMaterial.objects.select_related(
        'subject'
    ).all()

    # Restrict students to their department
    if not is_material_manager(student):

        try:
            department = student.student_profile.department

            materials = materials.filter(
                subject__department=department
            )

        except AttributeError:
            materials = materials.none()

    # Regulation filter
    selected_regulation = request.GET.get('regulation', '')

    if selected_regulation in ['R2021', 'R2025']:
        materials = materials.filter(
            subject__regulation=selected_regulation
        )
    elif selected_regulation:
        materials = materials.none()

    # Semester filter
    selected_semester = request.GET.get('semester', '')

    if selected_semester:

        if selected_semester.isdigit() and 1 <= int(selected_semester) <= 8:
            materials = materials.filter(
                subject__semester_number=int(selected_semester)
            )
        else:
            materials = materials.none()

    context = {
        'materials': materials,
        'selected_semester': selected_semester,
        'selected_regulation': selected_regulation,
        'can_upload_material': is_material_manager(student),
    }

    return render(
        request,
        'academics/learning_materials.html',
        context
    )


def is_material_manager(user):
    return user.is_staff or user.groups.filter(
        name='Faculty'
    ).exists()


@login_required
@user_passes_test(is_material_manager)
def upload_material_view(request):

    if request.method == 'POST':
        form = LearningMaterialForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            material = form.save(commit=False)
            material.uploaded_by = request.user
            material.save()

            messages.success(
                request,
                'Learning material uploaded successfully!'
            )

            return redirect('materials:learning_materials')

    else:
        form = LearningMaterialForm()

    return render(
        request,
        'academics/upload_material.html',
        {'form': form}
    )


@login_required
def preview_material(request, material_id):

    material = get_object_or_404(
        LearningMaterial,
        id=material_id
    )

    # Restrict students to their own department
    if not is_material_manager(request.user):

        try:
            department = request.user.student_profile.department

            if material.subject.department != department:
                raise Http404

        except AttributeError:
            raise Http404

    if not material.file:
        raise Http404

    try:
        file_handle = material.file.open('rb')

        return FileResponse(
            file_handle,
            content_type='application/pdf',
            as_attachment=False,
            filename=material.file.name.split('/')[-1]
        )

    except (OSError, ValueError):
        raise Http404


@login_required
def download_material(request, material_id):

    material = get_object_or_404(
        LearningMaterial,
        id=material_id
    )

    # Restrict students to their own department
    if not is_material_manager(request.user):

        try:
            department = request.user.student_profile.department

            if material.subject.department != department:
                raise Http404

        except AttributeError:
            raise Http404

    if not material.file:
        raise Http404

    try:
        file_handle = material.file.open('rb')

        return FileResponse(
            file_handle,
            content_type='application/pdf',
            as_attachment=True,
            filename=material.file.name.split('/')[-1]
        )

    except (OSError, ValueError):
        raise Http404
