from django.shortcuts import get_object_or_404, render,redirect
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from django.utils import timezone
import csv
from django.http import HttpResponse
import datetime
import json
from datetime import timedelta, date
from .models import CustomUser, StaffProfile, Student, Attendance, StaffAttendance, LeaveRequest

# Create your views here.
def home(request):
    return render(request,'home.html')

def about(request):
    return render(request,'about.html')

# --- LOGIN SYSTEM ---
def login_view(request):
    if request.user.is_authenticated:
        return redirect('/dashboard/')

    if request.method == 'POST':
        u_name = request.POST.get('username')
        u_pass = request.POST.get('password')

        # Django check karega username aur password sahi hai ya nahi
        user = authenticate(request, username=u_name, password=u_pass)

        if user is not None:
            login(request, user)
            return redirect('/dashboard/')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')

# --- LOGOUT SYSTEM ---
def logout_view(request):
    logout(request)
    return redirect('/login/')


# --- DYNAMIC DASHBOARD ---
@login_required(login_url='/login/')
def dashboard_view(request):
    today = date.today()


    context = {
        'trend_labels': [],
        'trend_data': [],
        'admin_pie_data': [0, 0],
        'class_labels': [],
        'class_data': [],
        'attendance_percent': 0,

        'total_students': Student.objects.count(),
        'total_staff': StaffProfile.objects.count(),
        'present_today': Attendance.objects.filter(date=today, status='Present').count()
    }

    # ==========================================
    # 👑 ADMIN DYNAMIC DATA
    # ==========================================
    if request.user.role == 'admin' or request.user.is_superuser:
        present_count = context['present_today']
        absent_count = Attendance.objects.filter(date=today, status='Absent').count()
        context['admin_pie_data'] = [present_count, absent_count]

        # Pichle 6 dino ka data nikal rahe hain
        last_7_days = [today - timedelta(days=i) for i in range(5, -1, -1)]
        context['trend_labels'] = [d.strftime('%a') for d in last_7_days]

        trend = []
        for d in last_7_days:
            trend.append(Attendance.objects.filter(date=d, status='Present').count())
        context['trend_data'] = trend

    # ==========================================
    # 👨‍🏫 STAFF DYNAMIC DATA
    # ==========================================
    elif request.user.role == 'staff':
        classes = list(Student.objects.values_list('student_class', flat=True).distinct())
        context['class_labels'] = classes

        c_data = []
        for c in classes:
            total = Attendance.objects.filter(student__student_class=c).count()
            present = Attendance.objects.filter(student__student_class=c, status='Present').count()
            if total > 0:
                c_data.append(round((present / total) * 100))
            else:
                c_data.append(0)
        context['class_data'] = c_data

    # ==========================================
    # 🎓 STUDENT DYNAMIC DATA
    # ==========================================
    elif request.user.role == 'student':
        try:
            student = Student.objects.get(user=request.user)
            total = Attendance.objects.filter(student=student).count()
            present = Attendance.objects.filter(student=student, status='Present').count()
            if total > 0:
                context['attendance_percent'] = round((present / total) * 100)
            context['total_present'] = present
            context['total_days'] = total
            context['recent_attendance'] = Attendance.objects.filter(student=student).order_by('-date')[:5]
        except:
            pass

    return render(request, 'dashboard.html', context)



# ==========================================
# 👨‍🏫 MANAGE STAFF VIEW
# ==========================================
@login_required(login_url='/login/')
def manage_staff_view(request):
    # Security: Sirf Admin ise khol sakta hai
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('/dashboard/')

    if request.method == 'POST':
        u_name = request.POST.get('username')
        u_pass = request.POST.get('password')
        f_name = request.POST.get('first_name')
        l_name = request.POST.get('last_name')
        emp_id = request.POST.get('emp_id')
        dept = request.POST.get('department')
        desig = request.POST.get('designation')

        # Error handling: Check if username or emp_id already exists
        if CustomUser.objects.filter(username=u_name).exists():
            messages.error(request, "Username already exists!")
        elif StaffProfile.objects.filter(emp_id=emp_id).exists():
            messages.error(request, "Employee ID already exists!")
        else:
            # 1. Create the Custom User for login
            user = CustomUser.objects.create_user(
                username=u_name, password=u_pass, role='staff',
                first_name=f_name, last_name=l_name
            )
            # 2. Link it to the Staff Profile
            StaffProfile.objects.create(
                user=user, emp_id=emp_id, department=dept, designation=desig
            )
            messages.success(request, "Staff member added successfully!")
            return redirect('/manage-staff/')

    # Get all staff to display in the table
    staff_list = StaffProfile.objects.all()
    return render(request, 'manage_staff.html', {'staff_list': staff_list})

