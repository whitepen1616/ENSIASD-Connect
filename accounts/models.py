"""
TEMPORARY STUB, written by Aymane only so the accounts app can run and be tested.

Ghofrane owns the real models.py (see design/schema.sql). When hers is ready,
REPLACE this whole file. The accounts app only relies on these names:

    User.email (unique, USERNAME_FIELD), User.role ("student" / "club" / "admin"),
    User.profile_picture (ImageField, optional)
    Club.user (OneToOne, primary key), Club.name, Club.description
    Student.user (OneToOne, primary key)
"""
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    use_in_migrations = True

    def _create(self, email, password, **extra):
        if not email:
            raise ValueError("L'adresse e-mail est obligatoire.")
        user = self.model(email=self.normalize_email(email), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra):
        extra.setdefault("role", "student")
        return self._create(email, password, **extra)

    def create_superuser(self, email, password=None, **extra):
        extra.update(role="admin", is_staff=True, is_superuser=True)
        return self._create(email, password, **extra)


class User(AbstractUser):
    ROLE_CHOICES = [("student", "Étudiant"), ("club", "Club"), ("admin", "Administrateur")]

    username = None
    email = models.EmailField("adresse e-mail", unique=True)
    role = models.CharField("rôle", max_length=10, choices=ROLE_CHOICES, default="student")
    profile_picture = models.ImageField(upload_to="profiles/", blank=True, null=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = UserManager()

    def __str__(self):
        return self.email


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True, related_name="student")
    full_name = models.CharField("nom complet", max_length=150)

    def __str__(self):
        return self.full_name


class Club(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True, related_name="club")
    name = models.CharField("nom", max_length=120)
    description = models.TextField("description", blank=True)

    def __str__(self):
        return self.name
