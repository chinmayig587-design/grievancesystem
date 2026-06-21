from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Department, UserProfile, Grievance, GrievanceHistory

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'UserProfile'

class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role')

    def get_role(self, obj):
        try:
            return obj.profile.get_role_display()
        except UserProfile.DoesNotExist:
            return "No Profile"
    get_role.short_description = 'Role'

admin.site.unregister(User)
admin.site.register(User, UserAdmin)

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'description')
    search_fields = ('name', 'code')

@admin.register(Grievance)
class GrievanceAdmin(admin.ModelAdmin):
    list_display = ('tracking_number', 'citizen', 'department', 'category', 'status', 'priority', 'created_at')
    list_filter = ('status', 'priority', 'department', 'created_at')
    search_fields = ('tracking_number', 'title', 'description', 'citizen__username')
    readonly_fields = ('tracking_number', 'created_at', 'updated_at')

@admin.register(GrievanceHistory)
class GrievanceHistoryAdmin(admin.ModelAdmin):
    list_display = ('grievance', 'action', 'action_by', 'timestamp')
    list_filter = ('timestamp', 'action')
    search_fields = ('grievance__tracking_number', 'action', 'remarks')
