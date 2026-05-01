from django.urls import path
from . import views

urlpatterns = [
    path('sign-in/', views.sign_in, name='sign-in'),
    path('sign-up/', views.sign_up, name='sign-up'),
    path('sign-out/', views.sign_out, name='sign-out'),

    path('profile/', views.profile, name='profile'),
    path('profile/avatar/', views.profile_avatar, name='profile-avatar'),
    path('profile/password/', views.profile_password, name='profile-password'),
]