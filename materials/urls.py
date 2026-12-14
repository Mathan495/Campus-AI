
from django.urls import path
from . import views

app_name = 'materials'

urlpatterns = [

    path(
        '',
        views.learning_materials_view,
        name='learning_materials'
    ),

    path(
        'upload/',
        views.upload_material_view,
        name='upload_material'
    ),

    path(
        'preview/<int:material_id>/',
        views.preview_material,
        name='preview_material'
    ),

    path(
        'download/<int:material_id>/',
        views.download_material,
        name='download_material'
    ),

]
