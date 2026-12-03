from django.db.models import Count, Q

from .models import PC


def status_counts():
    """Numbers for the four dashboard tiles."""
    data = PC.objects.aggregate(
        total=Count("pk"),
        working=Count("pk", filter=Q(status=PC.Status.WORKING)),
        attention=Count("pk", filter=Q(status=PC.Status.ATTENTION)),
        repair=Count("pk", filter=Q(status=PC.Status.REPAIR)),
    )
    return data


def warning_pcs():
    """PCs that are not working, with the ones under repair first."""
    return (
        PC.objects.exclude(status=PC.Status.WORKING)
        .order_by("-status", "name")  # 'repair' > 'attention' alphabetically
    )
