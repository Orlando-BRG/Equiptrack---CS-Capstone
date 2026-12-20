from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone

AT_RISK_DAYS = 14


class Client(models.Model):
    name = models.CharField(max_length=200, unique=True)
    contact_name = models.CharField(max_length=200, blank=True)
    contact_email = models.EmailField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Project(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name="projects")
    name = models.CharField(max_length=200)
    start_date = models.DateField()
    quoted_margin_percent = models.DecimalField(max_digits=5, decimal_places=2)

    class Meta:
        ordering = ["-start_date"]
        permissions = [("view_margin_report", "Can view the margin report")]

    def __str__(self):
        return f"{self.client.name} - {self.name}"

    def total_cost(self):
        return sum((item.line_cost() for item in EquipmentItem.objects.filter(location__project=self)), Decimal("0"))

    def total_sell(self):
        return sum((item.line_sell() for item in EquipmentItem.objects.filter(location__project=self)), Decimal("0"))

    def actual_margin_percent(self):
        sell = self.total_sell()
        if sell == 0:
            return Decimal("0")
        return ((sell - self.total_cost()) / sell * 100).quantize(Decimal("0.01"))

    def margin_difference(self):
        return self.actual_margin_percent() - self.quoted_margin_percent


class Location(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="locations")
    store_name = models.CharField(max_length=200)
    address = models.CharField(max_length=300, blank=True)
    opening_date = models.DateField()

    class Meta:
        ordering = ["opening_date"]

    def __str__(self):
        return self.store_name


class EquipmentItem(models.Model):
    class Status(models.TextChoices):
        ORDERED = "ordered", "Ordered"
        SHIPPED = "shipped", "Shipped"
        DELIVERED = "delivered", "Delivered"
        INSTALLED = "installed", "Installed"

    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name="items")
    manufacturer = models.CharField(max_length=200)
    model_number = models.CharField(max_length=100)
    description = models.CharField(max_length=200, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)
    unit_sell_price = models.DecimalField(max_digits=10, decimal_places=2)
    required_delivery_date = models.DateField(db_index=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ORDERED, db_index=True)

    class Meta:
        ordering = ["required_delivery_date"]

    def __str__(self):
        return f"{self.manufacturer} {self.model_number}"

    def line_cost(self):
        return self.unit_cost * self.quantity

    def line_sell(self):
        return self.unit_sell_price * self.quantity

    def risk_level(self, today=None):
        """Returns 'late', 'at_risk', or 'ok'."""
        today = today or timezone.localdate()
        if self.status != self.Status.ORDERED:
            return "ok"  # already shipped, delivered, or installed
        if self.required_delivery_date < today:
            return "late"
        if self.required_delivery_date <= today + timedelta(days=AT_RISK_DAYS):
            return "at_risk"
        return "ok"


class StatusChange(models.Model):
    item = models.ForeignKey(EquipmentItem, on_delete=models.CASCADE, related_name="status_changes")
    old_status = models.CharField(max_length=20)
    new_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-changed_at"]

    def __str__(self):
        return f"{self.item}: {self.old_status} -> {self.new_status}"


class Note(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="notes")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Note on {self.project} by {self.author}"
