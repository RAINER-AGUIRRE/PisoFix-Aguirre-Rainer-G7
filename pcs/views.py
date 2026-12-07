
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from .forms import PCForm
from .models import PC


def visible_pcs_for(user):
    """
    Owners can see all PC records.
    Technicians can see only their own PC records.
    """
    pcs = PC.objects.select_related("created_by")

    if not user.is_owner:
        pcs = pcs.filter(created_by=user)

    return pcs


@login_required
@require_GET
def pc_list(request):
    pcs = visible_pcs_for(request.user)

    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")

    if q:
        pcs = pcs.filter(
            Q(name__icontains=q)
            | Q(processor__icontains=q)
            | Q(operating_system__icontains=q)
        )

    if status in PC.Status.values:
        pcs = pcs.filter(status=status)

    page = Paginator(pcs, 10).get_page(request.GET.get("page"))

    for pc in page:
        pc.editable = pc.can_be_edited_by(request.user)

    query = request.GET.copy()
    query.pop("page", None)

    return render(
        request,
        "pcs/pc_list.html",
        {
            "page": page,
            "q": q,
            "status": status,
            "statuses": PC.Status.choices,
            "querystring": query.urlencode(),
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def pc_create(request):
    form = PCForm(
        request.POST if request.method == "POST" else None
    )

    if request.method == "POST":
        if form.is_valid():
            pc = form.save(commit=False)
            pc.created_by = request.user
            pc.save()

            messages.success(request, f"{pc.name} was added.")
            return redirect(pc)

        messages.error(
            request,
            "The PC was not saved. Fix the highlighted fields and try again.",
        )

    return render(
        request,
        "pcs/pc_form.html",
        {
            "form": form,
            "mode": "create",
        },
    )


@login_required
@require_GET
def pc_detail(request, pk):
    pc = get_object_or_404(
        visible_pcs_for(request.user),
        pk=pk,
    )

    return render(
        request,
        "pcs/pc_detail.html",
        {
            "pc": pc,
            "can_edit": pc.can_be_edited_by(request.user),
            "can_delete": pc.can_be_deleted_by(request.user),
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def pc_edit(request, pk):
    pc = get_object_or_404(
        visible_pcs_for(request.user),
        pk=pk,
    )

    if not pc.can_be_edited_by(request.user):
        raise PermissionDenied

    is_post = request.method == "POST"

    form = PCForm(
        request.POST if is_post else None,
        instance=pc,
        include_status=True,
    )

    if is_post:
        if form.is_valid():
            pc = form.save()

            messages.success(request, f"{pc.name} was updated.")
            return redirect(pc)

        messages.error(
            request,
            "The changes were not saved. Fix the highlighted fields and try again.",
        )

    return render(
        request,
        "pcs/pc_form.html",
        {
            "form": form,
            "mode": "edit",
            "pc": pc,
        },
    )


@login_required
@require_http_methods(["GET", "POST"])
def pc_delete(request, pk):
    pc = get_object_or_404(
        visible_pcs_for(request.user),
        pk=pk,
    )

    if not pc.can_be_deleted_by(request.user):
        raise PermissionDenied

    if request.method == "POST":
        name = pc.name
        pc.delete()

        messages.success(request, f"{name} was deleted.")
        return redirect("pcs:list")

    return render(
        request,
        "pcs/pc_confirm_delete.html",
        {
            "pc": pc,
        },
    )
