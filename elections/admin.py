from django.contrib import admin
from .models import Election, Candidate

class CandidateInline(admin.TabularInline):
    model = Candidate
    extra = 1
    fields = ('name', 'profile_photo', 'contact_email', 'manifesto')
    readonly_fields = ('created_at',)

@admin.register(Election)
class ElectionAdmin(admin.ModelAdmin):
    list_display = ('title', 'start_date', 'end_date', 'is_active', 'is_voting_open', 'results_published')
    list_filter = ('is_active', 'results_published')
    search_fields = ('title',)
    inlines = [CandidateInline]
    date_hierarchy = 'start_date'
    save_on_top = True

    # Only the Manager should be able to manage elections and candidates.
    def has_view_permission(self, request, obj=None):
        return request.user.is_manager

    def has_add_permission(self, request):
        return request.user.is_manager

    def has_change_permission(self, request, obj=None):
        return request.user.is_manager

    def has_delete_permission(self, request, obj=None):
        return request.user.is_manager

@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('name', 'election', 'contact_email', 'created_at')
    list_filter = ('election',)
    search_fields = ('name', 'election__title')

    # Only the Manager should be able to manage elections and candidates.
    def has_view_permission(self, request, obj=None):
        return request.user.is_manager

    def has_add_permission(self, request):
        return request.user.is_manager

    def has_change_permission(self, request, obj=None):
        return request.user.is_manager

    def has_delete_permission(self, request, obj=None):
        return request.user.is_manager
