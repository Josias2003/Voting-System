import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone
from elections.models import Election, Candidate
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

class OTPToken(models.Model):
    """
    Model to store One-Time Password (OTP) tokens for various verification purposes.
    """
    PURPOSE_CHOICES = (
        ("LOGIN", "Login Verification"),
        ("VOTE", "Vote Confirmation"),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="otp_tokens"
    )
    token = models.CharField(
        max_length=6,
        help_text="The 6-digit OTP token."
    )
    purpose = models.CharField(
        max_length=10,
        choices=PURPOSE_CHOICES,
        default="LOGIN"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        # Set the expiration time to 5 minutes from creation
        if not self.id:
            self.expires_at = timezone.now() + timezone.timedelta(minutes=5)
        super().save(*args, **kwargs)

    def is_expired(self):
        """Check if the token has expired."""
        return self.expires_at < timezone.now()

    def __str__(self):
        return f"OTP for {self.user.email} ({self.purpose})"

class Vote(models.Model):
    """
    Model to record a voter's choice.
    The vote is only counted if is_confirmed is True.
    """
    voter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='votes_cast',
        limit_choices_to={'role': 'VOTER'}
    )
    election = models.ForeignKey(
        Election,
        on_delete=models.CASCADE,
        related_name='votes'
    )
    candidate = models.ForeignKey(
        Candidate,
        on_delete=models.CASCADE,
        related_name='votes_received'
    )
    timestamp = models.DateTimeField(auto_now_add=True)
    is_confirmed = models.BooleanField(
        default=False,
        help_text=_("True if the vote has been confirmed via OTP.")
    )

    class Meta:
        # A voter can only cast one confirmed vote per election
        unique_together = ('voter', 'election')
        ordering = ['-timestamp']

    def __str__(self):
        return f"Vote by {self.voter.email} for {self.candidate.name} in {self.election.title}"

    def clean(self):
        # Ensure the candidate belongs to the election
        if self.candidate.election != self.election:
            raise ValidationError(_("The candidate does not belong to the selected election."))
        
        # Ensure the voter is a 'VOTER'
        if self.voter.role != 'VOTER':
            raise ValidationError(_("Only users with the 'VOTER' role can cast a vote."))

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
