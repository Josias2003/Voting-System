from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.translation import gettext_lazy as _

class CustomUserManager(BaseUserManager):
    """
    Custom user model manager where email is the unique identifiers
    for authentication instead of usernames.
    """
    def create_user(self, email, password, **extra_fields):
        """
        Create and save a User with the given email and password.
        """
        if not email:
            raise ValueError(_('The Email must be set'))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password, **extra_fields):
        """
        Create and save a SuperUser with the given email and password.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', 'MANAGER') # Superuser is the top-level manager

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))
        
        return self.create_user(email, password, **extra_fields)

class CustomUser(AbstractUser):
    # Remove the username field
    username = None

    # Define user roles
    ROLE_CHOICES = (
        ('MANAGER', 'Voting Manager'),
        ('ADMIN', 'Admin'),
        ('VOTER', 'Voter'),
    )

    email = models.EmailField(_('email address'), unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='VOTER')
    
    # For Admin approval workflow (Only Admins need approval)
    is_approved = models.BooleanField(
        _('approved'),
        default=False,
        help_text=_('Designates whether this user (if Admin) has been approved by the Manager.'),
    )

    # Set email as the unique identifier for login
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.email

    # Custom properties for easy role checking
    @property
    def is_manager(self):
        return self.role == 'MANAGER'

    @property
    def is_admin(self):
        return self.role == 'ADMIN'

    @property
    def is_voter(self):
        return self.role == 'VOTER'

    # Override save method to handle admin approval logic
    def save(self, *args, **kwargs):
        # Admins are inactive until approved, unless they are staff/superuser
        if self.role == 'ADMIN' and not self.is_staff and not self.is_superuser:
            self.is_active = self.is_approved
        
        # Voters and Managers are active by default
        elif self.role in ['MANAGER', 'VOTER']:
            self.is_active = True
            self.is_approved = True # Set approved to True for non-admins for simplicity

        super().save(*args, **kwargs)

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
