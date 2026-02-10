from django.db import models

class Hall(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Booking(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    )

    hall = models.ForeignKey(Hall, on_delete=models.CASCADE)
    date = models.DateField()
    hours = models.JSONField(default=list)  # list of selected hours

    faculty_name = models.CharField(max_length=100, default='N/A')
    department = models.CharField(max_length=50, default='N/A')
    year = models.CharField(max_length=10, default='N/A')
    program = models.CharField(max_length=100, default='N/A')
    students = models.IntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"{self.hall.name} - {self.date} - {self.hours}"


class Notification(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return self.message
class Librarian(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)

    def __str__(self):
        return self.name


class Complaint(models.Model):
    librarian = models.ForeignKey(Librarian, on_delete=models.CASCADE, related_name="complaints")
    hall_name = models.CharField(max_length=100)
    department_name = models.CharField(max_length=100)
    damage_description = models.TextField()
    
    date = models.DateField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In Review', 'In Review'),
        ('Resolved', 'Resolved'),
    ]

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    admin_response = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.librarian.name} - {self.hall_name} - {self.status}"

class UserAccount(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('librarian', 'Librarian'),
        ('faculty', 'Faculty'),
    ]

    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.username} - {self.role}"
