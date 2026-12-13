from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import Club, Student, User
from .models import Event, Post


def make_student(email="sara@ensiasd.ma", full_name="Sara El Amrani"):
    user = User.objects.create_user(email, password="pass1234", role="student")
    return Student.objects.create(user=user, full_name=full_name)


def make_club(email="robotics@ensiasd.ma", name="Robotics Club"):
    user = User.objects.create_user(email, password="pass1234", role="club")
    return Club.objects.create(user=user, name=name)


def make_admin(email="bde@ensiasd.ma", with_club=False, club_name="BDE ENSIASD"):
    user = User.objects.create_user(email, password="pass1234", role="admin")
    if with_club:
        Club.objects.create(user=user, name=club_name)
    return user


class PostStorageTests(TestCase):
    """Integration tests: Post and Event defaults, relations, cascades, and SET_NULL (T11)."""

    def setUp(self):
        self.club = make_club()
        self.admin = make_admin()

    def test_post_is_stored_as_pending_by_default(self):
        post = Post.objects.create(club=self.club, content="Bienvenue au club robotique !")
        saved = Post.objects.get(pk=post.pk)
        self.assertEqual(saved.status, Post.Status.PENDING)
        self.assertIsNotNone(saved.created_at)
        self.assertIsNone(saved.reviewed_by)
        self.assertIsNone(saved.reviewed_at)

    def test_event_is_linked_one_to_one_with_post(self):
        post = Post.objects.create(club=self.club, content="Hackathon annuel ce samedi.")
        event_date = timezone.now() + timedelta(days=5)
        event = Event.objects.create(
            post=post,
            title="Hackathon ENSIASD",
            event_date=event_date,
            location="Amphi 1",
        )
        saved_post = Post.objects.select_related("event").get(pk=post.pk)
        self.assertEqual(saved_post.event, event)
        self.assertEqual(saved_post.event.title, "Hackathon ENSIASD")

    def test_deleting_club_deletes_its_posts_and_events(self):
        post = Post.objects.create(club=self.club, content="Atelier Python demain.")
        Event.objects.create(
            post=post,
            title="Atelier Python",
            event_date=timezone.now() + timedelta(days=2),
        )
        self.club.delete()
        self.assertEqual(Post.objects.count(), 0)
        self.assertEqual(Event.objects.count(), 0)

    def test_deleting_post_deletes_its_event(self):
        post = Post.objects.create(club=self.club, content="Conférence IA.")
        Event.objects.create(
            post=post,
            title="Conférence IA",
            event_date=timezone.now() + timedelta(days=3),
        )
        post.delete()
        self.assertEqual(Event.objects.count(), 0)

    def test_deleting_reviewer_sets_reviewed_by_to_null(self):
        post = Post.objects.create(
            club=self.club,
            content="Publication déjà validée.",
            status=Post.Status.APPROVED,
            reviewed_by=self.admin,
            reviewed_at=timezone.now(),
        )
        self.admin.delete()
        post.refresh_from_db()
        self.assertIsNone(post.reviewed_by)
        self.assertEqual(post.status, Post.Status.APPROVED)