# ==========================================
# 🎓 MANAGE STUDENTS VIEW
# ==========================================
@login_required(login_url='/login/')
def manage_students_view(request):

    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('/dashboard/')

    if request.method == 'POST':
        u_name = request.POST.get('username')
        u_pass = request.POST.get('password')
        f_name = request.POST.get('first_name')
        l_name = request.POST.get('last_name')
        roll_no = request.POST.get('roll_number')
        s_class = request.POST.get('student_class')
        sec = request.POST.get('section')

        if CustomUser.objects.filter(username=u_name).exists():
            messages.error(request, "Username already exists!")
        elif Student.objects.filter(roll_number=roll_no).exists():
            messages.error(request, "Roll Number already exists!")
        else:
            # 1. Create the Custom User for login
            user = CustomUser.objects.create_user(
                username=u_name, password=u_pass, role='student',
                first_name=f_name, last_name=l_name
            )
            # 2. Link it to the Student Profile
            Student.objects.create(
                user=user, roll_number=roll_no, student_class=s_class, section=sec
            )
            messages.success(request, "Student added successfully!")
            return redirect('/manage-students/')

    # Get all students to display in the table
    student_list = Student.objects.all()
    return render(request, 'manage_students.html', {'student_list': student_list})


# ==========================================
# 👑 ADMIN: MANAGE LEAVE REQUESTS
# ==========================================
@login_required(login_url='/login/')
def admin_leave_requests_view(request):
    # Security: Sirf Admin ise khol sakta hai
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('/dashboard/')

    # Agar Admin ne Approve ya Reject button dabaya
    if request.method == 'POST':
        leave_id = request.POST.get('leave_id')
        action = request.POST.get('action') # 'Approve' ya 'Reject' aayega

        try:
            leave = LeaveRequest.objects.get(id=leave_id)
            if action == 'Approve':
                leave.status = 'Approved'
                messages.success(request, f"Leave approved for {leave.staff.user.first_name}.")
            elif action == 'Reject':
                leave.status = 'Rejected'
                messages.error(request, f"Leave rejected for {leave.staff.user.first_name}.") # Red alert

            leave.save() # Database mein update kar diya
        except LeaveRequest.DoesNotExist:
            messages.error(request, "Error: Leave request not found.")

        return redirect('/leave-requests/')


    all_leaves = LeaveRequest.objects.all().order_by('-applied_on')

    return render(request, 'admin_leave_requests.html', {'all_leaves': all_leaves})


# ==========================================
# 👑 ADMIN: ATTENDANCE RECORDS (WITH FILTERS)
# ==========================================
@login_required(login_url='/login/')
def admin_attendance_records_view(request):
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('/dashboard/')

    classes = Student.objects.values_list('student_class', flat=True).distinct()

    # Naye Filters: Start Date aur End Date
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    filter_class = request.GET.get('class')
    is_download = request.GET.get('export') == 'csv' # Pata karo ki download dabaya hai ya View

    records = Attendance.objects.all().order_by('-date', 'student__roll_number')

    # Date Range Logic
    if start_date and end_date:
        records = records.filter(date__range=[start_date, end_date])
    elif start_date: # Agar sirf start date di hai (Single Date)
        records = records.filter(date=start_date)

    if filter_class:
        records = records.filter(student__student_class=filter_class)

    # ==================================
    # EXCEL/CSV DOWNLOAD LOGIC
    # ==================================
    if is_download:
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="Attendance_Report.csv"'
        writer = csv.writer(response)

        # Excel ke headers
        writer.writerow(['Date', 'Roll No', 'Student Name', 'Class', 'Section', 'Status', 'Marked By'])

        # Data fill karna
        for r in records:
            writer.writerow([
                r.date.strftime("%d-%m-%Y"),
                r.student.roll_number,
                f"{r.student.user.first_name} {r.student.user.last_name}",
                r.student.student_class,
                r.student.section,
                r.status,
                r.marked_by.first_name
            ])
        return response

    context = {
        'records': records,
        'classes': classes,
        'start_date': start_date,
        'end_date': end_date,
        'selected_class': filter_class
    }
    return render(request, 'admin_attendance_records.html', context)


