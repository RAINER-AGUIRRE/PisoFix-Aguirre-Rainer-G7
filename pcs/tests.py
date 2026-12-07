
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import Client, TestCase, override_settings
from django.urls import path, reverse
from django.utils import timezone

from .models import PC


User = get_user_model()
PASSWORD = "Str0ng-pass-123"


def pc_data(**overrides):
    data = {
        "name": "PC-01",
        "processor": "Intel Core i5-12400F",
        "ram_gb": 16,
        "storage": "512 GB SSD",
    }
    data.update(overrides)
    return data


def make_pc(user, **overrides):
    values = pc_data(**overrides)
    return PC.objects.create(created_by=user, **values)


class PCTestBase(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user(
            "boss",
            "boss@example.com",
            PASSWORD,
            first_name="Bea",
            last_name="Cruz",
            role="owner",
        )

        cls.tech = User.objects.create_user(
            "tek",
            "tek@example.com",
            PASSWORD,
            first_name="Tom",
            last_name="Lim",
            role="technician",
        )

        cls.tech2 = User.objects.create_user(
            "tek2",
            "tek2@example.com",
            PASSWORD,
            first_name="Tia",
            last_name="Sy",
            role="technician",
        )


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
            response = self.client.get(url)

            self.assertRedirects(
                response,
                f"{reverse('accounts:login')}?next={url}",
                msg_prefix=url,
            )


class CreateReadTests(PCTestBase):

    def test_create_links_pc_to_user_and_defaults_to_working(self):
        self.client.force_login(self.tech)

        response = self.client.post(
            reverse("pcs:create"),
            pc_data(
                gpu="GTX 1650",
                purchase_date="2024-05-01",
            ),
            follow=True,
        )

        pc = PC.objects.get(name="PC-01")

        self.assertRedirects(response, pc.get_absolute_url())
        self.assertEqual(pc.created_by, self.tech)
        self.assertEqual(pc.status, PC.Status.WORKING)
        self.assertContains(response, "PC-01 was added.")

    def test_status_cannot_be_set_on_create(self):
        self.client.force_login(self.tech)

        self.client.post(
            reverse("pcs:create"),
            pc_data(status="repair"),
        )

        self.assertEqual(
            PC.objects.get().status,
            PC.Status.WORKING,
        )

    def test_required_fields(self):
        self.client.force_login(self.tech)

        response = self.client.post(
            reverse("pcs:create"),
            {},
        )

        for field in ("name", "processor", "ram_gb", "storage"):
            self.assertIn(field, response.context["form"].errors)

        self.assertContains(response, "The PC was not saved")
        self.assertFalse(PC.objects.exists())

    def test_ram_must_be_in_range(self):
        self.client.force_login(self.tech)

        for bad_value in (0, 513, -4):
            response = self.client.post(
                reverse("pcs:create"),
                pc_data(ram_gb=bad_value),
            )

            self.assertIn(
                "ram_gb",
                response.context["form"].errors,
                bad_value,
            )

    def test_future_purchase_date_rejected(self):
        self.client.force_login(self.tech)

        tomorrow = (
            timezone.localdate() + timedelta(days=1)
        ).isoformat()

        response = self.client.post(
            reverse("pcs:create"),
            pc_data(purchase_date=tomorrow),
        )

        self.assertIn(
            "purchase_date",
            response.context["form"].errors,
        )

    def test_pc_name_unique_ignoring_case(self):
        make_pc(self.owner, name="PC-01")

        self.client.force_login(self.tech)

        response = self.client.post(
            reverse("pcs:create"),
            pc_data(name="pc-01"),
        )

        self.assertIn(
            "name",
            response.context["form"].errors,
        )

        self.assertEqual(PC.objects.count(), 1)

    def test_database_enforces_unique_name(self):
        make_pc(self.owner, name="PC-01")

        with self.assertRaises(IntegrityError), transaction.atomic():
            make_pc(self.owner, name="pc-01")

    def test_name_whitespace_is_cleaned(self):
        self.client.force_login(self.tech)

        self.client.post(
            reverse("pcs:create"),
            pc_data(name="  PC   07 "),
        )

        self.assertTrue(
            PC.objects.filter(name="PC 07").exists()
        )

    def test_technician_can_only_view_own_pcs(self):
        own_pc = make_pc(
            self.tech,
            name="TECH-OWN",
        )

        other_pc = make_pc(
            self.tech2,
            name="TECH-OTHER",
        )

        self.client.force_login(self.tech)

        own_response = self.client.get(
            own_pc.get_absolute_url()
        )

        self.assertEqual(own_response.status_code, 200)
        self.assertContains(own_response, "TECH-OWN")

        other_response = self.client.get(
            other_pc.get_absolute_url()
        )

        self.assertEqual(other_response.status_code, 404)

        list_response = self.client.get(
            reverse("pcs:list")
        )

        self.assertContains(list_response, "TECH-OWN")
        self.assertNotContains(list_response, "TECH-OTHER")

    def test_owner_can_view_all_technician_pcs(self):
        make_pc(self.tech, name="TECH-ONE")
        make_pc(self.tech2, name="TECH-TWO")

        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("pcs:list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "TECH-ONE")
        self.assertContains(response, "TECH-TWO")

    def test_list_search_and_status_filter(self):
        make_pc(self.owner, name="PC-01")

        make_pc(
            self.owner,
            name="PC-02",
            status="repair",
            processor="AMD Ryzen 5",
        )

        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("pcs:list"),
            {"q": "ryzen"},
        )

        self.assertEqual(
            [pc.name for pc in response.context["page"]],
            ["PC-02"],
        )

        response = self.client.get(
            reverse("pcs:list"),
            {"status": "working"},
        )

        self.assertEqual(
            [pc.name for pc in response.context["page"]],
            ["PC-01"],
        )

    def test_list_is_paginated(self):
        for i in range(12):
            make_pc(
                self.owner,
                name=f"PC-{i:02d}",
            )

        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("pcs:list")
        )

        self.assertEqual(len(response.context["page"]), 10)

        response = self.client.get(
            reverse("pcs:list"),
            {"page": 2},
        )

        self.assertEqual(len(response.context["page"]), 2)

    def test_empty_state(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("pcs:list")
        )

        self.assertContains(response, "No PCs yet")

    def test_missing_pc_is_404(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("pcs:detail", args=[999])
        )

        self.assertEqual(response.status_code, 404)


