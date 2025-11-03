from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import CustomUser

class EmailAuthenticationForm(AuthenticationForm):
    """
    A custom authentication form that uses email instead of username.
    """
    username = forms.EmailField(
        label="Email",
        max_length=254,
        widget=forms.TextInput(attrs={'autofocus': True})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Rename the 'username' field to 'email' in the form's data
        self.fields['username'].label = "Email"
        self.fields['username'].widget.attrs['placeholder'] = "Enter your email"

class VoterRegistrationForm(forms.ModelForm):
    """
    Form for Admins to register new Voters.
    """
    password = forms.CharField(widget=forms.PasswordInput(), help_text="Temporary password for the voter.")
    
    class Meta:
        model = CustomUser
        fields = ('email', 'first_name', 'last_name', 'password')
        widgets = {
            'email': forms.EmailInput(attrs={'placeholder': 'Voter Email'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last Name'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'VOTER'
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user
