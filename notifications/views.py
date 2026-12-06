from django.shortcuts import render, redirect
from django.urls import reverse
from django.utils import timezone
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .models import UploadedFile, ClientNotification
from .forms import UploadFileForm
from django.db.models import Q
from typing import Dict, Any
from .tasks import process_latest_excel

User = get_user_model()

@login_required
def home(request):
	"""Single page application - handles all functionality"""
	context: Dict[str, Any] = {
		'active_tab': 'home'
	}
	
	# Add users data to context for User Management tab
	if request.user.is_admin():
		context['users'] = User.objects.all().order_by('-date_joined')
		# Add pagination
		from django.core.paginator import Paginator
		paginator = Paginator(context['users'], 10)  # Show 10 users per page
		page_number = request.GET.get('page')
		page_obj = paginator.get_page(page_number)
		context['users'] = page_obj

	# Today context
	today = timezone.localdate()
	today_upload = UploadedFile.objects.filter(uploaded_at__date=today).order_by('-uploaded_at').first()
	today_file_uploaded = today_upload is not None
	can_upload = not today_file_uploaded
	calls_today_count = ClientNotification.objects.filter(notification_type='CALL', time_sent__date=today).count()

	# Handle file upload / replace
	if request.method == 'POST':
		replace_mode = request.POST.get('replace') == '1'
		if today_file_uploaded and not replace_mode:
			# Block new upload; require replace
			context['upload_errors'] = {'file': ['A file has already been uploaded today. Use Replace to change it.']}
			context['active_tab'] = 'upload'
		else:
			# Create or replace
			form = UploadFileForm(request.POST, request.FILES, instance=today_upload if replace_mode and today_upload else None)
			if form.is_valid():
				uploaded_file = form.save()
				# Refresh per-day state after save
				today_upload = UploadedFile.objects.filter(uploaded_at__date=today).order_by('-uploaded_at').first()
				today_file_uploaded = today_upload is not None
				can_upload = not today_file_uploaded
				context['upload_success'] = True
				context['uploaded_file'] = uploaded_file
				context['active_tab'] = 'upload'
			else:
				context['upload_errors'] = form.errors
				context['active_tab'] = 'upload'
	else:
		form = UploadFileForm()

	# Get notifications for journal
	date_str = request.GET.get('date')
	if date_str:
		try:
			filter_date = timezone.datetime.strptime(date_str, '%Y-%m-%d').date()
		except ValueError:
			filter_date = timezone.now().date()
	else:
		filter_date = timezone.now().date()

	notifications = ClientNotification.objects.filter(time_sent__date=filter_date).order_by('-time_sent')

	# Get recent uploads
	recent_uploads = UploadedFile.objects.all().order_by('-uploaded_at')[:5]

	# Add all context data
	context['form'] = form
	context['notifications'] = notifications
	context['filter_date'] = filter_date
	context['recent_uploads'] = recent_uploads
	context['total_notifications'] = ClientNotification.objects.count()
	context['calls_today_count'] = calls_today_count
	context['today_file_uploaded'] = today_file_uploaded
	context['today_upload'] = today_upload
	context['can_upload'] = can_upload

	return render(request, 'notifications/home.html', context)


@login_required
def test_view(request):
	return HttpResponse("Test view is working!")


@login_required
def upload_excel(request):
	if request.method == 'POST':
		form = UploadFileForm(request.POST, request.FILES)
		if form.is_valid():
			uploaded_file = form.save()
			# Placeholder: processing will be handled by scheduled task
			return redirect(reverse('journal'))
	else:
		form = UploadFileForm()
	return render(request, 'notifications/upload.html', {'form': form})


@login_required
def journal(request):
	date_str = request.GET.get('date')
	if date_str:
		try:
			filter_date = timezone.datetime.strptime(date_str, '%Y-%m-%d').date()
		except ValueError:
			filter_date = timezone.now().date()
	else:
		filter_date = timezone.now().date()
	notifications = ClientNotification.objects.filter(time_sent__date=filter_date)
	return render(request, 'notifications/journal.html', {
		'notifications': notifications,
		'filter_date': filter_date,
	})


@login_required
def manual_trigger(request):
	"""Manually trigger the notification processing task"""
	if request.method == 'POST':
		try:
			# Run the task directly without Celery (bypass the @app.task decorator)
			from .tasks import process_latest_excel
			# Call the function directly, not as a Celery task
			result = process_latest_excel()
			return JsonResponse({'status': 'success', 'message': 'Task completed successfully', 'result': result})
		except Exception as e:
			return JsonResponse({'status': 'error', 'message': f'Error: {str(e)}'})
	return JsonResponse({'status': 'error', 'message': 'Only POST requests allowed'})
