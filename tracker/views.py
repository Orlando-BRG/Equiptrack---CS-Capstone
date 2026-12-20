from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import EquipmentItemForm, LocationForm, NoteForm, ProjectForm
from .models import EquipmentItem, Location, Project, StatusChange


@login_required
def dashboard(request):
    open_items = EquipmentItem.objects.filter(status=EquipmentItem.Status.ORDERED).select_related(
        "location__project__client"
    )
    late = [item for item in open_items if item.risk_level() == "late"]
    at_risk = [item for item in open_items if item.risk_level() == "at_risk"]
    return render(request, "tracker/dashboard.html", {"late": late, "at_risk": at_risk})


@permission_required("tracker.view_project", raise_exception=True)
def project_list(request):
    projects = Project.objects.select_related("client")
    return render(request, "tracker/project_list.html", {"projects": projects})


@permission_required("tracker.view_project", raise_exception=True)
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    history = StatusChange.objects.filter(item__location__project=project).select_related(
        "item__location", "changed_by"
    )[:10]
    return render(request, "tracker/project_detail.html", {
        "project": project,
        "locations": project.locations.prefetch_related("items"),
        "note_form": NoteForm(),
        "statuses": EquipmentItem.Status.choices,
        "history": history,
    })


@permission_required("tracker.add_project", raise_exception=True)
def project_create(request):
    form = ProjectForm(request.POST or None)
    if form.is_valid():
        project = form.save()
        messages.success(request, "Project created.")
        return redirect("project_detail", pk=project.pk)
    return render(request, "tracker/form.html", {"form": form, "title": "New project"})


@permission_required("tracker.add_location", raise_exception=True)
def location_create(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    form = LocationForm(request.POST or None)
    if form.is_valid():
        location = form.save(commit=False)
        location.project = project
        location.save()
        messages.success(request, "Location added.")
        return redirect("project_detail", pk=project.pk)
    return render(request, "tracker/form.html", {"form": form, "title": f"New location for {project}"})


@permission_required("tracker.add_equipmentitem", raise_exception=True)
def item_create(request, location_pk):
    location = get_object_or_404(Location, pk=location_pk)
    form = EquipmentItemForm(request.POST or None)
    if form.is_valid():
        item = form.save(commit=False)
        item.location = location
        item.save()
        messages.success(request, "Equipment item added.")
        return redirect("project_detail", pk=location.project.pk)
    return render(request, "tracker/form.html", {"form": form, "title": f"New item for {location}"})


@permission_required("tracker.change_equipmentitem", raise_exception=True)
def item_edit(request, pk):
    item = get_object_or_404(EquipmentItem, pk=pk)
    old_status = item.status
    form = EquipmentItemForm(request.POST or None, instance=item)
    if form.is_valid():
        item = form.save()
        if item.status != old_status:
            # Status changed through the edit form: keep the history complete.
            StatusChange.objects.create(
                item=item, old_status=old_status, new_status=item.status, changed_by=request.user
            )
        messages.success(request, "Equipment item updated.")
        return redirect("project_detail", pk=item.location.project.pk)
    return render(request, "tracker/form.html", {"form": form, "title": f"Edit {item}"})


@require_POST
@permission_required("tracker.change_equipmentitem", raise_exception=True)
def item_status_update(request, pk):
    item = get_object_or_404(EquipmentItem, pk=pk)
    new_status = request.POST.get("status")
    if new_status in EquipmentItem.Status.values and new_status != item.status:
        StatusChange.objects.create(item=item, old_status=item.status, new_status=new_status, changed_by=request.user)
        item.status = new_status
        item.save()
        messages.success(request, f"{item} is now {item.get_status_display()}.")
    return redirect("project_detail", pk=item.location.project.pk)


@require_POST
@permission_required("tracker.add_note", raise_exception=True)
def note_create(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    form = NoteForm(request.POST)
    if form.is_valid():
        note = form.save(commit=False)
        note.project = project
        note.author = request.user
        note.save()
        messages.success(request, "Note added.")
    return redirect("project_detail", pk=project.pk)


@permission_required("tracker.view_margin_report", raise_exception=True)
def margin_report(request):
    projects = Project.objects.select_related("client")
    return render(request, "tracker/margin_report.html", {"projects": projects})


def health(request):
    """Health Endpoint Monitoring: checks that the app and the database respond."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return JsonResponse({"status": "ok", "database": "ok"})
    except Exception:
        return JsonResponse({"status": "error", "database": "unreachable"}, status=503)
