from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("projects/", views.project_list, name="project_list"),
    path("projects/new/", views.project_create, name="project_create"),
    path("projects/<int:pk>/", views.project_detail, name="project_detail"),
    path("projects/<int:project_pk>/locations/new/", views.location_create, name="location_create"),
    path("projects/<int:project_pk>/notes/new/", views.note_create, name="note_create"),
    path("locations/<int:location_pk>/items/new/", views.item_create, name="item_create"),
    path("items/<int:pk>/edit/", views.item_edit, name="item_edit"),
    path("items/<int:pk>/status/", views.item_status_update, name="item_status_update"),
    path("reports/margins/", views.margin_report, name="margin_report"),
    path("health/", views.health, name="health"),
]
