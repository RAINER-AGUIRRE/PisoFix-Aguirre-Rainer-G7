
from django.db.models import Count, Q

from .models import PC


def visible_pcs_for(user):
    """Owners see all PCs; technicians see only their own PCs."""
    pcs = PC.objects.all()

    if not user.is_owner:
        pcs = pcs.filter(created_by=user)

    return pcs


def status_counts(user):
    """Return PC counts visible to the specified user."""
    pcs = visible_pcs_for(user)

    return pcs.aggregate(
        total=Count("pk"),
        working=Count("pk", filter=Q(status=PC.Status.WORKING)),
        attention=Count("pk", filter=Q(status=PC.Status.ATTENTION)),
        repair=Count("pk", filter=Q(status=PC.Status.REPAIR)),
    )


def warning_pcs(user):
    """Return visible non-working PCs, with repair PCs first."""
    return (
        visible_pcs_for(user)
        .exclude(status=PC.Status.WORKING)
        .order_by("-status", "name")
    )
