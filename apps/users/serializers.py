from apps.users.models import User, Enquiries, APIKey
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from apps.utils.helpers import _content_ob_serializer


class WriteUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'email',
            'is_staff',
            'is_active'
        ]
class APIKeySerializer(serializers.ModelSerializer):
    prefix = serializers.SerializerMethodField()
    class Meta:
        model = APIKey
        fields = [
            "prefix",
            "name", 
            "expires_at",
            "created_at", 
            "revoked_at",
            "is_active"
        ]

    def get_prefix(self, instance):
        return f"{instance.prefix}.{'*' * 32}"

class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    i_a = serializers.SerializerMethodField()
    i_s = serializers.SerializerMethodField()
    client = serializers.SerializerMethodField()
    api_keys = APIKeySerializer()
    
    class Meta:
        model = User
        fields = [
            'id',
            'client',
            'full_name',
            'email',
            'i_a',
            'i_s',
            'api_keys'
        ]

    def get_client(self, instance: User):
        if instance.client:
            return _content_ob_serializer(instance.client, True)
        return None
    
    def get_full_name(self, instance: User) -> str:
        return instance.get_full_name()

    def get_i_a(self, instance:User)-> bool:
        return instance.is_active

    def get_i_s(self, instance: User)-> bool:
        return instance.is_staff

class EnquirySerializer(serializers.ModelSerializer):
    enquirer= UserSerializer(read_only=True)
    client= serializers.SerializerMethodField()
    class Meta:
        model = Enquiries
        fields = [
            'enquirer',
            'client',
            'created_at'
        ]

    def get_client(self, instance):
        if instance.client:
            return _content_ob_serializer(instance.client, True)    
        return None
class UserSignInSerializers(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(required=True)

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({"error": "Invalid email or password"})

        if not user.is_active:
            raise serializers.ValidationError({"error": "Account is locked. Contact support."})

        if not user.check_password(password):
            raise serializers.ValidationError({"error": "Invalid email or password"})

        token = RefreshToken.for_user(user)
        return {
            "user": user,
            "token": {
                "access": str(token.access_token),
                "refresh": str(token),
            }
        }   
     

class CreateAPIKeySerializer(serializers.Serializer):
    name= serializers.CharField(required=False,max_length= 100)
    expires_at = serializers.DateTimeField(required =False)

    def validate_expires_at(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError("Expiry must be in the future.")
        return value

class CreateUserSerializer(serializers.Serializer):
    first_name = serializers.CharField(required=True)
    last_name = serializers.CharField(required=True)
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True)

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, min_length=8)
    confirm_password = serializers.CharField(required=True)

    def validate_old_password(self, value):
        user = self.context.get("user")
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate(self, data):
        if data["new_password"] != data["confirm_password"]:
            raise serializers.ValidationError({"confirm_password": "New passwords do not match."})

        if data["old_password"] == data["new_password"]:
            raise serializers.ValidationError({"new_password": "New password must be different from the current password."})

        return data
