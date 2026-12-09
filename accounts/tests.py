"""
Accounts tests: login, role access, profile, club profile, error pages.
Run with:  python manage.py test accounts
"""
import io
import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.core.files.uploadedfile import SimpleUploadedFile
from django.http import HttpResponse
from django.test import RequestFactory, TestCase, override_settings
from PIL import Image

from .decorators import admin_required, club_required, student_required
from .models import Club, Student

User = get_user_model()
PASSWORD = "S3cret-pass-2026"
TEMP_MEDIA = tempfile.mkdtemp()


def make_user(email, role, **extra):
    return User.objects.create_user(email=email, password=PASSWORD, role=role, **extra)


def make_image(name="pic.png", size=(20, 20)):
    buffer = io.BytesIO()
    Image.new("RGB", size, "blue").save(buffer, format="PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


class RoleDecoratorTests(TestCase):
    def setUp(self):
        self.factory = RequestFactory()
        self.student = make_user("s@ensiasd.ma", "student")
        self.club = make_user("c@ensiasd.ma", "club")
        self.admin = make_user("a@ensiasd.ma", "admin")

    def call(self, decorator, user):
        view = decorator(lambda request: HttpResponse("ok"))
        request = self.factory.get("/x/")
        request.user = user
        return view(request)

    def test_student_required(self):
        self.assertEqual(self.call(student_required, self.student).status_code, 200)
        for user in (self.club, self.admin):
            with self.assertRaises(PermissionDenied):
                self.call(student_required, user)

    def test_club_required_allows_club_and_admin(self):
        self.assertEqual(self.call(club_required, self.club).status_code, 200)
        self.assertEqual(self.call(club_required, self.admin).status_code, 200)
        with self.assertRaises(PermissionDenied):
            self.call(club_required, self.student)

    def test_admin_required_only_admin(self):
        self.assertEqual(self.call(admin_required, self.admin).status_code, 200)
        for user in (self.student, self.club):
            with self.assertRaises(PermissionDenied):
                self.call(admin_required, user)


class LoginTests(TestCase):
    def setUp(self):
        self.user = make_user("s@ensiasd.ma", "student")

    def test_login_page_renders(self):
        response = self.client.get("/login/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Se connecter")

    def test_valid_login_redirects_to_feed(self):
        response = self.client.post("/login/", {"username": "s@ensiasd.ma", "password": PASSWORD})
        self.assertRedirects(response, "/", fetch_redirect_response=False)
        self.assertIn("_auth_user_id", self.client.session)

    def test_wrong_password_shows_error(self):
        response = self.client.post("/login/", {"username": "s@ensiasd.ma", "password": "wrong"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "incorrect")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_unknown_email_refused(self):
        response = self.client.post("/login/", {"username": "nobody@ensiasd.ma", "password": PASSWORD})
        self.assertContains(response, "incorrect")

    def test_inactive_account_refused(self):
        self.user.is_active = False
        self.user.save()
        response = self.client.post("/login/", {"username": "s@ensiasd.ma", "password": PASSWORD})
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertEqual(response.status_code, 200)

    def test_empty_fields_refused(self):
        response = self.client.post("/login/", {"username": "", "password": ""})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_next_parameter_is_followed(self):
        response = self.client.post(
            "/login/?next=/clubs/", {"username": "s@ensiasd.ma", "password": PASSWORD, "next": "/clubs/"}
        )
        self.assertRedirects(response, "/clubs/", fetch_redirect_response=False)

    def test_external_next_is_ignored(self):
        response = self.client.post(
            "/login/", {"username": "s@ensiasd.ma", "password": PASSWORD, "next": "https://evil.example/"}
        )
        self.assertRedirects(response, "/", fetch_redirect_response=False)

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get("/logout/").status_code, 405)
        response = self.client.post("/logout/")
        self.assertRedirects(response, "/login/", fetch_redirect_response=False)
        self.assertNotIn("_auth_user_id", self.client.session)


class AccessControlTests(TestCase):
    def setUp(self):
        self.student = make_user("s@ensiasd.ma", "student")
        Student.objects.create(user=self.student, full_name="Sara")

    def test_anonymous_is_sent_to_login(self):
        for url in ("/clubs/", "/clubs/1/", "/profile/", "/profile/edit/"):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302, url)
            self.assertTrue(response.url.startswith("/login/"), url)

    def test_student_cannot_edit_club_profile(self):
        self.client.force_login(self.student)
        response = self.client.get("/profile/edit/")
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, "Accès", status_code=403)


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class ClubProfileTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.student = make_user("s@ensiasd.ma", "student")
        self.club_user = make_user("robotics@ensiasd.ma", "club")
        self.club = Club.objects.create(user=self.club_user, name="Robotics", description="Old text")
        self.bde_user = make_user("bde@ensiasd.ma", "admin")
        self.bde = Club.objects.create(user=self.bde_user, name="BDE")

    def test_student_sees_club_page_with_claim_button(self):
        self.client.force_login(self.student)
        response = self.client.get(f"/clubs/{self.club.pk}/")
        self.assertContains(response, "Robotics")
        self.assertContains(response, "Envoyer une réclamation")
        self.assertNotContains(response, "Modifier le profil")

    def test_club_sees_edit_button_on_own_page_only(self):
        self.client.force_login(self.club_user)
        self.assertContains(self.client.get(f"/clubs/{self.club.pk}/"), "Modifier le profil")
        self.assertNotContains(self.client.get(f"/clubs/{self.bde.pk}/"), "Modifier le profil")

    def test_unknown_club_is_404(self):
        self.client.force_login(self.student)
        self.assertEqual(self.client.get("/clubs/9999/").status_code, 404)

    def test_club_list_puts_bde_first(self):
        self.client.force_login(self.student)
        clubs = list(self.client.get("/clubs/").context["clubs"])
        self.assertEqual(clubs[0].pk, self.bde.pk)

    def test_club_edits_description(self):
        self.client.force_login(self.club_user)
        response = self.client.post("/profile/edit/", {"description": "New text"})
        self.assertRedirects(response, f"/clubs/{self.club.pk}/", fetch_redirect_response=False)
        self.club.refresh_from_db()
        self.assertEqual(self.club.description, "New text")

    def test_club_uploads_logo(self):
        self.client.force_login(self.club_user)
        self.client.post("/profile/edit/", {"description": "x", "profile_picture": make_image()})
        self.club_user.refresh_from_db()
        self.assertTrue(self.club_user.profile_picture)

    def test_club_rejects_non_image_logo(self):
        self.client.force_login(self.club_user)
        fake = SimpleUploadedFile("evil.png", b"not an image", content_type="image/png")
        response = self.client.post("/profile/edit/", {"description": "x", "profile_picture": fake})
        self.assertEqual(response.status_code, 200)
        self.club_user.refresh_from_db()
        self.assertFalse(self.club_user.profile_picture)

    def test_bde_admin_can_edit_its_own_profile(self):
        self.client.force_login(self.bde_user)
        self.assertEqual(self.client.get("/profile/edit/").status_code, 200)


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class PersonalProfileTests(TestCase):
    def setUp(self):
        self.user = make_user("s@ensiasd.ma", "student")
        self.client.force_login(self.user)

    def test_profile_shows_email_without_input_for_it(self):
        response = self.client.get("/profile/")
        self.assertContains(response, "s@ensiasd.ma")
        self.assertNotIn("email", response.context["picture_form"].fields)

    def test_email_cannot_be_changed_by_post(self):
        self.client.post("/profile/", {"action": "picture", "email": "hacker@x.com", "profile_picture": make_image()})
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "s@ensiasd.ma")

    def test_change_password(self):
        response = self.client.post(
            "/profile/",
            {"action": "password", "old_password": PASSWORD, "new_password1": "Brand-new-pw-77", "new_password2": "Brand-new-pw-77"},
        )
        self.assertRedirects(response, "/profile/", fetch_redirect_response=False)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Brand-new-pw-77"))
        self.assertEqual(self.client.get("/profile/").status_code, 200)  # still logged in

    def test_change_password_wrong_old_password(self):
        response = self.client.post(
            "/profile/",
            {"action": "password", "old_password": "nope", "new_password1": "Brand-new-pw-77", "new_password2": "Brand-new-pw-77"},
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(PASSWORD))

    def test_change_picture(self):
        self.client.post("/profile/", {"action": "picture", "profile_picture": make_image()})
        self.user.refresh_from_db()
        self.assertTrue(self.user.profile_picture)

    def test_picture_required(self):
        response = self.client.post("/profile/", {"action": "picture"})
        self.assertContains(response, "Choisissez une image")


