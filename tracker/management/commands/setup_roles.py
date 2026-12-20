from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

MODELS = ["client", "project", "location", "equipmentitem", "statuschange", "note"]

ROLES = {
    "Project Manager": (
        [f"{action}_{model}" for model in MODELS for action in ("add", "change", "delete", "view")]
        + ["view_margin_report"]
    ),
    "Account Manager": [f"view_{model}" for model in MODELS] + ["add_note", "view_margin_report"],
    "View Only": [f"view_{model}" for model in MODELS],
}


class Command(BaseCommand):
    help = "Creates the three EquipTrack roles and gives each one its permissions."

    def handle(self, *args, **options):
        for role_name, codenames in ROLES.items():
            group, _ = Group.objects.get_or_create(name=role_name)
            perms = Permission.objects.filter(content_type__app_label="tracker", codename__in=codenames)
            group.permissions.set(perms)
            self.stdout.write(self.style.SUCCESS(f"{role_name}: {perms.count()} permissions"))
