


from apps.utils.base_models import BaseModel
from apps.utils.user_manager import UserManager   
from django.db import models
import hashlib
import secrets
from django.utils.crypto import constant_time_compare
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import AbstractUser
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey

def hash_key(raw:str)->str:
    return hashlib.sha256(raw.encode()).hexdigest()

def generate_prefix_raw():
    prefix = f"sk_{secrets.token_hex(6)}"
    raw = f"{prefix}.{secrets.token_urlsafe(32)}"

    return prefix, raw

class User(AbstractUser):
    username = None

    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    client_content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        related_name="user_client",
        null=True,
        blank=True
    )
    client_object_id = models.PositiveIntegerField(
        null=True,
        blank=True
    )
    client = GenericForeignKey(
        "client_content_type", 
        "client_object_id"
    )
    created_at = models.DateTimeField(auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, blank=True, null=True)
     
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = UserManager()    
    class Meta:
        indexes = [
            models.Index(
                fields=["first_name", "last_name", "email"]
            )
        ]

    def activate_api_key(self, *args, **kwargs):
        if not self.is_api_key:
            self.is_api_key = True
            super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.get_full_name()}: {'Client' if not self.is_staff else 'Admin'}"

class Enquiries(BaseModel):
    enquirer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="enquiries",
    ) 
    client_content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        related_name="enquiry_client",
        null=True,
        blank=True
    )
    client_object_id = models.PositiveIntegerField(
        null=True,
        blank=True
    )
    client = GenericForeignKey(
        "client_content_type", 
        "client_object_id"
    )
    class Meta:
        app_label = "users"
        db_table = "enquiries"
        verbose_name = _("Enquiries")
        verbose_name_plural = _("Enquiries")
        ordering = ["-created_at"]

    def __str__(self):
            return f"Enquirer {self.user.email}"

class APIKey(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name= "api_keys"
    )
    name = models.CharField(max_length=100, blank=True, null=True)
    prefix = models.CharField(max_length=16, unique=True, editable=False)
    hashed_key = models.CharField(max_length=64, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.get_full_name()}: {self.name} ({self.prefix})"

    @classmethod
    def issue(cls, user , name=None, expires_at=None):
        prefix, raw = generate_prefix_raw()
        instance = cls.objects.create(
            user = user,
            name = name,
            expires_at = expires_at,
            prefix = prefix,
            hashed_key= hash_key(raw)
        )

        return instance, raw
    
    @classmethod
    def regenerate(cls,api_key_instance:APIKey ,name=None, expires_at=None):
        prefix, raw = generate_prefix_raw()
        api_key_instance.prefix = prefix
        api_key_instance.hashed_key = hash_key(raw)
        api_key_instance.name = name
        api_key_instance.revoked_at= None
        api_key_instance.created_at= timezone.now()
        api_key_instance.expires_at = expires_at

        api_key_instance.save()
        return api_key_instance, raw

    def revoke(self, time):
        if not self.expires_at:
            self.expires_at = timezone.now()
            self.save(update_fields=["revoked_at"])
            
    @property
    def is_active(self):
        expired = self.expires_at and self.expires_at <= timezone.now()
        return not self.revoked_at and not expired

    def matches(self, raw):
        return constant_time_compare(self.hashed_key, hash_key(raw))