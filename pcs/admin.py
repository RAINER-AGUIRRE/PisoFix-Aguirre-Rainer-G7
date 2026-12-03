from django.contrib import admin

from .models import PC


@admin.register(PC)
class PCAdmin(admin.ModelAdmin):
    list_display = ("name", "processor", "ram_gb", "status", "created_by", "updated_at")
    list_filter = ("status",)
    search_fields = ("name", "processor")
