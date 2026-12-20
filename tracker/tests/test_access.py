import pytest
from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.urls import reverse

from tracker.models import EquipmentItem, StatusChange


@pytest.fixture
def data(db):
    call_command("load_sample_data")
    return EquipmentItem.objects.first()


def login_as(client, username):
    client.force_login(User.objects.get(username=username))


# (role user, page name, expected HTTP status)
PAGE_ACCESS = [
    ("pm_demo", "project_create", 200),
    ("am_demo", "project_create", 403),
    ("viewer_demo", "project_create", 403),
    ("pm_demo", "margin_report", 200),
    ("am_demo", "margin_report", 200),
    ("viewer_demo", "margin_report", 403),
    ("viewer_demo", "project_list", 200),
]


@pytest.mark.parametrize("username,url_name,expected", PAGE_ACCESS)
def test_each_role_sees_only_allowed_pages(client, data, username, url_name, expected):
    login_as(client, username)
    assert client.get(reverse(url_name)).status_code == expected


def test_logged_out_user_is_sent_to_login(client, data):
    response = client.get(reverse("dashboard"))
    assert response.status_code == 302
    assert "/accounts/login/" in response.url


@pytest.mark.parametrize("username,expected", [("pm_demo", 302), ("am_demo", 403), ("viewer_demo", 403)])
def test_only_project_manager_can_change_status(client, data, username, expected):
    login_as(client, username)
    response = client.post(reverse("item_status_update", args=[data.pk]), {"status": "shipped"})
    assert response.status_code == expected


def test_status_change_is_saved_in_history(client, data):
    login_as(client, "pm_demo")
    client.post(reverse("item_status_update", args=[data.pk]), {"status": "shipped"})
    data.refresh_from_db()
    assert data.status == "shipped"
    assert StatusChange.objects.filter(item=data, new_status="shipped").count() == 1


def test_account_manager_can_add_note_but_viewer_cannot(client, data):
    project = data.location.project
    login_as(client, "am_demo")
    assert client.post(reverse("note_create", args=[project.pk]), {"text": "Called the vendor"}).status_code == 302
    login_as(client, "viewer_demo")
    assert client.post(reverse("note_create", args=[project.pk]), {"text": "Hi"}).status_code == 403


def test_health_page_works_without_login(client, db):
    response = client.get(reverse("health"))
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_dashboard_shows_late_and_at_risk_sample_items(client, data):
    login_as(client, "viewer_demo")
    response = client.get(reverse("dashboard"))
    assert response.status_code == 200
    assert len(response.context["late"]) == 1
    assert len(response.context["at_risk"]) == 4


def test_status_change_from_edit_form_is_also_saved_in_history(client, data):
    login_as(client, "pm_demo")
    form = {
        "manufacturer": data.manufacturer, "model_number": data.model_number,
        "description": data.description, "quantity": data.quantity,
        "unit_cost": data.unit_cost, "unit_sell_price": data.unit_sell_price,
        "required_delivery_date": data.required_delivery_date, "status": "delivered",
    }
    assert client.post(reverse("item_edit", args=[data.pk]), form).status_code == 302
    assert StatusChange.objects.filter(item=data, old_status="ordered", new_status="delivered").exists()


def test_project_page_shows_status_history(client, data):
    login_as(client, "pm_demo")
    client.post(reverse("item_status_update", args=[data.pk]), {"status": "shipped"})
    page = client.get(reverse("project_detail", args=[data.location.project.pk])).content.decode()
    assert "Status history" in page
    assert "pm_demo" in page


def test_forbidden_page_explains_the_403(client, data):
    login_as(client, "viewer_demo")
    response = client.get(reverse("margin_report"))
    assert response.status_code == 403
    assert "Access denied" in response.content.decode()
