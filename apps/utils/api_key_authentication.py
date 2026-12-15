from rest_framework.authentication import BaseAuthentication, get_authorization_header
from apps.users.models import User, APIKey
from rest_framework.exceptions import AuthenticationFailed
from django.utils import timezone
from datetime import timedelta

class APIKeyAuthentication(BaseAuthentication):
    keyword = "Api-Key"

    def authenticate(self, request):
        parts = get_authorization_header(request).split() 
        if not parts or parts[0].lower() != self.keyword.lower().encode():
            return None
        try:
            
            if len(parts) != 2:
                raise ValueError
            raw = parts[1].decode()
        except (ValueError, UnicodeError):
            raise AuthenticationFailed("Invalid API key header.")

        key = (APIKey.objects.select_related("user")
                .filter(prefix=raw.split(".")[0]).first())
        if not key or not key.matches(raw) or not key.is_active or not key.user.is_active:
            raise AuthenticationFailed("Invalid API key.")

        return key.user, key

    def authenticate_header(self, request):
        return self.keyword
