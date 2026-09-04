from django.contrib import admin
from users.models import CustomUser
from django.contrib.auth.admin import UserAdmin


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ["id", "email", "first_name", "last_name",
                    "registration_source", "is_active", "last_login"]
    ordering = ["email"]
    list_filter = ["registration_source", "is_active", "is_staff"]
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name", "last_login",
                                      "avatar", "phone_number", "birthdate", "is_staff")}),
        ("Registration", {"fields": ("registration_source",)}),
    )
    list_editable = ["is_active"]