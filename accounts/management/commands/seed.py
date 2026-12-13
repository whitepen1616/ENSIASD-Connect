"""
Demo data for ENSIASD Connect.

    python manage.py seed           # create the demo accounts and posts (safe to run twice)
    python manage.py seed --reset   # delete the demo accounts (and everything linked) first

Every demo account uses the password DEMO_PASSWORD below.
"""
import io
import random
from datetime import timedelta

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw

from accounts.models import Club, Student, User
from posts.models import Event, Post
from reclamations.models import Reclamation

DEMO_PASSWORD = "Demo12345!"

ADMIN = ("bde@ensiasd.ma", "BDE ENSIASD", "Bureau des étudiants de l'ENSIASD.", ((29, 78, 216), (30, 58, 138)))
CLUBS = [
    ("club.info@ensiasd.ma", "Club Informatique", ((37, 99, 235), (14, 165, 233))),
    ("club.robotique@ensiasd.ma", "Club Robotique", ((245, 158, 11), (234, 88, 12))),
    ("club.sport@ensiasd.ma", "Club Sport", ((22, 163, 74), (13, 148, 136))),
    ("club.culture@ensiasd.ma", "Club Culture & Arts", ((219, 39, 119), (147, 51, 234))),
    ("club.enactus@ensiasd.ma", "Enactus ENSIASD", ((234, 179, 8), (202, 138, 4))),
]
STUDENTS = [
    ("etudiant@ensiasd.ma", "Yassine El Amrani"),
    ("salma@ensiasd.ma", "Salma Bennani"),
]
# (club index, text, with image, event (title, days from now, location) or None)
APPROVED_POSTS = [
    (1, "Hackathon ENSIASD 2026 : 24 heures pour coder une solution utile au campus. "
        "Équipes de 3 à 4, inscriptions ouvertes jusqu'à vendredi !", True, ("Hackathon ENSIASD", 6, "Amphi A")),
    (0, "Les élections du BDE auront lieu la semaine prochaine. "
        "Pensez à vérifier que vous êtes bien inscrits sur la liste.", False, None),
    (2, "Notre robot suiveur de ligne est prêt pour la compétition nationale. "
        "Merci à toute l'équipe pour ces semaines de travail.", True, None),
    (3, "Tournoi de football inter-filières ce samedi. Venez nombreux supporter votre équipe !", True,
        ("Tournoi inter-filières", 3, "Terrain du campus")),
    (4, "Soirée culturelle : musique, poésie et exposition photo. Entrée libre pour tous les étudiants.", True,
        ("Soirée culturelle", 10, "Salle polyvalente")),
    (5, "Appel à projets Enactus : vous avez une idée à impact social ? Venez la présenter mardi.", False, None),
    (1, "Retour en images sur notre atelier Python du mois dernier. Merci aux 40 participants !", False,
        ("Atelier Python", -20, "Salle B12")),
]


def demo_image(width, height, top, bottom, seed):
    """A simple gradient picture with circles, so posts and avatars are not empty."""
    rnd = random.Random(seed)
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)
    for y in range(height):
        t = y / height
        draw.line([(0, y), (width, y)], fill=tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)))
    for _ in range(6):
        r = rnd.randint(width // 10, width // 4)
        x, y = rnd.randint(0, width), rnd.randint(0, height)
        draw.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255), width=max(2, width // 150))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return ContentFile(buf.getvalue())


def demo_emails():
    return [ADMIN[0]] + [c[0] for c in CLUBS] + [s[0] for s in STUDENTS]


class Command(BaseCommand):
    help = "Create demo accounts, clubs, posts, events and reclamations. Safe to run more than once."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete the demo accounts and their data first.")

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            self.reset()
        if User.objects.filter(email=ADMIN[0]).exists():
            self.stdout.write(self.style.WARNING("Demo data already exists. Use --reset to recreate it."))
            return
        self.create()

    def reset(self):
        users = User.objects.filter(email__in=demo_emails())
        for post in Post.objects.filter(club__user__in=users):
            if post.image:
                post.image.delete(save=False)
        for user in users:
            if user.profile_picture:
                user.profile_picture.delete(save=False)
        count = users.count()
        users.delete()  # cascades to clubs, students, posts, events and reclamations
        self.stdout.write(f"Deleted {count} demo accounts and their data.")

    def create(self):
        now = timezone.now()

        admin = User.objects.create_user(ADMIN[0], DEMO_PASSWORD, role="admin", is_staff=True)
        specs = [(admin, ADMIN[1], ADMIN[2], ADMIN[3])]
        for email, name, colors in CLUBS:
            user = User.objects.create_user(email, DEMO_PASSWORD, role="club")
            desc = f"Le {name} de l'ENSIASD : ateliers, sorties et projets toute l'année."
            specs.append((user, name, desc, colors))

        clubs = []
        for i, (user, name, desc, colors) in enumerate(specs):
            user.profile_picture.save(f"club{i}.jpg", demo_image(200, 200, *colors, seed=i), save=True)
            clubs.append(Club.objects.create(user=user, name=name, description=desc))

        students = []
        for email, full_name in STUDENTS:
            user = User.objects.create_user(email, DEMO_PASSWORD, role="student")
            students.append(Student.objects.create(user=user, full_name=full_name))

        for i, (club_i, text, with_image, event) in enumerate(APPROVED_POSTS):
            post = Post(club=clubs[club_i], content=text, status=Post.Status.APPROVED,
                        reviewed_by=admin, reviewed_at=now)
            if with_image:
                post.image.save(f"post{i}.jpg", demo_image(1080, 720, *specs[club_i][3], seed=100 + i), save=False)
            post.save()
            # spread the posts in time so the feed order is visible
            Post.objects.filter(pk=post.pk).update(created_at=now - timedelta(hours=3 * i + 1))
            if event:
                title, days, location = event
                Event.objects.create(post=post, title=title, location=location,
                                     event_date=now + timedelta(days=days, hours=2))

        pending = Post.objects.create(club=clubs[1], status=Post.Status.PENDING,
                                      content="Atelier Git et GitHub pour débutants, jeudi à 14h.")
        Event.objects.create(post=pending, title="Atelier Git", event_date=now + timedelta(days=4), location="Salle B12")
        Post.objects.create(club=clubs[2], status=Post.Status.PENDING,
                            content="Nous recrutons de nouveaux membres pour la saison 2027 !")
        Post.objects.create(club=clubs[3], status=Post.Status.DECLINED, reviewed_by=admin, reviewed_at=now,
                            content="Vente de maillots (publication refusée : informations manquantes).")

        Reclamation.objects.create(student=students[0], club=clubs[1], subject="Salle de l'atelier",
                                   message="La salle annoncée pour l'atelier est trop petite pour tout le monde.")
        Reclamation.objects.create(student=students[1], club=clubs[0], subject="Horaires de la bibliothèque",
                                   message="Est-il possible d'ouvrir la bibliothèque plus tard pendant les examens ?")

        self.stdout.write(self.style.SUCCESS(
            f"Created {User.objects.filter(email__in=demo_emails()).count()} accounts, "
            f"{Post.objects.filter(club__in=clubs).count()} posts, {Event.objects.filter(post__club__in=clubs).count()} events, "
            f"{Reclamation.objects.filter(club__in=clubs).count()} reclamations. Password for every account: {DEMO_PASSWORD}"
        ))
