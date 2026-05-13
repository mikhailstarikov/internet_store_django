from django.urls import path
from . import views

urlpatterns = [

    path('sign-in/', views.sign_in, name='sign-in'),
    path('sign-in', views.sign_in, name='sign-in-no-slash'),

    path('sign-up/', views.sign_up, name='sign-up'),
    path('sign-up', views.sign_up, name='sign-up-no-slash'),

    path('sign-out/', views.sign_out, name='sign-out'),
    path('sign-out', views.sign_out, name='sign-out-no-slash'),

    path('profile/', views.profile, name='profile'),
    path('profile', views.profile, name='profile-no-slash'),

    path('profile/avatar/', views.profile_avatar, name='profile-avatar'),
    path('profile/avatar', views.profile_avatar, name='profile-avatar-no-slash'),

    path('profile/password/', views.profile_password, name='profile-password'),
    path('profile/password', views.profile_password, name='profile-password-no-slash'),
]