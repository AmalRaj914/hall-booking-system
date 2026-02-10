from django.urls import path
from . import views

urlpatterns = [
    # Hall Booking APIs
    path('api/halls/', views.halls_list, name='halls_list'),
    path('api/available-halls/', views.available_halls),
    path('api/booked-hours/', views.booked_hours_for_hall),
    path('api/book-hall/', views.book_hall),
    path('api/notifications/', views.notifications, name='notifications'),
    path('api/notifications/read/<int:notification_id>/', views.mark_notification_read),
    path("notifications/<int:id>/done/", views.mark_notification_done),

    # Admin APIs
    path('api/admin-bookings/', views.admin_bookings),
    path('api/approve-booking/<int:booking_id>/', views.approve_booking),
    path('api/reject-booking/<int:booking_id>/', views.reject_booking),

    # Complaint APIs
    path('send-complaint/', views.send_complaint),
    path('complaints/', views.view_complaints),
    path('reply-complaint/<int:id>/', views.reply_complaint),

    # ✅ THIS FIXED LINE
    path('librarian-complaints/<int:librarian_id>/', views.get_librarian_complaints),
    path("api/login/", views.login_user),


]