@login_required(login_url='/login/')
def reports_view(request):
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('/dashboard/')

    today = datetime.date.today()

    total_students = Student.objects.count()
    total_staff = StaffProfile.objects.count()
    pending_leaves = LeaveRequest.objects.filter(status='Pending').count()
    present_today = Attendance.objects.filter(date=today, status='Present').count()

    # Dynamic classes fetch kar li
    classes = Student.objects.values_list('student_class', flat=True).distinct()

    context = {
        'total_students': total_students,
        'total_staff': total_staff,
        'pending_leaves': pending_leaves,
        'present_today': present_today,
        'classes': classes,
    }
    return render(request, 'reports.html', context)



# ==========================================
# 📝 MARK ATTENDANCE VIEW (STAFF ROLE)
# ==========================================
@login_required(login_url='/login/')
def mark_attendance_view(request):

    if request.user.role not in ['staff', 'admin']:
        messages.error(request, "You do not have permission to mark attendance.")
        return redirect('/dashboard/')


    classes = Student.objects.values_list('student_class', flat=True).distinct()

    selected_class = request.GET.get('class')
    students = None

    if selected_class:

        students = Student.objects.filter(student_class=selected_class).order_by('roll_number')


    if request.method == 'POST':
        date_selected = request.POST.get('date')

        for student in students:
            status = request.POST.get(f'status_{student.user.id}')

            if status:
                Attendance.objects.update_or_create(
                    student=student,
                    date=date_selected,
                    defaults={
                        'status': status,
                        'marked_by': request.user
                    }
                )

        messages.success(request, f"Attendance for {selected_class} marked successfully!")

        return redirect(f'/mark-attendance/?class={selected_class}')

    context = {
        'classes': classes,
        'selected_class': selected_class,
        'students': students
    }
    return render(request, 'mark_attendance.html', context)


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

@login_required(login_url='/login/')
def staff_my_attendance_view(request):
    if request.user.role != 'staff':
        return redirect('/dashboard/')

    staff_profile = StaffProfile.objects.get(user=request.user)
    today = timezone.now().date()
    already_marked = StaffAttendance.objects.filter(staff=staff_profile, date=today).exists()

    # ==========================================
    # 🔒 ANTI-FRAUD IP SECURITY CHECK
    # ==========================================
    # Apne college ka real IP yahan daalein (Google par 'What is my IP' likh kar check karein)
    # Abhi hum testing ke liye '127.0.0.1' (Localhost) allow kar rahe hain
    ALLOWED_IPS = ['127.0.0.1', '192.168.1.100']

    user_ip = get_client_ip(request)
    is_valid_location = user_ip in ALLOWED_IPS

    # Agar staff "Check In" button dabata hai
    if request.method == 'POST' and not already_marked:
        # Check karo ki IP match hua ya nahi
        if is_valid_location:
            StaffAttendance.objects.create(staff=staff_profile, status='Present')
            messages.success(request, "Check-in successful for today!")
        else:
            # Agar ghar se laga raha hai, toh Error do!
            messages.error(request, f"Access Denied! You are trying to mark attendance from an unauthorized location. (Your IP: {user_ip})")

        return redirect('/my-attendance/')

    my_records = StaffAttendance.objects.filter(staff=staff_profile).order_by('-date')
    total_days = my_records.count()
    present_days = my_records.filter(status='Present').count()
    percent = (present_days / total_days * 100) if total_days > 0 else 0

    context = {
        'records': my_records[:15],
        'already_marked': already_marked,
        'total_days': total_days,
        'present_days': present_days,
        'percent': round(percent, 2),
        'today': today,
        'is_valid_location': is_valid_location
    }
    return render(request, 'staff_my_attendance.html', context)


# ==========================================
# 📝 STAFF: APPLY LEAVE
# ==========================================
@login_required(login_url='/login/')
def apply_leave_view(request):
    if request.user.role != 'staff':
        return redirect('/dashboard/')

    if request.method == 'POST':
        staff_profile = StaffProfile.objects.get(user=request.user)
        s_date = request.POST.get('start_date')
        e_date = request.POST.get('end_date')
        leave_reason = request.POST.get('reason')


        LeaveRequest.objects.create(
            staff=staff_profile,
            start_date=s_date,
            end_date=e_date,
            reason=leave_reason
        )

        messages.success(request, "Leave application submitted successfully!")

        return redirect('/leave-status/')

    return render(request, 'apply_leave.html')

