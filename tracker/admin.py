from django.contrib import admin

from .models import Client, EquipmentItem, Location, Project, StatusChange


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ["name", "contact_name", "contact_email"]
    search_fields = ["name"]


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["name", "client", "start_date", "quoted_margin_percent"]
    list_filter = ["client"]


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ["store_name", "project", "opening_date"]
    list_filter = ["project"]


@admin.register(EquipmentItem)
class EquipmentItemAdmin(admin.ModelAdmin):
    list_display = ["manufacturer", "model_number", "location", "quantity", "status", "required_delivery_date"]
    list_filter = ["status", "location__project"]
    search_fields = ["manufacturer", "model_number"]


@admin.register(StatusChange)
class StatusChangeAdmin(admin.ModelAdmin):
    list_display = ["item", "old_status", "new_status", "changed_by", "changed_at"]
