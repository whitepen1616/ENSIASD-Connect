from django.test import TestCase
from django.urls import reverse

from accounts.models import Club, Student, User
from .models import Reclamation


def make_student(email="sara@ensiasd.ma", full_name="Sara El Amrani"):
    user = User.objects.create_user(email, password="pass1234", role="student")
    return Student.objects.create(user=user, full_name=full_name)


def make_club(email="robotics@ensiasd.ma", name="Robotics Club"):
    user = User.objects.create_user(email, password="pass1234", role="club")
    return Club.objects.create(user=user, name=name)


class ReclamationStorageTests(TestCase):
    """Integration tests: data is really stored in the database (MySQL when you run them)."""

    def setUp(self):
        self.student = make_student()
        self.club = make_club()

    def test_reclamation_is_stored_with_defaults(self):
        rec = Reclamation.objects.create(
            student=self.student, club=self.club, subject="Hello club", message="A long enough message."
        )
        saved = Reclamation.objects.get(pk=rec.pk)
        self.assertFalse(saved.is_read)
        self.assertIsNotNone(saved.created_at)
        self.assertEqual(saved.club, self.club)

    def test_deleting_a_club_deletes_its_reclamations(self):
        Reclamation.objects.create(student=self.student, club=self.club, subject="Subject!", message="Long message here.")
        self.club.delete()
        self.assertEqual(Reclamation.objects.count(), 0)

    def test_deleting_a_student_deletes_their_reclamations(self):
        Reclamation.objects.create(student=self.student, club=self.club, subject="Subject!", message="Long message here.")
        self.student.user.delete()
        self.assertEqual(Reclamation.objects.count(), 0)


class ReclamationViewTests(TestCase):
    def setUp(self):
        self.student = make_student()
        self.bde = make_club("bde@ensiasd.ma", "BDE")
        self.robotics = make_club()
        self.valid = {"club": self.bde.pk, "subject": "Broken chairs", "message": "Chairs are broken in Amphi 2."}

    def test_student_can_send_a_reclamation_to_the_bde(self):
        self.client.force_login(self.student.user)
        response = self.client.post(reverse("reclamation_create"), self.valid)
        self.assertEqual(response.status_code, 302)
        rec = Reclamation.objects.get()
        self.assertEqual(rec.student, self.student)  # taken from the logged-in user
        self.assertEqual(rec.club, self.bde)

    def test_form_page_opens_and_preselects_club_from_profile_link(self):
        self.client.force_login(self.student.user)
        response = self.client.get(reverse("reclamation_create"), {"club": self.robotics.pk})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["club"], self.robotics)
        self.assertEqual(response.context["form"].initial["club"], self.robotics.pk)

    def test_short_subject_or_message_is_refused(self):
        self.client.force_login(self.student.user)
        bad = {"club": self.bde.pk, "subject": "Hi", "message": "short"}
        response = self.client.post(reverse("reclamation_create"), bad)
        self.assertEqual(response.status_code, 200)  # form shown again with errors
        self.assertEqual(Reclamation.objects.count(), 0)

    def test_club_sees_only_its_own_reclamations(self):
        Reclamation.objects.create(student=self.student, club=self.bde, subject="For the BDE", message="Message for the BDE.")
        Reclamation.objects.create(student=self.student, club=self.robotics, subject="For robotics", message="Message for robotics.")
        self.client.force_login(self.bde.user)
        response = self.client.get(reverse("reclamation_inbox"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual([r.subject for r in response.context["reclamations"]], ["For the BDE"])
        self.assertContains(response, "Sara El Amrani")

    def test_club_can_mark_its_reclamation_as_read(self):
        rec = Reclamation.objects.create(student=self.student, club=self.bde, subject="Subject!", message="Long message here.")
        self.client.force_login(self.bde.user)
        self.client.post(reverse("reclamation_mark_read", args=[rec.pk]))
        rec.refresh_from_db()
        self.assertTrue(rec.is_read)

    def test_club_cannot_mark_another_clubs_reclamation(self):
        rec = Reclamation.objects.create(student=self.student, club=self.bde, subject="Subject!", message="Long message here.")
        self.client.force_login(self.robotics.user)
        response = self.client.post(reverse("reclamation_mark_read", args=[rec.pk]))
        self.assertEqual(response.status_code, 404)
        rec.refresh_from_db()
        self.assertFalse(rec.is_read)

    def test_wrong_role_and_anonymous_are_refused(self):
        url = reverse("reclamation_create")
        self.assertIn(self.client.get(url).status_code, (302, 403))  # anonymous
        self.client.force_login(self.bde.user)  # a club is not a student
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(self.student.user)  # a student has no inbox
        self.assertEqual(self.client.get(reverse("reclamation_inbox")).status_code, 403)

    def test_admin_without_club_gets_403_not_a_crash(self):
        admin = User.objects.create_user("admin@ensiasd.ma", password="pass1234", role="admin")
        self.client.force_login(admin)
        self.assertEqual(self.client.get(reverse("reclamation_inbox")).status_code, 403)
