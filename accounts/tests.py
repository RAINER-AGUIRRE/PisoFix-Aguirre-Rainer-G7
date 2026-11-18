from django.contrib.auth import get_user_model
import io
import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

User = get_user_model()

PASSWORD = "Str0ng-pass-123"


def reg_data(**overrides):
    data = {
        "first_name": "Ana",
        "last_name": "Reyes",
        "username": "ana",
        "email": "ana@example.com",
        "role": "technician",
        "password1": PASSWORD,
        "password2": PASSWORD,
    }
    data.update(overrides)
    return data


@override_settings(OWNER_SIGNUP_CODE="owner-secret")
class RegistrationTests(TestCase):
    def test_register_technician_hashes_password_and_goes_to_dashboard(self):
        response = self.client.post(reverse("accounts:register"), reg_data(), follow=True)
        user = User.objects.get(username="ana")
        self.assertRedirects(response, reverse("accounts:technician_dashboard"))
        self.assertNotEqual(user.password, PASSWORD)
        self.assertTrue(user.password.startswith(("pbkdf2_", "argon2", "bcrypt")))
        self.assertTrue(user.check_password(PASSWORD))
        self.assertContains(response, "Your account is ready")

    def test_required_fields(self):
        response = self.client.post(reverse("accounts:register"), {})
        for field in ("first_name", "last_name", "username", "email", "password1", "password2"):
            self.assertIn(field, response.context["form"].errors)
        self.assertContains(response, "We could not create your account")

    def test_invalid_email(self):
        response = self.client.post(reverse("accounts:register"), reg_data(email="not-an-email"))
        self.assertIn("email", response.context["form"].errors)

    def test_duplicate_username_and_email_ignore_case(self):
        self.client.post(reverse("accounts:register"), reg_data())
        self.client.post(reverse("accounts:logout"))
        r1 = self.client.post(reverse("accounts:register"), reg_data(username="ANA", email="other@example.com"))
        r2 = self.client.post(reverse("accounts:register"), reg_data(username="ana2", email="ANA@Example.com"))
        self.assertIn("username", r1.context["form"].errors)
        self.assertIn("email", r2.context["form"].errors)
        self.assertEqual(User.objects.count(), 1)

    def test_password_confirmation_must_match(self):
        response = self.client.post(reverse("accounts:register"), reg_data(password2="Different-123"))
        self.assertIn("password2", response.context["form"].errors)
        self.assertFalse(User.objects.exists())

    def test_weak_password_rejected(self):
        response = self.client.post(reverse("accounts:register"), reg_data(password1="12345678", password2="12345678"))
        self.assertIn("password2", response.context["form"].errors)

    def test_owner_needs_correct_code(self):
        bad = self.client.post(reverse("accounts:register"), reg_data(role="owner", owner_code="nope"))
        self.assertIn("owner_code", bad.context["form"].errors)
        self.assertFalse(User.objects.exists())
        good = self.client.post(reverse("accounts:register"), reg_data(role="owner", owner_code="owner-secret"), follow=True)
        self.assertRedirects(good, reverse("accounts:owner_dashboard"))
        self.assertEqual(User.objects.get(username="ana").role, "owner")

    @override_settings(OWNER_SIGNUP_CODE="")
    def test_owner_registration_disabled_without_configured_code(self):
        response = self.client.post(reverse("accounts:register"), reg_data(role="owner", owner_code=""))
        self.assertIn("owner_code", response.context["form"].errors)


class AuthFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = User.objects.create_user("boss", "boss@example.com", PASSWORD, first_name="Bea", last_name="Cruz", role="owner")
        cls.tech = User.objects.create_user("tek", "tek@example.com", PASSWORD, first_name="Tom", last_name="Lim", role="technician")

    def test_login_redirects_by_role(self):
        r = self.client.post(reverse("accounts:login"), {"username": "boss", "password": PASSWORD})
        self.assertRedirects(r, reverse("accounts:owner_dashboard"))
        self.client.post(reverse("accounts:logout"))
        r = self.client.post(reverse("accounts:login"), {"username": "tek", "password": PASSWORD})
        self.assertRedirects(r, reverse("accounts:technician_dashboard"))

    def test_invalid_credentials_show_error(self):
        r = self.client.post(reverse("accounts:login"), {"username": "boss", "password": "wrong"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Wrong username or password")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_requires_post_and_ends_session(self):
        self.client.force_login(self.tech)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)
        r = self.client.post(reverse("accounts:logout"), follow=True)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertContains(r, "You have been logged out")

    def test_protected_pages_redirect_to_login(self):
        for name in ("dashboard", "owner_dashboard", "technician_dashboard", "profile", "profile_edit"):
            url = reverse(f"accounts:{name}")
            r = self.client.get(url)
            self.assertRedirects(r, f"{reverse('accounts:login')}?next={url}", msg_prefix=name)

    def test_technician_cannot_open_owner_dashboard(self):
        self.client.force_login(self.tech)
        r = self.client.get(reverse("accounts:owner_dashboard"), follow=True)
        self.assertRedirects(r, reverse("accounts:technician_dashboard"))
        self.assertContains(r, "different role")

    def test_owner_cannot_open_technician_dashboard(self):
        self.client.force_login(self.owner)
        r = self.client.get(reverse("accounts:technician_dashboard"), follow=True)
        self.assertRedirects(r, reverse("accounts:owner_dashboard"))

    def test_dashboards_show_role_content(self):
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(reverse("accounts:owner_dashboard")), "Your technicians")
        self.client.force_login(self.tech)
        self.assertContains(self.client.get(reverse("accounts:technician_dashboard")), "Your workbench")

    def test_open_redirect_is_ignored(self):
        r = self.client.post(reverse("accounts:login") + "?next=https://evil.example/", {"username": "boss", "password": PASSWORD})
        self.assertRedirects(r, reverse("accounts:owner_dashboard"))

    def test_superuser_becomes_owner(self):
        su = User.objects.create_superuser("root", "root@example.com", PASSWORD)
        self.assertEqual(su.role, "owner")


class ProfileTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.a = User.objects.create_user("a", "a@example.com", PASSWORD, first_name="A", last_name="One")
        cls.b = User.objects.create_user("b", "b@example.com", PASSWORD, first_name="B", last_name="Two")

    def test_profile_shows_only_own_data(self):
        self.client.force_login(self.a)
        r = self.client.get(reverse("accounts:profile"))
        self.assertContains(r, "a@example.com")
        self.assertNotContains(r, "b@example.com")

    def test_update_profile(self):
        self.client.force_login(self.a)
        r = self.client.post(
            reverse("accounts:profile_edit"),
            {"first_name": "Alba", "last_name": "Uno", "email": "NEW@example.com", "contact_number": "0917 123 4567"},
            follow=True,
        )
        self.assertRedirects(r, reverse("accounts:profile"))
        self.a.refresh_from_db()
        self.assertEqual((self.a.first_name, self.a.email, self.a.contact_number), ("Alba", "new@example.com", "0917 123 4567"))
        self.assertContains(r, "Profile saved")

    def test_cannot_take_another_users_email(self):
        self.client.force_login(self.a)
        r = self.client.post(reverse("accounts:profile_edit"), {"first_name": "A", "last_name": "One", "email": "B@example.com"})
        self.assertIn("email", r.context["form"].errors)
        self.a.refresh_from_db()
        self.assertEqual(self.a.email, "a@example.com")

    def test_invalid_phone_rejected(self):
        self.client.force_login(self.a)
        r = self.client.post(reverse("accounts:profile_edit"), {"first_name": "A", "last_name": "One", "email": "a@example.com", "contact_number": "abc"})
        self.assertIn("contact_number", r.context["form"].errors)

    def test_role_and_username_cannot_be_changed_via_profile_form(self):
        self.client.force_login(self.a)
        self.client.post(
            reverse("accounts:profile_edit"),
            {"first_name": "A", "last_name": "One", "email": "a@example.com", "role": "owner", "username": "hacker", "is_superuser": "on"},
        )
        self.a.refresh_from_db()
        self.assertEqual((self.a.role, self.a.username, self.a.is_superuser), ("technician", "a", False))


class ProfilePhotoTests(TestCase):
    def setUp(self):
        self.media = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.media, ignore_errors=True)
        self.user = User.objects.create_user("p", "p@example.com", PASSWORD, first_name="P", last_name="Q")
        self.client.force_login(self.user)

    def _image(self, name="me.png"):
        from PIL import Image

        buf = io.BytesIO()
        Image.new("RGB", (20, 20), "teal").save(buf, "PNG")
        return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")

    def test_upload_photo(self):
        with override_settings(MEDIA_ROOT=self.media):
            r = self.client.post(
                reverse("accounts:profile_edit"),
                {"first_name": "P", "last_name": "Q", "email": "p@example.com", "profile_photo": self._image()},
                follow=True,
            )
            self.user.refresh_from_db()
            self.assertTrue(self.user.profile_photo.name.startswith("profile_photos/"))
            self.assertContains(r, "Profile saved")

    def test_non_image_rejected(self):
        with override_settings(MEDIA_ROOT=self.media):
            bad = SimpleUploadedFile("x.txt", b"not an image", content_type="text/plain")
            r = self.client.post(
                reverse("accounts:profile_edit"),
                {"first_name": "P", "last_name": "Q", "email": "p@example.com", "profile_photo": bad},
            )
            self.assertIn("profile_photo", r.context["form"].errors)
