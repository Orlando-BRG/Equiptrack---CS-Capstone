from django import forms

from .models import EquipmentItem, Location, Note, Project


class BootstrapForm(forms.ModelForm):
    """Adds Bootstrap CSS classes to every field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-select" if isinstance(field.widget, forms.Select) else "form-control"
            field.widget.attrs["class"] = css


class DateInput(forms.DateInput):
    input_type = "date"


class ProjectForm(BootstrapForm):
    class Meta:
        model = Project
        fields = ["client", "name", "start_date", "quoted_margin_percent"]
        widgets = {"start_date": DateInput()}


class LocationForm(BootstrapForm):
    class Meta:
        model = Location
        fields = ["store_name", "address", "opening_date"]
        widgets = {"opening_date": DateInput()}


class EquipmentItemForm(BootstrapForm):
    class Meta:
        model = EquipmentItem
        fields = [
            "manufacturer", "model_number", "description", "quantity",
            "unit_cost", "unit_sell_price", "required_delivery_date", "status",
        ]
        widgets = {"required_delivery_date": DateInput()}


class NoteForm(BootstrapForm):
    class Meta:
        model = Note
        fields = ["text"]
        widgets = {"text": forms.Textarea(attrs={"rows": 2})}
