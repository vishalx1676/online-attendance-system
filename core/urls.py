"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from mainApp import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path("__reload__/",include("django_browser_reload.urls")),
    path("",views.home),
    path("about/",views.about),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('manage-staff/', views.manage_staff_view, name='manage_staff'),
    path('manage-students/', views.manage_students_view, name='manage_students'),
    path('leave-requests/', views.admin_leave_requests_view, name='admin_leave_requests'),
    path('attendance-records/', views.admin_attendance_records_view, name='admin_attendance_records'),
    path('reports/', views.reports_view, name='reports'),

    path('profile/', views.profile_view, name='profile'),

    path('mark-attendance/', views.mark_attendance_view, name='mark_attendance'),
    path('my-attendance/', views.staff_my_attendance_view, name='staff_my_attendance'),
    path('apply-leave/', views.apply_leave_view, name='apply_leave'),
    path('leave-status/', views.leave_status_view, name='leave_status'),

    # Student URLs
    # STAFF URLS
    path('manage-staff/delete/<int:staff_id>/', views.delete_staff, name='delete_staff'),
    path('manage-staff/edit/<int:staff_id>/', views.edit_staff, name='edit_staff'),

    # STUDENT URLS (Add these too if they are missing)
    path('manage-students/delete/<int:student_id>/', views.delete_student, name='delete_student'),
    path('manage-students/edit/<int:student_id>/', views.edit_student, name='edit_student'),

]
