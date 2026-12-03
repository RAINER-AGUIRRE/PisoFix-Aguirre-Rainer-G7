from django import forms
from django.utils import timezone

from .models import PC


class PCForm(forms.ModelForm):
    class Meta:
        model = PC
        fields = ("name", "processor", "ram_gb", "storage", "gpu", "operating_system", "purchase_date", "status", "notes")
        widgets = {
            "purchase_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, include_status=False, **kwargs):
        super().__init__(*args, **kwargs)
        # New PCs always start as Working. Status can be changed when editing.
        if not include_status:
            del self.fields["status"]
        self.fields["ram_gb"].widget.attrs.update({"min": 1, "max": 512})

    def clean_name(self):
        name = " ".join(self.cleaned_data["name"].split())
        clash = PC.objects.filter(name__iexact=name).exclude(pk=self.instance.pk)
        if clash.exists():
            raise forms.ValidationError("A PC with this name already exists. Use a different name.")
        return name

    def clean_purchase_date(self):
        date = self.cleaned_data.get("purchase_date")
        if date and date > timezone.localdate():
            raise forms.ValidationError("The purchase date can't be in the future.")
        return date
