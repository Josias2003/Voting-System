from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

class CustomUserAdmin(UserAdmin):
    # The fields to be used in displaying the User model.
    # These override the definitions on the base UserAdmin
    list_display = ('email', 'role', 'is_approved', 'is_staff', 'is_active')
    list_filter = ('role', 'is_approved', 'is_staff', 'is_active')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'role', 'is_approved')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    # Add email to the search fields
    search_fields = ('email',)
    # Set email as the ordering field
    ordering = ('email',)
    # Use email as the username field
    UserAdmin.fieldsets[1][1]['fields'] = ('first_name', 'last_name', 'email')
    
    # Custom method to display only the relevant fields for the change list
    def get_fieldsets(self, request, obj=None):
        if not obj:
            # Creation form
            return (
                (None, {'fields': ('email', 'password')}),
                ('Personal info', {'fields': ('first_name', 'last_name', 'role')}),
                ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
            )
        # Change form
        return super().get_fieldsets(request, obj)

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        is_superuser = request.user.is_superuser
        
        # Only superusers (Voting Manager) can approve Admins
        if not is_superuser:
            if 'is_approved' in form.base_fields:
                form.base_fields['is_approved'].disabled = True
            if 'role' in form.base_fields:
                form.base_fields['role'].disabled = True
        
        return form

admin.site.register(CustomUser, CustomUserAdmin)