class ErrorPageTests(TestCase):
    def test_404_page(self):
        response = self.client.get("/does-not-exist/")
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Page introuvable", status_code=404)

    def test_500_template_is_standalone(self):
        from django.template.loader import render_to_string

        html = render_to_string("500.html")  # no context, like Django's handler
        self.assertIn("500", html)
        self.assertNotIn("{%", html)


class AdminSiteTests(TestCase):
    def test_admin_can_open_add_user_page(self):
        admin = User.objects.create_superuser(email="root@ensiasd.ma", password=PASSWORD)
        self.client.force_login(admin)
        self.assertEqual(self.client.get("/admin/accounts/user/add/").status_code, 200)

    def test_admin_creates_club_account_with_club_row(self):
        admin = User.objects.create_superuser(email="root@ensiasd.ma", password=PASSWORD)
        self.client.force_login(admin)
        data = {
            "email": "chess@ensiasd.ma", "role": "club", "password1": PASSWORD, "password2": PASSWORD,
            "club-TOTAL_FORMS": "1", "club-INITIAL_FORMS": "0", "club-MIN_NUM_FORMS": "0", "club-MAX_NUM_FORMS": "1",
            "club-0-name": "Chess", "club-0-description": "Pawns",
            "student-TOTAL_FORMS": "1", "student-INITIAL_FORMS": "0", "student-MIN_NUM_FORMS": "0", "student-MAX_NUM_FORMS": "1",
            "student-0-full_name": "",
        }
        self.client.post("/admin/accounts/user/add/", data)
        self.assertTrue(Club.objects.filter(name="Chess").exists())

    def test_role_admin_gets_staff_flags(self):
        root = User.objects.create_superuser(email="root@ensiasd.ma", password=PASSWORD)
        self.client.force_login(root)
        data = {"email": "bde@ensiasd.ma", "role": "admin", "password1": PASSWORD, "password2": PASSWORD,
                "club-TOTAL_FORMS": "0", "club-INITIAL_FORMS": "0", "club-MIN_NUM_FORMS": "0", "club-MAX_NUM_FORMS": "1",
                "student-TOTAL_FORMS": "0", "student-INITIAL_FORMS": "0", "student-MIN_NUM_FORMS": "0", "student-MAX_NUM_FORMS": "1"}
        self.client.post("/admin/accounts/user/add/", data)
        bde = User.objects.get(email="bde@ensiasd.ma")
        self.assertTrue(bde.is_staff and bde.is_superuser)