# ==========================================
# 📊 STAFF: LEAVE STATUS
# ==========================================
@login_required(login_url='/login/')
def leave_status_view(request):
    if request.user.role != 'staff':
        return redirect('/dashboard/')

    staff_profile = StaffProfile.objects.get(user=request.user)

    my_leaves = LeaveRequest.objects.filter(staff=staff_profile).order_by('-applied_on')

    return render(request, 'leave_status.html', {'my_leaves': my_leaves})


# ==========================================
# 👤 USER PROFILE & CHANGE PASSWORD
# ==========================================
@login_required(login_url='/login/')
def profile_view(request):
    user = request.user

    # 1. CHANGE PASSWORD LOGIC
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')

        # Check karo ki purana password sahi hai ya nahi
        if not user.check_password(old_password):
            messages.error(request, "Incorrect Old Password.")
        # Check karo ki naye dono password match karte hain ya nahi
        elif new_password != confirm_password:
            messages.error(request, "New Passwords do not match.")
        else:
            # Password theek hai, save kar do
            user.set_password(new_password)
            user.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Password updated successfully!")

        return redirect('/profile/')

    # 2. FETCH PROFILE DETAILS LOGIC
    profile_data = {}
    if user.role == 'student':
        try:
            student = Student.objects.get(user=user)
            profile_data = {'Roll No.': student.roll_number, 'Class': student.student_class, 'Section': student.section}
        except: pass
    elif user.role == 'staff':
        try:
            staff = StaffProfile.objects.get(user=user)
            profile_data = {'Employee ID': staff.employee_id, 'Department': staff.department, 'Designation': staff.designation}
        except: pass

    context = {
        'profile_data': profile_data
    }
    return render(request, 'profile.html', context)



# DELETE STUDENT
@login_required(login_url='/login/')
def delete_student(request, student_id):
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('/dashboard/')

    student = get_object_or_404(Student, user_id=student_id)
    user = student.user
    user.delete() # Deleting the user automatically deletes the student profile (CASCADE)
    messages.success(request, "Student deleted successfully!")
    return redirect('/manage-students/')

# EDIT STUDENT
@login_required(login_url='/login/')
def edit_student(request, student_id):
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('/dashboard/')


    student = get_object_or_404(Student, user_id=student_id)
    user = student.user

    if request.method == 'POST':
        # 1. Update User Model
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.username = request.POST.get('username')
        user.save() # CRITICAL: Save the User first

        # 2. Update Student Profile Model
        student.roll_number = request.POST.get('roll_number')
        student.student_class = request.POST.get('student_class')
        student.section = request.POST.get('section')
        student.save() #  CRITICAL: Save the Profile second

        messages.success(request, f"Student {user.first_name} updated successfully!")
        return redirect('/manage-students/') # Redirect to the list view

    return render(request, 'edit_student.html', {'student': student})


@login_required(login_url='/login/')
def edit_staff(request, staff_id):
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('/dashboard/')

    staff = get_object_or_404(StaffProfile, user_id=staff_id)
    user = staff.user

    if request.method == 'POST':
        # Get data from form
        f_name = request.POST.get('first_name')
        l_name = request.POST.get('last_name')
        u_name = request.POST.get('username')
        e_id = request.POST.get('emp_id')
        dept = request.POST.get('department')
        desig = request.POST.get('designation')

        # 1. Update User Model
        user.first_name = f_name
        user.last_name = l_name
        user.username = u_name
        user.save()

        # 2. Update Staff Profile (using filter.update to force the write)
        StaffProfile.objects.filter(user_id=staff_id).update(
            emp_id=e_id,
            department=dept,
            designation=desig
        )

        messages.success(request, "Staff updated successfully!")
        return redirect('/manage-staff/')

    return render(request, 'edit_staff.html', {'staff': staff})

@login_required(login_url='/login/')
def delete_staff(request, staff_id):
    if request.user.role != 'admin' and not request.user.is_superuser:
        return redirect('/dashboard/')

    # Use user_id because it's the primary key
    staff = get_object_or_404(StaffProfile, user_id=staff_id)
    user = staff.user
    user.delete() # This will automatically delete the StaffProfile due to CASCADE

    messages.success(request, "Staff member deleted successfully!")
    return redirect('/manage-staff/')