class PostViewTests(TestCase):
    """View and permission tests covering T04, T05, T06, T07, and security edge cases."""

    def setUp(self):
        self.student = make_student()
        self.robotics = make_club("robotics@ensiasd.ma", "Robotics Club")
        self.cyber = make_club("cyber@ensiasd.ma", "Cyber Club")
        self.admin = make_admin("admin@ensiasd.ma", with_club=False)
        self.bde_admin = make_admin("bde@ensiasd.ma", with_club=True, club_name="BDE ENSIASD")

    # --- T04: Post creation & pending workflow ---

    def test_club_creates_post_and_it_stays_pending(self):
        self.client.force_login(self.robotics.user)
        response = self.client.post(
            reverse("post_create"),
            {"content": "Réunion de rentrée du club robotique."},
        )
        self.assertRedirects(response, reverse("my_posts"))
        post = Post.objects.get()
        self.assertEqual(post.club, self.robotics)
        self.assertEqual(post.status, Post.Status.PENDING)
        self.assertFalse(Event.objects.exists())

    def test_club_creates_post_with_event(self):
        self.client.force_login(self.robotics.user)
        future = (timezone.now() + timedelta(days=7)).strftime("%Y-%m-%dT%H:%M")
        response = self.client.post(
            reverse("post_create"),
            {
                "content": "Inscrivez-vous à notre compétition annuelle !",
                "title": "Coupe de Robotique",
                "event_date": future,
                "location": "Salle Polyvalente",
            },
        )
        self.assertRedirects(response, reverse("my_posts"))
        post = Post.objects.select_related("event").get()
        self.assertEqual(post.status, Post.Status.PENDING)
        self.assertEqual(post.event.title, "Coupe de Robotique")
        self.assertEqual(post.event.location, "Salle Polyvalente")

    def test_post_status_cannot_be_forced_to_approved_on_creation(self):
        self.client.force_login(self.robotics.user)
        self.client.post(
            reverse("post_create"),
            {"content": "Tentative de contournement.", "status": Post.Status.APPROVED},
        )
        post = Post.objects.get()
        self.assertEqual(post.status, Post.Status.PENDING)

    def test_short_content_or_partial_event_is_refused(self):
        self.client.force_login(self.robotics.user)

        # Too short content
        response = self.client.post(reverse("post_create"), {"content": "Hi"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Post.objects.count(), 0)

        # Event title without event_date
        response = self.client.post(
            reverse("post_create"),
            {"content": "Annonce valide avec événement incomplet.", "title": "Atelier sans date"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Post.objects.count(), 0)
        self.assertTrue(response.context["event_form"].errors)

    # --- T05: Feed shows only approved posts ---

    def test_only_approved_posts_appear_in_feed(self):
        Post.objects.create(club=self.robotics, content="Post approuvé visible.", status=Post.Status.APPROVED)
        Post.objects.create(club=self.robotics, content="Post en attente caché.", status=Post.Status.PENDING)
        Post.objects.create(club=self.robotics, content="Post refusé caché.", status=Post.Status.DECLINED)

        self.client.force_login(self.student.user)
        response = self.client.get(reverse("feed"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Post approuvé visible.")
        self.assertNotContains(response, "Post en attente caché.")
        self.assertNotContains(response, "Post refusé caché.")

    def test_feed_paginates_approved_posts(self):
        for i in range(12):
            Post.objects.create(
                club=self.robotics,
                content=f"Publication approuvée numéro {i}",
                status=Post.Status.APPROVED,
            )
        self.client.force_login(self.student.user)
        page1 = self.client.get(reverse("feed"))
        page2 = self.client.get(reverse("feed"), {"page": 2})
        self.assertEqual(len(page1.context["page_obj"]), 10)
        self.assertEqual(len(page2.context["page_obj"]), 2)

    def test_club_sees_only_its_own_posts_with_all_statuses(self):
        Post.objects.create(club=self.robotics, content="Robotics en attente", status=Post.Status.PENDING)
        Post.objects.create(club=self.robotics, content="Robotics refusé", status=Post.Status.DECLINED)
        Post.objects.create(club=self.cyber, content="Cyber approuvé", status=Post.Status.APPROVED)

        self.client.force_login(self.robotics.user)
        response = self.client.get(reverse("my_posts"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Robotics en attente")
        self.assertContains(response, "Robotics refusé")
        self.assertNotContains(response, "Cyber approuvé")

    # --- T06: Admin review queue & approve/decline ---

    def test_only_admin_can_access_review_queue_and_approve_or_decline(self):
        post = Post.objects.create(club=self.robotics, content="En attente de validation.")
        approve_url = reverse("post_approve", args=[post.pk])
        decline_url = reverse("post_decline", args=[post.pk])

        # Anonymous redirected to login
        self.assertIn(self.client.get(reverse("review_queue")).status_code, (302, 403))

        # Student refused
        self.client.force_login(self.student.user)
        self.assertEqual(self.client.get(reverse("review_queue")).status_code, 403)
        self.assertEqual(self.client.post(approve_url).status_code, 403)
        self.assertEqual(self.client.post(decline_url).status_code, 403)

        # Club refused
        self.client.force_login(self.robotics.user)
        self.assertEqual(self.client.get(reverse("review_queue")).status_code, 403)
        self.assertEqual(self.client.post(approve_url).status_code, 403)
        self.assertEqual(self.client.post(decline_url).status_code, 403)

        post.refresh_from_db()
        self.assertEqual(post.status, Post.Status.PENDING)

    def test_admin_can_approve_pending_post(self):
        post = Post.objects.create(club=self.robotics, content="Publication à approuver.")
        self.client.force_login(self.admin)

        queue = self.client.get(reverse("review_queue"))
        self.assertEqual(queue.status_code, 200)
        self.assertContains(queue, "Publication à approuver.")

        response = self.client.post(reverse("post_approve", args=[post.pk]))
        self.assertRedirects(response, reverse("review_queue"))
        post.refresh_from_db()
        self.assertEqual(post.status, Post.Status.APPROVED)
        self.assertEqual(post.reviewed_by, self.admin)
        self.assertIsNotNone(post.reviewed_at)

    def test_admin_can_decline_pending_post(self):
        post = Post.objects.create(club=self.robotics, content="Publication à refuser.")
        self.client.force_login(self.admin)

        response = self.client.post(reverse("post_decline", args=[post.pk]))
        self.assertRedirects(response, reverse("review_queue"))
        post.refresh_from_db()
        self.assertEqual(post.status, Post.Status.DECLINED)
        self.assertEqual(post.reviewed_by, self.admin)

    def test_approve_and_decline_require_post(self):
        post = Post.objects.create(club=self.robotics, content="Requête GET interdite.")
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("post_approve", args=[post.pk])).status_code, 405)
        self.assertEqual(self.client.get(reverse("post_decline", args=[post.pk])).status_code, 405)
        post.refresh_from_db()
        self.assertEqual(post.status, Post.Status.PENDING)

    # --- T07: Calendar shows only approved events ---

    def test_event_appears_on_calendar_only_when_post_is_approved(self):
        future = timezone.now() + timedelta(days=5)
        approved_post = Post.objects.create(
            club=self.robotics, content="Hackathon validé.", status=Post.Status.APPROVED
        )
        pending_post = Post.objects.create(
            club=self.robotics, content="Atelier en attente.", status=Post.Status.PENDING
        )
        declined_post = Post.objects.create(
            club=self.robotics, content="Sortie refusée.", status=Post.Status.DECLINED
        )
        Event.objects.create(post=approved_post, title="Hackathon Validé", event_date=future)
        Event.objects.create(post=pending_post, title="Atelier Non Validé", event_date=future)
        Event.objects.create(post=declined_post, title="Sortie Refusée", event_date=future)

        self.client.force_login(self.student.user)
        response = self.client.get(reverse("calendar"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Hackathon Validé")
        self.assertNotContains(response, "Atelier Non Validé")
        self.assertNotContains(response, "Sortie Refusée")

    # --- Role protection & Admin-without-Club edge case ---

    def test_wrong_role_and_anonymous_are_refused(self):
        for name in ("feed", "calendar", "post_create", "my_posts"):
            self.assertIn(self.client.get(reverse(name)).status_code, (302, 403))

        self.client.force_login(self.student.user)
        self.assertEqual(self.client.get(reverse("post_create")).status_code, 403)
        self.assertEqual(self.client.get(reverse("my_posts")).status_code, 403)

    def test_admin_without_club_gets_403_not_a_crash(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("post_create")).status_code, 403)
        self.assertEqual(self.client.get(reverse("my_posts")).status_code, 403)

    def test_admin_with_club_can_create_and_view_own_posts(self):
        self.client.force_login(self.bde_admin)
        response = self.client.post(
            reverse("post_create"),
            {"content": "Annonce officielle du BDE ENSIASD."},
        )
        self.assertRedirects(response, reverse("my_posts"))
        self.assertEqual(self.client.get(reverse("my_posts")).status_code, 200)
        self.assertEqual(Post.objects.get().club, self.bde_admin.club)

    def test_approved_posts_integrate_with_club_detail(self):
        approved = Post.objects.create(
            club=self.robotics, content="Visible sur la page club.", status=Post.Status.APPROVED
        )
        Post.objects.create(
            club=self.robotics, content="Caché sur la page club.", status=Post.Status.PENDING
        )
        self.client.force_login(self.student.user)
        response = self.client.get(reverse("club_detail", args=[self.robotics.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["page_obj"]), [approved])
