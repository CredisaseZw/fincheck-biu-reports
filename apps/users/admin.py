from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils import timezone
from .models import User, APIKey, generate_prefix_raw, hash_key


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    model = User
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "password1", "password2", "is_staff", "is_superuser"),
            },
        ),
    )

    list_display = ("email", "first_name", "last_name", "is_staff", "is_active")
    list_filter = ("is_staff", "is_active", "is_superuser")
    search_fields = ("email", "first_name", "last_name")
    ordering = ("email",)
    filter_horizontal = ("groups", "user_permissions")


@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):
    model = APIKey

    fieldsets = (
        (None, {"fields": ("user", "name")}),
        ("Key", {"fields": ("prefix", "hashed_key")}),
        ("Lifecycle", {"fields": ("created_at", "expires_at", "revoked_at")}),
    )
    readonly_fields = ("prefix", "hashed_key", "created_at")

    list_display = (
        "user",
        "name",
        "prefix",
        "active",
        "created_at",
        "expires_at",
        "revoked_at",
    )
    list_filter = ("revoked_at", "expires_at", "created_at")
    search_fields = ("user__email", "name", "prefix")
    ordering = ("-created_at",)
    raw_id_fields = ("user",)
    actions = ["revoke_keys", "regenerate_keys"]

    @admin.display(boolean=True, description="Active")
    def active(self, obj):
        return obj.is_active

    def save_model(self, request, obj, form, change):
        if not change:
            prefix, raw = generate_prefix_raw()
            obj.prefix = prefix
            obj.hashed_key = hash_key(raw)
            super().save_model(request, obj, form, change)
            messages.warning(
                request,
                f"Copy this key now, it will not be shown again: {raw}",
            )
        else:
            super().save_model(request, obj, form, change)

    @admin.action(description="Revoke selected API keys")
    def revoke_keys(self, request, queryset):
        updated = queryset.filter(revoked_at__isnull=True).update(
            revoked_at=timezone.now()
        )
        self.message_user(request, f"{updated} key(s) revoked.", messages.SUCCESS)

    @admin.action(description="Regenerate selected API keys")
    def regenerate_keys(self, request, queryset):
        for key in queryset:
            _, raw = APIKey.regenerate(
                key, name=key.name, expires_at=key.expires_at
            )
            messages.warning(
                request,
                f"New key for {key.user.email}, copy it now: {raw}",
            )
            