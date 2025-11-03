import random
from django.core.mail import send_mail
from django.conf import settings
from voting.models import OTPToken
from django.utils import timezone

def generate_otp(length=6):
    """Generates a random 6-digit OTP."""
    return "".join([str(random.randint(0, 9)) for _ in range(length)])

def send_otp_email(user, purpose="LOGIN"):
    """
    Generates an OTP, saves it to the database, and sends it to the user's email.
    """
    # Invalidate any existing unused tokens for the same user and purpose
    OTPToken.objects.filter(user=user, purpose=purpose, is_used=False, expires_at__gt=timezone.now()).update(is_used=True)

    otp = generate_otp()
    
    # Create the new token
    OTPToken.objects.create(
        user=user,
        token=otp,
        purpose=purpose
    )

    if purpose == "LOGIN":
        subject = "Your One-Time Login Code"
        message = f"Your one-time login code is: {otp}. This code will expire in 5 minutes. Do not share this code with anyone."
    elif purpose == "VOTE":
        subject = "Confirm Your Vote - One-Time Code"
        message = f"To confirm your vote, please use this one-time code: {otp}. This code will expire in 5 minutes. Do not share this code with anyone."
    else:
        subject = "Your One-Time Code"
        message = f"Your one-time code is: {otp}. This code will expire in 5 minutes."

    # NOTE: In a real-world scenario, this should be an asynchronous task (e.g., Celery)
    # to prevent blocking the user's request while the email is being sent.
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending email to {user.email}: {e}")
        return False

def verify_otp(user, otp_code, purpose="LOGIN"):
    """
    Verifies an OTP code against the latest valid token for a user and purpose.
    Returns the OTPToken object if valid, None otherwise.
    """
    try:
        token = OTPToken.objects.filter(
            user=user,
            purpose=purpose,
            token=otp_code,
            is_used=False,
            expires_at__gt=timezone.now()
        ).latest('created_at')

        # Mark the token as used upon successful verification
        token.is_used = True
        token.save()
        return token
    except OTPToken.DoesNotExist:
        return None
