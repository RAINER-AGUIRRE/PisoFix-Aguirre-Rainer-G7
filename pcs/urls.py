from django.urls import path

from . import views

app_name = "pcs"

urlpatterns = [
    path("", views.pc_list, name="list"),
    path("new/", views.pc_create, name="create"),
    path("<int:pk>/", views.pc_detail, name="detail"),
    path("<int:pk>/edit/", views.pc_edit, name="edit"),
    path("<int:pk>/delete/", views.pc_delete, name="delete"),
]
