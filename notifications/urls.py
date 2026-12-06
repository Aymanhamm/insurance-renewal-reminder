from django.urls import path
from . import views
from . import auth_views

urlpatterns = [
    # Authentication URLs
    path('login/', auth_views.login_view, name='login'),
    path('logout/', auth_views.logout_view, name='logout'),
    path('register-employee/', auth_views.register_employee, name='register_employee'),
    path('manage-users/', auth_views.manage_users, name='manage_users'),
    path('delete-user/<int:user_id>/', auth_views.delete_user, name='delete_user'),
    
    # Main application URLs (require login)
    path('', views.home, name='home'),
    path('upload/', views.upload_excel, name='upload'),
    path('journal/', views.journal, name='journal'),
    path('trigger/', views.manual_trigger, name='manual_trigger'),
]