class UpdateDeleteTests(PCTestBase):

    def test_technician_edits_own_pc(self):
        pc = make_pc(self.tech)

        self.client.force_login(self.tech)

        response = self.client.post(
            reverse("pcs:edit", args=[pc.pk]),
            pc_data(ram_gb=32, status="attention"),
            follow=True,
        )

        pc.refresh_from_db()

        self.assertEqual(
            (pc.ram_gb, pc.status),
            (32, "attention"),
        )

        self.assertContains(response, "was updated")

    def test_technician_cannot_edit_someone_elses_pc(self):
        pc = make_pc(self.tech)

        self.client.force_login(self.tech2)

        get_response = self.client.get(
            reverse("pcs:edit", args=[pc.pk])
        )

        self.assertEqual(get_response.status_code, 404)

        post_response = self.client.post(
            reverse("pcs:edit", args=[pc.pk]),
            pc_data(ram_gb=64),
        )

        self.assertEqual(post_response.status_code, 404)

        pc.refresh_from_db()
        self.assertEqual(pc.ram_gb, 16)

    def test_owner_edits_any_pc(self):
        pc = make_pc(self.tech)

        self.client.force_login(self.owner)

        self.client.post(
            reverse("pcs:edit", args=[pc.pk]),
            pc_data(ram_gb=64, status="repair"),
        )

        pc.refresh_from_db()

        self.assertEqual(
            (pc.ram_gb, pc.status),
            (64, "repair"),
        )

    def test_edit_keeps_own_name_but_blocks_another_pcs_name(self):
        make_pc(self.owner, name="PC-02")

        pc = make_pc(self.tech, name="PC-01")

        self.client.force_login(self.tech)

        valid_response = self.client.post(
            reverse("pcs:edit", args=[pc.pk]),
            pc_data(name="PC-01", status="working"),
        )

        self.assertEqual(valid_response.status_code, 302)

        invalid_response = self.client.post(
            reverse("pcs:edit", args=[pc.pk]),
            pc_data(name="pc-02", status="working"),
        )

        self.assertIn(
            "name",
            invalid_response.context["form"].errors,
        )

    def test_only_owner_can_delete(self):
        pc = make_pc(self.tech)

        self.client.force_login(self.tech)

        get_response = self.client.get(
            reverse("pcs:delete", args=[pc.pk])
        )

        self.assertEqual(get_response.status_code, 403)

        post_response = self.client.post(
            reverse("pcs:delete", args=[pc.pk])
        )

        self.assertEqual(post_response.status_code, 403)

        self.assertTrue(
            PC.objects.filter(pk=pc.pk).exists()
        )

    def test_owner_deletes_with_confirmation(self):
        pc = make_pc(self.tech)

        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("pcs:delete", args=[pc.pk])
        )

        self.assertContains(response, "Delete PC-01?")

        self.assertTrue(
            PC.objects.filter(pk=pc.pk).exists()
        )

        response = self.client.post(
            reverse("pcs:delete", args=[pc.pk]),
            follow=True,
        )

        self.assertRedirects(
            response,
            reverse("pcs:list"),
        )

        self.assertFalse(
            PC.objects.filter(pk=pc.pk).exists()
        )

        self.assertContains(
            response,
            "PC-01 was deleted.",
        )

    def test_deleting_a_user_keeps_their_pcs(self):
        pc = make_pc(self.tech)

        self.tech.delete()

        pc.refresh_from_db()

        self.assertIsNone(pc.created_by)

    def test_buttons_follow_role(self):
        pc = make_pc(self.tech)

        self.client.force_login(self.tech)

        response = self.client.get(
            pc.get_absolute_url()
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            reverse("pcs:edit", args=[pc.pk]),
        )

        self.assertNotContains(
            response,
            reverse("pcs:delete", args=[pc.pk]),
        )

        self.client.force_login(self.tech2)

        response = self.client.get(
            pc.get_absolute_url()
        )

        self.assertEqual(response.status_code, 404)

        self.client.force_login(self.owner)

        response = self.client.get(
            pc.get_absolute_url()
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            reverse("pcs:delete", args=[pc.pk]),
        )


