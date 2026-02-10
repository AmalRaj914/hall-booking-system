from django.contrib import admin
from .models import Hall, Booking, Notification, Librarian, Complaint, UserAccount


# 🔹 Approve booking action
@admin.action(description="Approve selected bookings")
def approve_booking(modeladmin, request, queryset):
    for booking in queryset:
        booking.status = 'Approved'
        booking.save()
        Notification.objects.create(
            booking=booking,
            message=f"Your booking for {booking.hall.name} on {booking.date} for hours {booking.hours} has been APPROVED."
        )


# 🔹 Reject booking action
@admin.action(description="Reject selected bookings")
def reject_booking(modeladmin, request, queryset):
    for booking in queryset:
        booking.status = 'Rejected'
        booking.save()
        Notification.objects.create(
            booking=booking,
            message=f"Your booking for {booking.hall.name} on {booking.date} for hours {booking.hours} has been REJECTED."
        )


# 🔹 Hall Admin
@admin.register(Hall)
class HallAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')


# 🔹 Booking Admin
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('faculty_name', 'department', 'hall', 'date', 'display_hours', 'students', 'status')
    list_filter = ('hall', 'date', 'status')
    search_fields = ('faculty_name', 'department')
    actions = [approve_booking, reject_booking]

    def display_hours(self, obj):
        return ", ".join(map(str, obj.hours))
    display_hours.short_description = "Hours"


# 🔹 Notification Admin
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('booking', 'message', 'created_at', 'is_read')


# 🔹 Librarian & Complaint
admin.site.register(Librarian)
admin.site.register(Complaint)


# 🔹 UserAccount (LOGIN USERS)
@admin.register(UserAccount)
class UserAccountAdmin(admin.ModelAdmin):
    list_display = ('username', 'role')
    search_fields = ('username', 'role')
