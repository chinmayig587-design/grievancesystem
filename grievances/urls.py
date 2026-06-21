from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_citizen, name='register'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('dashboard/redirect/', views.dashboard_redirect, name='dashboard_redirect'),
    path('citizen/dashboard/', views.citizen_dashboard, name='citizen_dashboard'),
    path('citizen/file/', views.file_grievance, name='file_grievance'),
    path('grievance/<int:pk>/', views.grievance_detail, name='grievance_detail'),
    path('officer/dashboard/', views.officer_dashboard, name='officer_dashboard'),
    path('officer/grievance/<int:pk>/action/', views.officer_action, name='officer_action'),
]
