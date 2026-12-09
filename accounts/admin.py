"""
Django admin: this is where the BDE creates student and club accounts.

To create an account: Users > Add user (email, role, password), then fill the
"Student" block OR the "Club" block that matches the role, and save.
"""
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import BaseUserCreationForm, UserChangeForm

from .models import Club, Student

User = get_user_model()


class UserCreationForm(BaseUserCreationForm):
    class Meta(BaseUserCreationForm.Meta):
        model = User
        fields = ("email", "role")
        field_classes = {}


class UserEditForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"
        field_classes = {}


class StudentInline(admin.StackedInline):
    model = Student
    can_delete = False
    max_num = 1
    extra = 1
    verbose_name_plural = "Student (fill only if the role is student)"


class ClubInline(admin.StackedInline):
    model = Club
    can_delete = False
    max_num = 1
    extra = 1
    verbose_name_plural = "Club (fill only if the role is club or admin)"


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    add_form = UserCreationForm
    form = UserEditForm
    ordering = ("email",)
    list_display = ("email", "role", "is_active")
    list_filter = ("role", "is_active")
    search_fields = ("email",)
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Profil", {"fields": ("role", "profile_picture")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "role", "password1", "password2")}),
    )
    inlines = [StudentInline, ClubInline]

    def save_model(self, request, obj, form, change):
        # The BDE admin account must be able to use this admin site.
        if obj.role == "admin":
            obj.is_staff = True
            obj.is_superuser = True
        super().save_model(request, obj, form, change)
