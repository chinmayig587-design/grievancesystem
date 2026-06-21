import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from .models import Department, UserProfile, Grievance, GrievanceHistory
from .forms import CitizenRegistrationForm, GrievanceForm, OfficerActionForm

# Custom Decorators for Role Checking
def citizen_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        try:
            profile = request.user.profile
            if profile.role != 'CITIZEN':
                messages.error(request, "Access denied. Only citizens can access this page.")
                return redirect('dashboard_redirect')
        except UserProfile.DoesNotExist:
            messages.error(request, "Access denied. User profile not found.")
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def officer_required(view_func):
    @login_required
    def _wrapped_view(request, *args, **kwargs):
        try:
            profile = request.user.profile
            if profile.role not in ['OFFICER', 'ADMIN']:
                messages.error(request, "Access denied. Only department officials can access this page.")
                return redirect('dashboard_redirect')
        except UserProfile.DoesNotExist:
            messages.error(request, "Access denied. Official profile not found.")
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


# Public Views
def home(request):
    tracking_number = request.GET.get('tracking_number', '').strip()
    grievance = None
    history = None
    error_msg = None
    
    if tracking_number:
        try:
            grievance = Grievance.objects.get(tracking_number=tracking_number)
            # Retrieve timeline in chronological order
            history = grievance.history.all().order_by('timestamp')
        except Grievance.DoesNotExist:
            error_msg = f"No grievance found with tracking number '{tracking_number}'."

    # Dashboard-like landing page statistics
    total_count = Grievance.objects.count()
    resolved_count = Grievance.objects.filter(status='RESOLVED').count()
    pending_count = Grievance.objects.filter(status='PENDING').count()
    process_count = Grievance.objects.filter(status='UNDER_PROCESS').count()
    
    resolution_rate = 0
    if total_count > 0:
        resolution_rate = round((resolved_count / total_count) * 100, 1)

    context = {
        'grievance': grievance,
        'history': history,
        'error_msg': error_msg,
        'tracking_number': tracking_number,
        'total_count': total_count,
        'resolved_count': resolved_count,
        'pending_count': pending_count,
        'process_count': process_count,
        'resolution_rate': resolution_rate,
    }
    return render(request, 'grievances/home.html', context)


# Registration & Authentication
def register_citizen(request):
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')
        
    if request.method == 'POST':
        form = CitizenRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome {user.username}! Your account has been registered successfully.")
            return redirect('citizen_dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CitizenRegistrationForm()
    return render(request, 'grievances/register.html', {'form': form})


def login_user(request):
    if request.user.is_authenticated:
        return redirect('dashboard_redirect')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard_redirect')
        messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'grievances/login.html', {'form': form})


def logout_user(request):
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect('home')


@login_required
def dashboard_redirect(request):
    try:
        profile = request.user.profile
        if profile.role in ['OFFICER', 'ADMIN']:
            return redirect('officer_dashboard')
        else:
            return redirect('citizen_dashboard')
    except UserProfile.DoesNotExist:
        # Safe default
        return redirect('citizen_dashboard')


# Citizen Views
@citizen_required
def citizen_dashboard(request):
    grievances = Grievance.objects.filter(citizen=request.user).order_by('-created_at')
    
    pending_count = grievances.filter(status='PENDING').count()
    process_count = grievances.filter(status='UNDER_PROCESS').count()
    resolved_count = grievances.filter(status='RESOLVED').count()
    rejected_count = grievances.filter(status='REJECTED').count()

    context = {
        'grievances': grievances,
        'pending_count': pending_count,
        'process_count': process_count,
        'resolved_count': resolved_count,
        'rejected_count': rejected_count,
    }
    return render(request, 'grievances/citizen_dashboard.html', context)


