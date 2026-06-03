from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, StaffProfile, Student, Attendance, LeaveRequest

class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Role Info', {'fields': ('role',)}),
    )

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(StaffProfile)
admin.site.register(Student)
admin.site.register(Attendance)
admin.site.register(LeaveRequest)