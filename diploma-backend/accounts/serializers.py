from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile


class UserSerializer(serializers.ModelSerializer):
    fullName = serializers.SerializerMethodField()
    phone = serializers.SerializerMethodField()  # ← Безопасное получение
    avatar = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['fullName', 'email', 'phone', 'avatar']

    def get_fullName(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()

    def get_phone(self, obj):
        # Если профиля нет — возвращаем пустую строку
        if hasattr(obj, 'profile'):
            return obj.profile.phone
        return ""

    def get_avatar(self, obj):
        # Если профиля или аватарки нет — возвращаем пустые данные
        if hasattr(obj, 'profile') and obj.profile.avatar:
            return {
                "src": obj.profile.avatar.url,
                "alt": ""
            }
        return {"src": "", "alt": ""}


class RegisterSerializer(serializers.ModelSerializer):
    """Сериализатор для регистрации"""
    name = serializers.CharField(write_only=True) # Имя из swagger

    class Meta:
        model = User
        fields = ['name', 'username', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            first_name=validated_data['name'] # Сохраняем name в first_name
        )
        return user


class ChangePasswordSerializer(serializers.Serializer):
    """Смена пароля"""
    currentPassword = serializers.CharField(write_only=True)
    newPassword = serializers.CharField(write_only=True)

    def validate_currentPassword(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect")
        return value

    def save(self):
        user = self.context['request'].user
        user.set_password(self.validated_data['newPassword'])
        user.save()
        return user