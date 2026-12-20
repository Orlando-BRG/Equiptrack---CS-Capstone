from datetime import date, timedelta
from decimal import Decimal

import pytest

from tracker.models import Client, EquipmentItem, Location, Project

TODAY = date(2026, 11, 16)


@pytest.fixture
def location(db):
    client = Client.objects.create(name="Test Client")
    project = Project.objects.create(client=client, name="Test", start_date=TODAY, quoted_margin_percent=Decimal("20.00"))
    return Location.objects.create(project=project, store_name="Store 1", opening_date=TODAY + timedelta(days=30))


def make_item(location, days_until_due, status="ordered", cost="80.00", sell="100.00", qty=1):
    return EquipmentItem.objects.create(
        location=location, manufacturer="Maker", model_number="M1", quantity=qty,
        unit_cost=Decimal(cost), unit_sell_price=Decimal(sell),
        required_delivery_date=TODAY + timedelta(days=days_until_due), status=status,
    )


def test_item_past_due_and_not_shipped_is_late(location):
    assert make_item(location, -1).risk_level(today=TODAY) == "late"


def test_item_due_within_14_days_is_at_risk(location):
    assert make_item(location, 14).risk_level(today=TODAY) == "at_risk"


def test_item_due_in_15_days_is_ok(location):
    assert make_item(location, 15).risk_level(today=TODAY) == "ok"


def test_shipped_item_is_never_at_risk(location):
    assert make_item(location, -5, status="shipped").risk_level(today=TODAY) == "ok"


def test_actual_margin_is_calculated_from_items(location):
    make_item(location, 30, cost="80.00", sell="100.00", qty=2)  # cost 160, sell 200
    project = location.project
    assert project.actual_margin_percent() == Decimal("20.00")
    assert project.margin_difference() == Decimal("0.00")


def test_project_with_no_items_has_zero_margin(location):
    assert location.project.actual_margin_percent() == Decimal("0")
