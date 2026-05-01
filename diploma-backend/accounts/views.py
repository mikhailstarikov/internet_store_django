from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .serializers import UserSerializer, RegisterSerializer, ChangePasswordSerializer
from .models import Profile


@api_view(['POST'])
@permission_classes([AllowAny])
def sign_in(request):
    """POST /sign-in (params: username, password)"""
    username = request.query_params.get('username') or request.data.get('username')
    password = request.query_params.get('password') or request.data.get('password')

    user = authenticate(request, username=username, password=password)

    if user is not None:
        login(request, user)
        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)
    else:
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@permission_classes([AllowAny])
def sign_up(request):
    """POST /sign-up (params: name, username, password)"""
    name = request.query_params.get('name') or request.data.get('name')
    username = request.query_params.get('username') or request.data.get('username')
    password = request.query_params.get('password') or request.data.get('password')

    if not all([name, username, password]):
        return Response({"error": "All fields required"}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(username=username).exists():
        return Response({"error": "Username already exists"}, status=status.HTTP_400_BAD_REQUEST)

    serializer = RegisterSerializer(data={'name': name, 'username': username, 'password': password})
    if serializer.is_valid():
        user = serializer.save()
        login(request, user)  # Автоматический вход после регистрации
        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def sign_out(request):
    """POST /sign-out"""
    logout(request)
    return Response({"status": "success"}, status=status.HTTP_200_OK)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def profile(request):
    """GET /profile - получить данные"""
    user = request.user

    if request.method == 'GET':
        serializer = UserSerializer(user)
        return Response(serializer.data)

    elif request.method == 'POST':
        # Обновление данных (fullName -> first_name/last_name, email, phone)
        data = request.data

        if 'fullName' in data:
            parts = data['fullName'].split(' ', 1)
            user.first_name = parts[0]
            user.last_name = parts[1] if len(parts) > 1 else ''

        if 'email' in data:
            user.email = data['email']

        user.save()

        # Обновление телефона в профиле
        if 'phone' in data:
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.phone = data['phone']
            profile.save()

        # Обновление аватарки (если пришла в файлах, это отдельный эндпоинт по Swagger, но можно тут)
        if 'avatar' in request.FILES:
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.avatar = request.FILES['avatar']
            profile.save()

        return Response(UserSerializer(user).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def profile_avatar(request):
    """POST /profile/avatar"""
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)

    if 'avatar' in request.FILES:
        profile.avatar = request.FILES['avatar']
        profile.save()
        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)

    return Response({"error": "No file"}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def profile_password(request):
    """POST /profile/password"""
    serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        serializer.save()
        return Response({"status": "success"}, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)