class DashboardTests(PCTestBase):

    def test_tiles_count_real_pcs_on_both_dashboards(self):
        make_pc(self.owner, name="OWNER-A")
        make_pc(self.owner, name="OWNER-B", status="attention")
        make_pc(self.owner, name="OWNER-C", status="repair")
        make_pc(self.owner, name="OWNER-D", status="repair")

        make_pc(self.tech, name="TECH-A")
        make_pc(self.tech, name="TECH-B", status="attention")

        self.client.force_login(self.owner)

        owner_response = self.client.get(
            reverse("accounts:owner_dashboard")
        )

        self.assertEqual(
            owner_response.context["counts"],
            {
                "total": 6,
                "working": 2,
                "attention": 2,
                "repair": 2,
            },
        )

        self.client.force_login(self.tech)

        technician_response = self.client.get(
            reverse("accounts:technician_dashboard")
        )

        self.assertEqual(
            technician_response.context["counts"],
            {
                "total": 2,
                "working": 1,
                "attention": 1,
                "repair": 0,
            },
        )

    def test_technician_dashboard_warnings_are_private(self):
        make_pc(self.owner, name="OWNER-BROKEN", status="repair")
        make_pc(self.tech, name="TECH-BROKEN", status="repair")
        make_pc(self.tech2, name="OTHER-TECH-BROKEN", status="attention")

        self.client.force_login(self.tech)

        response = self.client.get(
            reverse("accounts:technician_dashboard")
        )

        warning_names = [
            pc.name for pc in response.context["warnings"]
        ]

        self.assertEqual(
            warning_names,
            ["TECH-BROKEN"],
        )

    def test_warnings_list_non_working_pcs_repair_first(self):
        make_pc(self.owner, name="Fine")
        make_pc(self.owner, name="Hot", status="attention")
        make_pc(self.owner, name="Broken", status="repair")

        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("accounts:owner_dashboard")
        )

        self.assertEqual(
            [pc.name for pc in response.context["warnings"]],
            ["Broken", "Hot"],
        )

        self.assertNotContains(response, "Fine</strong>")

    def test_dashboard_empty_states(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("accounts:owner_dashboard")
        )

        self.assertContains(response, "No PCs yet")

        make_pc(self.owner)

        response = self.client.get(
            reverse("accounts:owner_dashboard")
        )

        self.assertContains(
            response,
            "Your only PC is working.",
        )


