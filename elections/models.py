from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

class Election(models.Model):
    title = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    results_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return self.title

    @property
    def is_voting_open(self):
        now = timezone.now()
        return self.is_active and self.start_date <= now <= self.end_date
    
    @property
    def is_finished(self):
        return timezone.now() > self.end_date

    def clean(self):
        if self.start_date and self.end_date and self.start_date >= self.end_date:
            raise ValidationError(_('The start date must be before the end date.'))
        super().clean()

class Candidate(models.Model):
    election = models.ForeignKey(Election, on_delete=models.CASCADE, related_name='candidates')
    name = models.CharField(max_length=255)
    
    # Candidate profile details
    profile_photo = models.ImageField(upload_to='candidates/%Y/%m/%d/', blank=True, null=True)
    contact_email = models.EmailField(blank=True, null=True)
    manifesto = models.TextField(blank=True, help_text="A brief statement or manifesto from the candidate.")
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('election', 'name')
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.election.title})"
