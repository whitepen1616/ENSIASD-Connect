import shutil
import tempfile
from io import StringIO

from django.core.management import call_command
from django.test import TestCase, override_settings

from accounts.models import Club, Student, User
from posts.models import Event, Post
from reclamations.models import Reclamation

MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA)
class SeedCommandTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def seed(self, *args):
        call_command("seed", *args, stdout=StringIO())

    def test_seed_creates_demo_data(self):
        self.seed()
        self.assertEqual(User.objects.filter(role="admin").count(), 1)
        self.assertEqual(Club.objects.count(), 6)
        self.assertEqual(Student.objects.count(), 2)
        self.assertGreater(Post.objects.filter(status="approved").count(), 0)
        self.assertGreater(Post.objects.filter(status="pending").count(), 0)
        self.assertGreater(Event.objects.count(), 0)
        self.assertGreater(Reclamation.objects.count(), 0)
        self.assertTrue(self.client.login(email="etudiant@ensiasd.ma", password="Demo12345!"))

    def test_seed_twice_does_not_duplicate(self):
        self.seed()
        posts = Post.objects.count()
        self.seed()
        self.assertEqual(Post.objects.count(), posts)
        self.assertEqual(User.objects.count(), 8)

    def test_seed_reset_recreates_data(self):
        self.seed()
        Post.objects.all().delete()
        self.seed("--reset")
        self.assertEqual(User.objects.count(), 8)
        self.assertGreater(Post.objects.count(), 0)
