from django.db import models
from django.contrib.auth.models import AbstractUser

# 1. USERS: Admin, Staff & Student
class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('staff', 'Staff'),
        ('student', 'Student'), 
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

# 2. STAFF PROFILE
class StaffProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, primary_key=True)
    emp_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=50)
    designation = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name} ({self.emp_id})"

# 3. STUDENT PROFILE (Now a User, Can Login)
class Student(models.Model):

    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, primary_key=True)
    roll_number = models.CharField(max_length=20, unique=True)
    student_class = models.CharField(max_length=50)
    section = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name} ({self.roll_number})"

# 4. ATTENDANCE TABLE
class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=[('Present', 'Present'), ('Absent', 'Absent')])
    marked_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)

    class Meta:
        unique_together = ['student', 'date']

    def __str__(self):

        return f"{self.student.user.first_name} - {self.date} - {self.status}"


# Staff ki khud ki attendance ke liye naya table
class StaffAttendance(models.Model):
    staff = models.ForeignKey(StaffProfile, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=15, default='Present')
    time_in = models.TimeField(auto_now_add=True)

    class Meta:

        unique_together = ('staff', 'date')

    def __str__(self):
        return f"{self.staff.user.username} - {self.date}"

# 5. STAFF LEAVE SYSTEM
class LeaveRequest(models.Model):
    staff = models.ForeignKey(StaffProfile, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()

    status = models.CharField(max_length=20, default='Pending')
    applied_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.staff.user.first_name} - {self.status}"

