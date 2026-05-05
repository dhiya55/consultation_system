from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import PatientProfile, DoctorProfile, TimeSlot, Appointment

class PatientRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=15)
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit)
        PatientProfile.objects.create(
            user=user,
            phone=self.cleaned_data['phone'],
            date_of_birth=self.cleaned_data['date_of_birth']
        )
        return user

class DoctorRegisterForm(UserCreationForm):
    from .models import SPECIALIZATIONS
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=15, required=True)
    specialization = forms.ChoiceField(choices=SPECIALIZATIONS, required=True)
    bio = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email']

    def save(self, commit=True):
        user = super().save(commit)
        DoctorProfile.objects.create(
            user=user,
            phone=self.cleaned_data['phone'],
            specialization=self.cleaned_data['specialization'],
            bio=self.cleaned_data['bio'],
            is_approved=False
        )
        return user

class AppointmentBookingForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['reason']

class TimeSlotForm(forms.ModelForm):
    class Meta:
        model = TimeSlot
        fields = ['date', 'start_time', 'end_time']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }

class DoctorNotesForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['notes', 'prescription']