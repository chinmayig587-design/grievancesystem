import random
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Department(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class UserProfile(models.Model):
    ROLE_CHOICES = (
        ('CITIZEN', 'Citizen'),
        ('OFFICER', 'Department Officer'),
        ('ADMIN', 'System Administrator'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(choices=ROLE_CHOICES, max_length=20, default='CITIZEN')
    phone_number = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name='officers')

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

class Grievance(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('UNDER_PROCESS', 'Under Process'),
        ('RESOLVED', 'Resolved'),
        ('REJECTED', 'Rejected'),
    )
    PRIORITY_CHOICES = (
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
    )

    tracking_number = models.CharField(max_length=20, unique=True, editable=False)
    citizen = models.ForeignKey(User, on_delete=models.CASCADE, related_name='grievances')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='grievances')
    category = models.CharField(max_length=100)
    title = models.CharField(max_length=200)
    description = models.TextField()
    attachment = models.FileField(upload_to='grievance_attachments/', blank=True, null=True)
    status = models.CharField(choices=STATUS_CHOICES, max_length=20, default='PENDING')
    priority = models.CharField(choices=PRIORITY_CHOICES, max_length=10, default='LOW')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.tracking_number:
            date_str = timezone.now().strftime('%Y%m%d')
            rand_num = random.randint(1000, 9999)
            self.tracking_number = f"SG-{date_str}-{rand_num}"
            while Grievance.objects.filter(tracking_number=self.tracking_number).exists():
                rand_num = random.randint(1000, 9999)
                self.tracking_number = f"SG-{date_str}-{rand_num}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.tracking_number} - {self.title}"

class GrievanceHistory(models.Model):
    grievance = models.ForeignKey(Grievance, on_delete=models.CASCADE, related_name='history')
    action_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='actions')
    action = models.CharField(max_length=100)
    remarks = models.TextField(blank=True)
    attachment = models.FileField(upload_to='history_attachments/', blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Grievance Histories"
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.grievance.tracking_number} - {self.action} by {self.action_by.username if self.action_by else 'System'}"
