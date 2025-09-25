# lti_attendance/models.py
from django.db import models

class AttendanceSession(models.Model):
    course_id = models.CharField(max_length=100)
    session_date = models.DateField()
    session_name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.session_name} ({self.course_id})"

class AttendanceRecord(models.Model):
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('late', 'Late'),
    ]
    
    session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE)
    user_id = models.CharField(max_length=100)
    user_name = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='present')
    timestamp = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['session', 'user_id']
    
    def __str__(self):
        return f"{self.user_id} - {self.status}"