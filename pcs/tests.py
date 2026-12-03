from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import PC

User = get_user_model()
PASSWORD = "Str0ng-pass-123"


def pc_data(**overrides):
    data = {"name": "PC-01", "processor": "Intel Core i5-12400F", "ram_gb": 16, "storage": "512 GB SSD"}
    data.update(overrides)
    return data


def make_pc(user, **overrides):
    values = pc_data(**overrides)
    return PC.objects.create(created_by=user, **values)


class PCTestBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user("boss", "boss@example.com", PASSWORD, first_name="Bea", last_name="Cruz", role="owner")
        cls.tech = User.objects.create_user("tek", "tek@example.com", PASSWORD, first_name="Tom", last_name="Lim", role="technician")
        cls.tech2 = User.objects.create_user("tek2", "tek2@example.com", PASSWORD, first_name="Tia", last_name="Sy", role="technician")


class AccessTests(PCTestBase):
    def test_logged_out_users_are_sent_to_login(self):
        pc = make_pc(self.tech)
        urls = [
            reverse("pcs:list"),
            reverse("pcs:create"),
            reverse("pcs:detail", args=[pc.pk]),
            reverse("pcs:edit", args=[pc.pk]),
            reverse("pcs:delete", args=[pc.pk]),
        ]
        for url in urls:
            r = self.client.get(url)
            self.assertRedirects(r, f"{reverse('accounts:login')}?next={url}", msg_prefix=url)


class CreateReadTests(PCTestBase):
    def test_create_links_pc_to_user_and_defaults_to_working(self):
        self.client.force_login(self.tech)
        r = self.client.post(reverse("pcs:create"), pc_data(gpu="GTX 1650", purchase_date="2024-05-01"), follow=True)
        pc = PC.objects.get(name="PC-01")
        self.assertRedirects(r, pc.get_absolute_url())
        self.assertEqual(pc.created_by, self.tech)
        self.assertEqual(pc.status, PC.Status.WORKING)
        self.assertContains(r, "PC-01 was added.")

    def test_status_cannot_be_set_on_create(self):
        self.client.force_login(self.tech)
        self.client.post(reverse("pcs:create"), pc_data(status="repair"))
        self.assertEqual(PC.objects.get().status, PC.Status.WORKING)

    def test_required_fields(self):
        self.client.force_login(self.tech)
        r = self.client.post(reverse("pcs:create"), {})
        for field in ("name", "processor", "ram_gb", "storage"):
            self.assertIn(field, r.context["form"].errors)
        self.assertContains(r, "The PC was not saved")
        self.assertFalse(PC.objects.exists())

    def test_ram_must_be_in_range(self):
        self.client.force_login(self.tech)
        for bad in (0, 513, -4):
            r = self.client.post(reverse("pcs:create"), pc_data(ram_gb=bad))
            self.assertIn("ram_gb", r.context["form"].errors, bad)

    def test_future_purchase_date_rejected(self):
        self.client.force_login(self.tech)
        tomorrow = (timezone.localdate() + timedelta(days=1)).isoformat()
        r = self.client.post(reverse("pcs:create"), pc_data(purchase_date=tomorrow))
        self.assertIn("purchase_date", r.context["form"].errors)

    def test_pc_name_unique_ignoring_case(self):
        make_pc(self.owner, name="PC-01")
        self.client.force_login(self.tech)
        r = self.client.post(reverse("pcs:create"), pc_data(name="pc-01"))
        self.assertIn("name", r.context["form"].errors)
        self.assertEqual(PC.objects.count(), 1)

    def test_database_enforces_unique_name(self):
        make_pc(self.owner, name="PC-01")
        with self.assertRaises(IntegrityError), transaction.atomic():
            make_pc(self.owner, name="pc-01")

    def test_name_whitespace_is_cleaned(self):
        self.client.force_login(self.tech)
        self.client.post(reverse("pcs:create"), pc_data(name="  PC   07 "))
        self.assertTrue(PC.objects.filter(name="PC 07").exists())

    def test_everyone_can_view_every_pc(self):
        pc = make_pc(self.tech)
        self.client.force_login(self.tech2)
        self.assertContains(self.client.get(pc.get_absolute_url()), "PC-01")
        self.assertContains(self.client.get(reverse("pcs:list")), "PC-01")

    def test_list_search_and_status_filter(self):
        make_pc(self.owner, name="PC-01")
        make_pc(self.owner, name="PC-02", status="repair", processor="AMD Ryzen 5")
        self.client.force_login(self.owner)
        r = self.client.get(reverse("pcs:list"), {"q": "ryzen"})
        self.assertEqual([p.name for p in r.context["page"]], ["PC-02"])
        r = self.client.get(reverse("pcs:list"), {"status": "working"})
        self.assertEqual([p.name for p in r.context["page"]], ["PC-01"])

    def test_list_is_paginated(self):
        for i in range(12):
            make_pc(self.owner, name=f"PC-{i:02d}")
        self.client.force_login(self.owner)
        r = self.client.get(reverse("pcs:list"))
        self.assertEqual(len(r.context["page"]), 10)
        r = self.client.get(reverse("pcs:list"), {"page": 2})
        self.assertEqual(len(r.context["page"]), 2)

    def test_empty_state(self):
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(reverse("pcs:list")), "No PCs yet")

    def test_missing_pc_is_404(self):
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(reverse("pcs:detail", args=[999])).status_code, 404)


