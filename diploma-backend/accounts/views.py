from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.shortcuts import render, redirect
import json
from .serializers import UserSerializer, RegisterSerializer, ChangePasswordSerializer
from .models import Profile


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def sign_in(request):
    """GET - показать форму, POST - авторизовать"""
    if request.method == 'GET':
        if 'text/html' in request.headers.get('Accept', ''):
            return render(request, 'frontend/signIn.html')
        return Response({"detail": "Method 'GET' not allowed"}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

    # POST - авторизация
    data = _get_request_data(request)
    print(f"LOGIN DATA: {data}")

    username = data.get('username')
    password = data.get('password')
    user = authenticate(request, username=username, password=password)

    if user is not None:
        login(request, user)
        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)
    else:
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def sign_up(request):
    """GET - показать форму, POST - зарегистрировать"""
    if request.method == 'GET':
        if 'text/html' in request.headers.get('Accept', ''):
            return render(request, 'frontend/signUp.html')
        return Response({"detail": "Method 'GET' not allowed"}, status=status.HTTP_405_METHOD_NOT_ALLOWED)

    # POST - регистрация
    data = _get_request_data(request)

    print(f"REGISTER DATA: {data}")
    print(f"Content-Type: {request.content_type}")

    name = data.get('name')
    username = data.get('username')
    password = data.get('password')

    if not all([name, username, password]):
        missing = []
        if not name: missing.append('name')
        if not username: missing.append('username')
        if not password: missing.append('password')
        print(f" Missing fields: {missing}")
        return Response({"error": f"Missing fields: {', '.join(missing)}"}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(username=username).exists():
        return Response({"error": "Username already exists"}, status=status.HTTP_400_BAD_REQUEST)

    serializer = RegisterSerializer(data={'name': name, 'username': username, 'password': password})
    if serializer.is_valid():
        user = serializer.save()
        login(request, user)
        return Response(UserSerializer(user).data, status=status.HTTP_200_OK)

    print(f"Serializer errors: {serializer.errors}")
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def sign_out(request):
    """POST - выйти, GET - перенаправить"""
    logout(request)
    if request.method == 'GET':
        return redirect('/')
    return Response({"status": "success"}, status=status.HTTP_200_OK)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def profile(request):
    """GET - данные профиля, POST - обновить"""
    user = request.user

    if request.method == 'GET':
        if 'text/html' in request.headers.get('Accept', ''):
            return render(request, 'frontend/profile.html')
        serializer = UserSerializer(user)
        return Response(serializer.data)

    elif request.method == 'POST':
        data = request.data

        if 'fullName' in data:
            parts = data['fullName'].split(' ', 1)
            user.first_name = parts[0]
            user.last_name = parts[1] if len(parts) > 1 else ''

        if 'email' in data:
            user.email = data['email']

        user.save()

        if 'phone' in data:
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.phone = data['phone']
            profile.save()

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



# ВСПОМОГАТЕЛЬНАЯ ФУНКЦИЯ для получения данных из любого типа запроса
def _get_request_data(request):
    """
    Получает данные из POST-запроса независимо от формата:
    - application/json
    - application/x-www-form-urlencoded
    - multipart/form-data
    """
    # Если данные уже распаршены DRF
    if hasattr(request, 'data') and request.data:
        # Проверяем, не является ли это QueryDict с JSON-ключом
        if hasattr(request.data, 'keys'):
            keys = list(request.data.keys())
            if len(keys) == 1 and keys[0].startswith('{'):
                # Это JSON строка в теле запроса
                try:
                    return json.loads(keys[0])
                except json.JSONDecodeError:
                    pass
        return request.data

    # Если это form-data
    if hasattr(request, 'POST') and request.POST:
        return request.POST.dict()

    # Если есть тело запроса, пытаемся распарсить JSON
    if hasattr(request, 'body') and request.body:
        try:
            return json.loads(request.body)
        except json.JSONDecodeError:
            pass

    return {}