@citizen_required
def file_grievance(request):
    if request.method == 'POST':
        form = GrievanceForm(request.POST, request.FILES)
        if form.is_valid():
            grievance = form.save(commit=False)
            grievance.citizen = request.user
            grievance.status = 'PENDING'
            grievance.save()

            # Create first timeline history
            GrievanceHistory.objects.create(
                grievance=grievance,
                action_by=request.user,
                action="Grievance Submitted",
                remarks="Citizen submitted the grievance on the portal."
            )
            messages.success(request, f"Grievance submitted successfully! Tracking Number: {grievance.tracking_number}")
            return redirect('citizen_dashboard')
        else:
            messages.error(request, "Failed to submit grievance. Please verify details.")
    else:
        form = GrievanceForm()
    return render(request, 'grievances/file_grievance.html', {'form': form})


# Shareable Grievance Details & Timeline
@login_required
def grievance_detail(request, pk):
    grievance = get_object_or_404(Grievance, pk=pk)
    profile = request.user.profile

    # Privacy check: Citizen can only view their own
    if profile.role == 'CITIZEN' and grievance.citizen != request.user:
        messages.error(request, "Permission Denied: You cannot view this grievance.")
        return redirect('citizen_dashboard')

    # Privacy check: Officer can only view their department's grievances (unless admin)
    if profile.role == 'OFFICER' and profile.department != grievance.department:
        messages.error(request, "Permission Denied: Grievance does not belong to your department.")
        return redirect('officer_dashboard')

    history = grievance.history.all().order_by('timestamp')
    context = {
        'grievance': grievance,
        'history': history,
        'profile': profile
    }
    return render(request, 'grievances/grievance_detail.html', context)


# Officer views
@officer_required
def officer_dashboard(request):
    profile = request.user.profile
    
    if profile.role == 'ADMIN':
        grievances = Grievance.objects.all().order_by('-created_at')
        dept_name = "All Departments (Admin Mode)"
    else:
        dept = profile.department
        if dept:
            grievances = Grievance.objects.filter(department=dept).order_by('-created_at')
            dept_name = dept.name
        else:
            grievances = Grievance.objects.none()
            dept_name = "No Department Assigned"

    # Status counts
    pending_count = grievances.filter(status='PENDING').count()
    process_count = grievances.filter(status='UNDER_PROCESS').count()
    resolved_count = grievances.filter(status='RESOLVED').count()
    rejected_count = grievances.filter(status='REJECTED').count()

    # Category counts for charts
    categories = {}
    for g in grievances:
        categories[g.category] = categories.get(g.category, 0) + 1
    
    category_labels = json.dumps(list(categories.keys()))
    category_data = json.dumps(list(categories.values()))

    context = {
        'grievances': grievances,
        'pending_count': pending_count,
        'process_count': process_count,
        'resolved_count': resolved_count,
        'rejected_count': rejected_count,
        'category_labels': category_labels,
        'category_data': category_data,
        'department_name': dept_name
    }
    return render(request, 'grievances/officer_dashboard.html', context)


@officer_required
def officer_action(request, pk):
    grievance = get_object_or_404(Grievance, pk=pk)
    profile = request.user.profile

    if profile.role != 'ADMIN' and grievance.department != profile.department:
        messages.error(request, "Permission Denied: Grievance does not belong to your department.")
        return redirect('officer_dashboard')

    if request.method == 'POST':
        form = OfficerActionForm(request.POST, request.FILES, instance=grievance)
        if form.is_valid():
            prev_status = grievance.status
            updated_grievance = form.save(commit=False)
            updated_grievance.save()

            remarks = form.cleaned_data['remarks']
            status_display = updated_grievance.get_status_display()
            attachment = request.FILES.get('attachment')

            action_text = f"Action taken by Officer: Status updated to '{status_display}'"
            if prev_status != updated_grievance.status:
                action_text = f"Status updated to '{status_display}'"

            # Create history timeline node
            GrievanceHistory.objects.create(
                grievance=updated_grievance,
                action_by=request.user,
                action=action_text,
                remarks=remarks,
                attachment=attachment
            )
            messages.success(request, f"Grievance {grievance.tracking_number} updated successfully.")
            return redirect('grievance_detail', pk=grievance.pk)
    else:
        form = OfficerActionForm(instance=grievance)

    return render(request, 'grievances/officer_action.html', {
        'form': form,
        'grievance': grievance
    })
