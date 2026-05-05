from django.contrib import admin
from .models import DoctorProfile, PatientProfile, TimeSlot, Appointment

@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialization', 'phone', 'is_approved')
    list_filter = ('is_approved', 'specialization')
    search_fields = ('user__first_name', 'user__last_name', 'user__username', 'phone')
    actions = ['approve_doctors', 'reject_doctors']

    def approve_doctors(self, request, queryset):
        queryset.update(is_approved=True)
    approve_doctors.short_description = "Approve selected doctors"

    def reject_doctors(self, request, queryset):
        queryset.update(is_approved=False)
    reject_doctors.short_description = "Reject selected doctors"

@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'date_of_birth')
    search_fields = ('user__first_name', 'user__last_name', 'user__username', 'phone')

@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'date', 'start_time', 'end_time', 'is_booked')
    list_filter = ('is_booked', 'date')
    search_fields = ('doctor__user__username', 'doctor__user__first_name', 'doctor__user__last_name')

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'get_doctor', 'get_date', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('patient__user__username', 'time_slot__doctor__user__username')

    def get_doctor(self, obj):
        return obj.time_slot.doctor
    get_doctor.short_description = 'Doctor'

    def get_date(self, obj):
        return obj.time_slot.date
    get_date.short_description = 'Date'