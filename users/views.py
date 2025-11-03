from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.views import View
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache

from .forms import EmailAuthenticationForm, VoterRegistrationForm
from core.utils import send_otp_email, verify_otp
from .models import CustomUser

# --- Mixins for Role-Based Access Control (RBAC) ---

class RoleRequiredMixin:
    """Mixin to ensure the user has a specific role."""
    required_roles = []

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(reverse_lazy('login'))

        user_role = request.user.role
        if user_role not in self.required_roles:
            messages.error(request, "You do not have permission to access this page.")
            return redirect('dashboard') # Redirect to a safe page

        return super().dispatch(request, *args, **kwargs)

class ManagerRequiredMixin(RoleRequiredMixin):
    required_roles = ['MANAGER']

class AdminRequiredMixin(RoleRequiredMixin):
    required_roles = ['ADMIN']

class VoterRequiredMixin(RoleRequiredMixin):
    required_roles = ['VOTER']

# --- Authentication Views (omitted for brevity, assume they are the same as before) ---

class CustomLoginView(LoginView):
    """
    Step 1 of Login: Authenticate with email/password.
    If successful and user is Manager/Admin, redirect to OTP request.
    If successful and user is Voter, log them in directly (OTP is for vote confirmation).
    """
    form_class = EmailAuthenticationForm
    template_name = 'users/login.html'

    def form_valid(self, form):
        user = form.get_user()
        
        # Check if the user is active (Admin approval check is handled in CustomUser.save)
        if not user.is_active:
            messages.error(self.request, "Your account is awaiting approval from the Voting Manager.")
            return self.form_invalid(form)

        # For Manager and Admin, proceed to OTP verification
        if user.is_manager or user.is_admin:
            # Store user ID in session temporarily before full login
            self.request.session['pre_login_user_id'] = user.id
            return redirect('otp_request')
        
        # For Voter, log in directly
        else:
            login(self.request, user)
            return redirect('dashboard')

class OTPRequestView(View):
    """
    Step 2 of Login: Request an OTP email.
    """
    @method_decorator(never_cache)
    def get(self, request):
        user_id = request.session.get('pre_login_user_id')
        if not user_id:
            messages.error(request, "Session expired or invalid login attempt.")
            return redirect('login')
        
        try:
            user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            messages.error(request, "User not found.")
            return redirect('login')

        # Send the OTP email
        if send_otp_email(user, purpose="LOGIN"):
            messages.info(request, f"A 6-digit verification code has been sent to {user.email}.")
            return render(request, 'users/otp_verify.html', {'email': user.email})
        else:
            messages.error(request, "Could not send OTP email. Please try again.")
            return redirect('login')

class OTPVerifyView(View):
    """
    Step 3 of Login: Verify the OTP code.
    """
    @method_decorator(never_cache)
    def post(self, request):
        otp_code = request.POST.get('otp_code')
        user_id = request.session.get('pre_login_user_id')

        if not user_id or not otp_code:
            messages.error(request, "Invalid request.")
            return redirect('login')

        try:
            user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            messages.error(request, "User not found.")
            return redirect('login')

        # Verify the OTP
        token = verify_otp(user, otp_code, purpose="LOGIN")

        if token:
            # OTP is valid, complete the login
            del request.session['pre_login_user_id']
            login(request, user)
            messages.success(request, "Login successful with Two-Factor Authentication.")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid or expired OTP code.")
            return render(request, 'users/otp_verify.html', {'email': user.email})

    @method_decorator(never_cache)
    def get(self, request):
        user_id = request.session.get('pre_login_user_id')
        if not user_id:
            messages.error(request, "Session expired or invalid login attempt.")
            return redirect('login')
        
        try:
            user = CustomUser.objects.get(id=user_id)
            return render(request, 'users/otp_verify.html', {'email': user.email})
        except CustomUser.DoesNotExist:
            messages.error(request, "User not found.")
            return redirect('login')


# --- Admin Views ---

class VoterRegistrationView(AdminRequiredMixin, View):
    """Admin interface to register new voters."""
    def get(self, request):
        form = VoterRegistrationForm()
        voters = CustomUser.objects.filter(role='VOTER').order_by('email')
        context = {
            'form': form,
            'voters': voters,
            'title': 'Voter Registration',
        }
        return render(request, 'users/voter_registration.html', context)

    def post(self, request):
        form = VoterRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Voter {user.email} registered successfully with temporary password: {form.cleaned_data['password']}.")
            return redirect('voter_registration')
        
        voters = CustomUser.objects.filter(role='VOTER').order_by('email')
        context = {
            'form': form,
            'voters': voters,
            'title': 'Voter Registration',
        }
        return render(request, 'users/voter_registration.html', context)


# --- Placeholder Dashboard View ---

def dashboard_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
    
    context = {
        'role': request.user.get_role_display(),
        'email': request.user.email,
        'is_manager': request.user.is_manager,
        'is_admin': request.user.is_admin,
        'is_voter': request.user.is_voter,
    }
    return render(request, 'users/dashboard.html', context)

# --- Placeholder Logout View ---

def custom_logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')
