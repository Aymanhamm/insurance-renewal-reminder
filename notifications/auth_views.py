from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.urls import reverse
from .models import User
from .forms import UserRegistrationForm, UserLoginForm
from django.db import transaction

def is_admin(user):
    """Check if user is admin"""
    return user.is_authenticated and user.is_admin()

def is_employee_or_admin(user):
    """Check if user is employee or admin"""
    return user.is_authenticated and (user.is_employee() or user.is_admin())

def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                return redirect('home')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()
    
    return render(request, 'notifications/login.html', {'form': form})

def logout_view(request):
    """User logout view"""
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been logged out successfully.')
        return redirect('login')
    return redirect('home')

@login_required
@user_passes_test(is_admin)
def register_employee(request):
    """Admin view to create new employee accounts"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    user = form.save(commit=False)
                    user.user_type = 'EMPLOYEE'
                    user.created_by = request.user
                    user.save()
                    messages.success(request, f'Employee account created successfully for {user.username}')
                    return redirect('manage_users')
            except Exception as e:
                messages.error(request, f'Error creating employee: {str(e)}')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'notifications/register_employee.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def manage_users(request):
    """Admin view to manage all users"""
    users = User.objects.all().order_by('-created_at')
    return render(request, 'notifications/manage_users.html', {'users': users})

@login_required
@user_passes_test(is_admin)
def delete_user(request, user_id):
    """Admin view to delete a user"""
    if request.method == 'POST':
        try:
            user_to_delete = User.objects.get(id=user_id)
            if user_to_delete == request.user:
                messages.error(request, 'You cannot delete your own account.')
            else:
                username = user_to_delete.username
                user_to_delete.delete()
                messages.success(request, f'User {username} has been deleted successfully.')
        except User.DoesNotExist:
            messages.error(request, 'User not found.')
        except Exception as e:
            messages.error(request, f'Error deleting user: {str(e)}')
    
    return redirect('manage_users')
