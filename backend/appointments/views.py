from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from .models import DoctorProfile, TimeSlot, Appointment, PatientProfile
from .forms import PatientRegisterForm, AppointmentBookingForm, TimeSlotForm, DoctorNotesForm

def home(request):
    doctors = DoctorProfile.objects.filter(is_approved=True)
    return render(request, 'home.html', {'doctors': doctors})

def register_patient(request):
    form = PatientRegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('home')
    return render(request, 'register.html', {'form': form})

def register_doctor(request):
    from .forms import DoctorRegisterForm
    form = DoctorRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        # Add a success message or redirect to a waiting page
        from django.contrib import messages
        messages.success(request, "Registration successful! Your account is pending admin approval.")
        return redirect('home')
    return render(request, 'register_doctor.html', {'form': form})

def login_view(request):
    error = None
    if request.method == 'POST':
        login_input = request.POST.get('username')
        password = request.POST.get('password')
        
        from django.contrib.auth.models import User
        if '@' in login_input:
            user_obj = User.objects.filter(email=login_input).first()
            if user_obj:
                login_input = user_obj.username
                
        user = authenticate(username=login_input, password=password)
        if user:
            login(request, user)
            if user.is_superuser:
                return redirect('/admin/')
            elif hasattr(user, 'doctorprofile'):
                return redirect('doctor_dashboard')
            else:
                return redirect('home')
        else:
            error = "Invalid username or password"
    return render(request, 'login.html', {'error': error})

def logout_view(request):
    logout(request)
    return redirect('login')

def doctor_list(request):
    specialization = request.GET.get('specialization', '')
    doctors = DoctorProfile.objects.filter(is_approved=True)
    if specialization:
        doctors = doctors.filter(specialization=specialization)
    return render(request, 'doctor_list.html', {'doctors': doctors})

@login_required
def book_appointment(request, slot_id):
    slot = get_object_or_404(TimeSlot, id=slot_id, is_booked=False)
    try:
        patient = request.user.patientprofile
    except Exception:
        from django.contrib import messages
        messages.error(request, "Only registered patients can book appointments. Doctors and Admins cannot book appointments.")
        return redirect('doctor_list')
        
    form = AppointmentBookingForm(request.POST or None)
    if form.is_valid():
        appt = form.save(commit=False)
        appt.patient = patient
        appt.time_slot = slot
        appt.save()
        slot.is_booked = True
        slot.save()
        # Send confirmation email
        send_mail(
            'Appointment Confirmed',
            f'Your appointment with Dr. {slot.doctor.user.get_full_name()} on {slot.date} at {slot.start_time} is confirmed.',
            settings.EMAIL_HOST_USER,
            [request.user.email],
            fail_silently=True,
        )
        return redirect('my_appointments')
    return render(request, 'book_appointment.html', {'slot': slot, 'form': form})

@login_required
def my_appointments(request):
    appointments = Appointment.objects.filter(patient=request.user.patientprofile).order_by('-created_at')
    return render(request, 'my_appointments.html', {'appointments': appointments})

@login_required
def cancel_appointment(request, appt_id):
    appt = get_object_or_404(Appointment, id=appt_id, patient=request.user.patientprofile)
    if appt.status in ['Pending', 'Confirmed']:
        appt.status = 'Cancelled'
        appt.save()
        appt.time_slot.is_booked = False
        appt.time_slot.save()
    return redirect('my_appointments')

@login_required
def doctor_dashboard(request):
    appointments = Appointment.objects.filter(time_slot__doctor=request.user.doctorprofile).order_by('time_slot__date', 'time_slot__start_time')
    return render(request, 'doctor_dashboard.html', {'appointments': appointments})

@login_required
def add_time_slot(request):
    form = TimeSlotForm(request.POST or None)
    if form.is_valid():
        slot = form.save(commit=False)
        slot.doctor = request.user.doctorprofile
        slot.save()
        return redirect('doctor_dashboard')
    return render(request, 'add_slot.html', {'form': form})

@login_required
def update_appointment(request, appt_id):
    appt = get_object_or_404(Appointment, id=appt_id)
    form = DoctorNotesForm(request.POST or None, request.FILES or None, instance=appt)
    if form.is_valid():
        appt.status = 'Completed'
        form.save()
        return redirect('doctor_dashboard')
    return render(request, 'update_appointment.html', {'form': form, 'appt': appt})