from django.db import models

# Create your models here.
class DoctorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=100)
    bio = models.TextField()
    profile_pic = models.ImageField(upload_to='doctors/', blank=True)

class TimeSlot(models.Model):
    doctor = models.ForeignKey(DoctorProfile, on_delete=models.CASCADE)
    date = models.DateField()
    start_time = models.TimeField()
    is_booked = models.BooleanField(default=False)