class UpdateDeleteTests(PCTestBase):
    def test_technician_edits_own_pc(self):
        pc = make_pc(self.tech)
        self.client.force_login(self.tech)
        r = self.client.post(reverse("pcs:edit", args=[pc.pk]), pc_data(ram_gb=32, status="attention"), follow=True)
        pc.refresh_from_db()
        self.assertEqual((pc.ram_gb, pc.status), (32, "attention"))
        self.assertContains(r, "was updated")

    def test_technician_cannot_edit_someone_elses_pc(self):
        pc = make_pc(self.tech)
        self.client.force_login(self.tech2)
        self.assertEqual(self.client.get(reverse("pcs:edit", args=[pc.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("pcs:edit", args=[pc.pk]), pc_data(ram_gb=64)).status_code, 403)
        pc.refresh_from_db()
        self.assertEqual(pc.ram_gb, 16)

    def test_owner_edits_any_pc(self):
        pc = make_pc(self.tech)
        self.client.force_login(self.owner)
        self.client.post(reverse("pcs:edit", args=[pc.pk]), pc_data(ram_gb=64, status="repair"))
        pc.refresh_from_db()
        self.assertEqual((pc.ram_gb, pc.status), (64, "repair"))

    def test_edit_keeps_own_name_but_blocks_another_pcs_name(self):
        make_pc(self.owner, name="PC-02")
        pc = make_pc(self.tech, name="PC-01")
        self.client.force_login(self.tech)
        ok = self.client.post(reverse("pcs:edit", args=[pc.pk]), pc_data(name="PC-01", status="working"))
        self.assertEqual(ok.status_code, 302)
        bad = self.client.post(reverse("pcs:edit", args=[pc.pk]), pc_data(name="pc-02", status="working"))
        self.assertIn("name", bad.context["form"].errors)

    def test_only_owner_can_delete(self):
        pc = make_pc(self.tech)
        self.client.force_login(self.tech)
        self.assertEqual(self.client.get(reverse("pcs:delete", args=[pc.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("pcs:delete", args=[pc.pk])).status_code, 403)
        self.assertTrue(PC.objects.filter(pk=pc.pk).exists())

    def test_owner_deletes_with_confirmation(self):
        pc = make_pc(self.tech)
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(reverse("pcs:delete", args=[pc.pk])), "Delete PC-01?")
        self.assertTrue(PC.objects.filter(pk=pc.pk).exists())
        r = self.client.post(reverse("pcs:delete", args=[pc.pk]), follow=True)
        self.assertRedirects(r, reverse("pcs:list"))
        self.assertFalse(PC.objects.filter(pk=pc.pk).exists())
        self.assertContains(r, "PC-01 was deleted.")

    def test_deleting_a_user_keeps_their_pcs(self):
        pc = make_pc(self.tech)
        self.tech.delete()
        pc.refresh_from_db()
        self.assertIsNone(pc.created_by)

    def test_buttons_follow_role(self):
        pc = make_pc(self.tech)
        self.client.force_login(self.tech)
        r = self.client.get(pc.get_absolute_url())
        self.assertContains(r, reverse("pcs:edit", args=[pc.pk]))
        self.assertNotContains(r, reverse("pcs:delete", args=[pc.pk]))
        self.client.force_login(self.tech2)
        r = self.client.get(pc.get_absolute_url())
        self.assertNotContains(r, reverse("pcs:edit", args=[pc.pk]))
        self.client.force_login(self.owner)
        r = self.client.get(pc.get_absolute_url())
        self.assertContains(r, reverse("pcs:delete", args=[pc.pk]))


class DashboardTests(PCTestBase):
    def test_tiles_count_real_pcs_on_both_dashboards(self):
        make_pc(self.owner, name="A")
        make_pc(self.owner, name="B", status="attention")
        make_pc(self.owner, name="C", status="repair")
        make_pc(self.owner, name="D", status="repair")
        for user, url in ((self.owner, "accounts:owner_dashboard"), (self.tech, "accounts:technician_dashboard")):
            self.client.force_login(user)
            counts = self.client.get(reverse(url)).context["counts"]
            self.assertEqual(counts, {"total": 4, "working": 1, "attention": 1, "repair": 2})

    def test_warnings_list_non_working_pcs_repair_first(self):
        make_pc(self.owner, name="Fine")
        make_pc(self.owner, name="Hot", status="attention")
        make_pc(self.owner, name="Broken", status="repair")
        self.client.force_login(self.owner)
        r = self.client.get(reverse("accounts:owner_dashboard"))
        self.assertEqual([p.name for p in r.context["warnings"]], ["Broken", "Hot"])
        self.assertNotContains(r, "Fine</strong>")

    def test_dashboard_empty_states(self):
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(reverse("accounts:owner_dashboard")), "No PCs yet")
        make_pc(self.owner)
        self.assertContains(self.client.get(reverse("accounts:owner_dashboard")), "Your only PC is working.")
