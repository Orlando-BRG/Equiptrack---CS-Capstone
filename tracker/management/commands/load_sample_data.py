from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone

from tracker.models import Client, EquipmentItem, Location, Project

# All names and prices below are FICTIONAL sample data.
EQUIPMENT = [
    ("Frostline", "RF-48", "Reach-in refrigerator", Decimal("2850.00"), Decimal("3420.00")),
    ("BlueFlame", "FR-40", "40 lb gas fryer", Decimal("1290.00"), Decimal("1610.00")),
    ("Steelworks", "WT-72", "Stainless work table", Decimal("410.00"), Decimal("560.00")),
    ("IceCo", "IM-500", "Ice machine, 500 lb", Decimal("3975.00"), Decimal("4690.00")),
]

USERS = [
    ("pm_demo", "Project Manager"),
    ("am_demo", "Account Manager"),
    ("viewer_demo", "View Only"),
]


class Command(BaseCommand):
    help = "Loads fictional sample data and three demo users (password: Demo-Pass-2026)."

    def handle(self, *args, **options):
        call_command("setup_roles")
        today = timezone.localdate()

        for username, role in USERS:
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password("Demo-Pass-2026")
                user.save()
            user.groups.set([Group.objects.get(name=role)])

        client, _ = Client.objects.get_or_create(
            name="Sunny Side Grill (fictional)",
            defaults={"contact_name": "Alex Rivera", "contact_email": "alex@example.com"},
        )
        project, _ = Project.objects.get_or_create(
            client=client, name="2027 New Store Rollout",
            defaults={"start_date": today - timedelta(days=30), "quoted_margin_percent": Decimal("18.00")},
        )

        # Three stores: one opening soon, one in a few weeks, one later.
        # Relative to today this gives 1 late item, 4 at-risk items (one exactly
        # 14 days out), and the rest on track, so the dashboard is never empty.
        stores = [("Store #101 - Lancaster", 5), ("Store #102 - York", 18), ("Store #103 - Reading", 60)]
        for store_name, days_out in stores:
            location, _ = Location.objects.get_or_create(
                project=project, store_name=store_name,
                defaults={"opening_date": today + timedelta(days=days_out)},
            )
            if location.items.exists():
                continue
            for i, (maker, model, desc, cost, sell) in enumerate(EQUIPMENT):
                EquipmentItem.objects.create(
                    location=location, manufacturer=maker, model_number=model, description=desc,
                    quantity=2 if i == 2 else 1, unit_cost=cost, unit_sell_price=sell,
                    required_delivery_date=location.opening_date - timedelta(days=7 - i * 3),
                    status=EquipmentItem.Status.SHIPPED if i == 3 else EquipmentItem.Status.ORDERED,
                )

        self.stdout.write(self.style.SUCCESS("Sample data loaded."))