# Test-only URL for testing the custom 500 error page.
def trigger_test_server_error(request):
    raise RuntimeError("Private internal test exception")


urlpatterns = [
    path("__test-server-error__/", trigger_test_server_error),
]


class ErrorPageTests(TestCase):

    @override_settings(DEBUG=False)
    def test_custom_404_page_is_rendered(self):
        response = self.client.get(
            "/page-that-does-not-exist/"
        )

        self.assertEqual(response.status_code, 404)

        self.assertContains(
            response,
            "We can't find that page",
            status_code=404,
        )

    @override_settings(
        DEBUG=False,
        ROOT_URLCONF="pcs.tests",
    )
    def test_custom_500_page_does_not_expose_internal_error(self):
        client = Client(raise_request_exception=False)

        response = client.get(
            "/__test-server-error__/"
        )

        self.assertEqual(response.status_code, 500)

        self.assertContains(
            response,
            "Something went wrong",
            status_code=500,
        )

        self.assertNotContains(
            response,
            "Private internal test exception",
            status_code=500,
        )


class HttpMethodAndCSRFTests(PCTestBase):

    def test_unsupported_methods_cannot_mutate_pc_records(self):
        self.client.force_login(self.tech)

        # PUT must not create a PC.
        create_response = self.client.put(
            reverse("pcs:create"),
            data=pc_data(name="INVALID-METHOD"),
        )

        self.assertEqual(create_response.status_code, 405)

        self.assertFalse(
            PC.objects.filter(name="INVALID-METHOD").exists()
        )

        # PUT must not update an existing PC.
        pc = make_pc(self.tech, name="METHOD-TEST")

        edit_response = self.client.put(
            reverse("pcs:edit", args=[pc.pk]),
            data=pc_data(ram_gb=64),
        )

        self.assertEqual(edit_response.status_code, 405)

        pc.refresh_from_db()
        self.assertEqual(pc.ram_gb, 16)

        # DELETE method must not delete the PC.
        delete_response = self.client.delete(
            reverse("pcs:delete", args=[pc.pk])
        )

        self.assertEqual(delete_response.status_code, 405)

        self.assertTrue(
            PC.objects.filter(pk=pc.pk).exists()
        )

    def test_create_requires_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.tech)

        response = client.post(
            reverse("pcs:create"),
            pc_data(name="CSRF-CREATE"),
        )

        self.assertEqual(response.status_code, 403)

        self.assertFalse(
            PC.objects.filter(name="CSRF-CREATE").exists()
        )

    def test_edit_requires_csrf_token(self):
        pc = make_pc(self.tech, name="CSRF-EDIT")

        client = Client(enforce_csrf_checks=True)
        client.force_login(self.tech)

        response = client.post(
            reverse("pcs:edit", args=[pc.pk]),
            pc_data(ram_gb=64),
        )

        self.assertEqual(response.status_code, 403)

        pc.refresh_from_db()
        self.assertEqual(pc.ram_gb, 16)

    def test_delete_requires_csrf_token(self):
        pc = make_pc(self.tech, name="CSRF-DELETE")

        client = Client(enforce_csrf_checks=True)
        client.force_login(self.owner)

        response = client.post(
            reverse("pcs:delete", args=[pc.pk])
        )

        self.assertEqual(response.status_code, 403)

        self.assertTrue(
            PC.objects.filter(pk=pc.pk).exists()
        )

    def test_valid_csrf_token_allows_pc_creation(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.tech)

        # Load the form to receive its CSRF cookie.
        get_response = client.get(
            reverse("pcs:create")
        )

        self.assertEqual(get_response.status_code, 200)
        self.assertIn("csrftoken", client.cookies)

        csrf_token = client.cookies["csrftoken"].value

        response = client.post(
            reverse("pcs:create"),
            pc_data(name="CSRF-VALID"),
            HTTP_X_CSRFTOKEN=csrf_token,
            follow=True,
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            PC.objects.filter(
                name="CSRF-VALID",
                created_by=self.tech,
            ).exists()
        )
