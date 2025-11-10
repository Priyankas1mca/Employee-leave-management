from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from .forms import UserRegistrationForm, LeaveRequestForm
from .models import Employee, LeaveRequest
from django.utils import timezone
from django.core.mail import send_mail

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

def home(request):
   
    return render(request, 'home.html')



def register_view(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            # create Employee profile
            Employee.objects.create(
                user=user,
                department=form.cleaned_data['department'],
                date_joined=form.cleaned_data['date_joined']
            )
            messages.success(request, "Registration successful. Please log in.")
            return redirect('leave_app:login')
    else:
        form = UserRegistrationForm()
    return render(request, 'register.html', {'form': form})

# leave_app/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.urls import reverse
from django.contrib import messages

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Redirect to admin if user is staff (or superuser)
            if user.is_staff or user.is_superuser:
                return redirect(reverse('admin:index'))
            # Otherwise redirect to normal user page
            return redirect('leave_app:my_leaves')
        else:
            messages.error(request, "Invalid credentials")
    return render(request, 'login.html')



def logout_view(request):
    logout(request)
    return redirect('leave_app:login')

@login_required
def apply_leave(request):
    employee = get_object_or_404(Employee, user=request.user)
    if request.method == 'POST':
        form = LeaveRequestForm(request.POST)
        if form.is_valid():
            leave = form.save(commit=False)
            # validate dates
            if leave.end_date < leave.start_date:
                form.add_error('end_date', 'End date must be after start date')
            else:
                leave.employee = employee
                leave.save()
                # optional: notify admin(s)
                # send_mail('New leave applied', f'{request.user.username} applied for leave.', 'from@example.com', ['admin@example.com'])
                messages.success(request, "Leave applied successfully.")
                return redirect('leave_app:my_leaves')
    else:
        form = LeaveRequestForm()
    return render(request, 'apply_leave.html', {'form': form})

@login_required
def my_leaves(request):
    employee = get_object_or_404(Employee, user=request.user)
    leaves = employee.leave_requests.all()
    return render(request, 'view_leaves.html', {'leaves': leaves})

# Staff-only view to see all requests
def is_staff(user):
    return user.is_staff

@user_passes_test(is_staff)
def all_leave_requests(request):
    leaves = LeaveRequest.objects.select_related('employee__user').all()
    if request.method == 'POST':
        # approving/rejecting via form submit (simple example)
        action = request.POST.get('action')
        leave_id = request.POST.get('leave_id')
        leave = get_object_or_404(LeaveRequest, id=leave_id)
        if action == 'approve':
            leave.status = LeaveRequest.STATUS_APPROVED
            leave.admin_comment = request.POST.get('admin_comment', '')
            leave.save()
            # optional notify employee by email
            send_mail(
                'Leave update',
                f'Your leave from {leave.start_date} to {leave.end_date} has been approved.',
                'priyankanarayana12@gmail.com',
                [leave.employee.user.email],
                fail_silently=True
            )
        elif action == 'reject':
            leave.status = LeaveRequest.STATUS_REJECTED
            leave.admin_comment = request.POST.get('admin_comment', '')
            leave.save()
            send_mail(
                'Leave update',
                f'Your leave from {leave.start_date} to {leave.end_date} has been rejected.',
                'priyankanarayana12@gmail.com',
                [leave.employee.user.email],
                fail_silently=True
            )
        return redirect('leave_app:all_leaves')
    return render(request, 'all_leave_requests.html', {'leaves': leaves})
