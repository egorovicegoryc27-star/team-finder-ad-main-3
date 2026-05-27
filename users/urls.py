from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'users'

urlpatterns = [
    path('login/', views.custom_login, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('register/', views.register, name='register'),
    path('list/', views.user_list, name='list'),
    path('<int:pk>/', views.user_detail, name='detail'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
]