from datetime import datetime
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Hall, Booking, Notification
from .models import Complaint, Librarian
from .serializers import ComplaintSerializer


# ==================================================
# FETCH ALL HALLS
# ==================================================
@api_view(['GET'])
def halls_list(request):
    halls = Hall.objects.all()
    return Response(
        [{"id": h.id, "name": h.name} for h in halls],
        status=status.HTTP_200_OK
    )


# ==================================================
# FETCH AVAILABLE HALLS (DATE + HOURS)
# ==================================================
@api_view(['GET'])
def available_halls(request):
    date = request.GET.get("date")
    hours = request.GET.getlist("hours")

    if not date or not hours:
        return Response(
            {"error": "Date and hours are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        booking_date = datetime.strptime(date, "%Y-%m-%d").date()
        hours = list(map(int, hours))
    except Exception:
        return Response(
            {"error": "Invalid date or hours"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Block only APPROVED bookings
    blocked_halls = Booking.objects.filter(
    date=booking_date,
    hours__overlap=hours,
    status__in=["Pending", "Approved"]
).values_list("hall_id", flat=True)

    halls = Hall.objects.exclude(id__in=blocked_halls)

    return Response(
        [{"id": h.id, "name": h.name} for h in halls],
        status=status.HTTP_200_OK
    )


# ==================================================
# BOOK A HALL
# ==================================================
@api_view(['POST'])
def book_hall(request):
    data = request.data

    required_fields = [
        "date", "hall", "hours",
        "faculty_name", "department",
        "year", "program", "students"
    ]

    for field in required_fields:
        if field not in data:
            return Response(
                {"error": f"{field} is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

    try:
        booking_date = datetime.strptime(data["date"], "%Y-%m-%d").date()
        hours = list(map(int, data["hours"]))
    except Exception:
        return Response(
            {"error": "Invalid date or hours"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Check conflict only with APPROVED bookings
    conflict = Booking.objects.filter(
    date=booking_date,
    hall_id=data["hall"],
    hours__overlap=hours,
    status__in=["Pending", "Approved"]
).exists()


    if conflict:
        return Response(
        {"error": "This slot is waiting for admin approval"},
        status=status.HTTP_400_BAD_REQUEST
    )

    booking = Booking.objects.create(
        date=booking_date,
        hall_id=data["hall"],
        hours=hours,
        faculty_name=data["faculty_name"],
        department=data["department"],
        year=data["year"],
        program=data["program"],
        students=data["students"],
        status="Pending"
    )

    return Response(
        {
            "message": "Booking request sent to admin",
            "booking_id": booking.id,
            "status": booking.status
        },
        status=status.HTTP_201_CREATED
    )


# ==================================================
# FETCH BOOKED HOURS (BLOCKED HOURS)
# ==================================================
@api_view(['GET'])
def booked_hours_for_hall(request):
    date = request.GET.get('date')
    hall_id = request.GET.get('hall')

    if not date or not hall_id:
        return Response(
            {"error": "Date and hall are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        booking_date = datetime.strptime(date, "%Y-%m-%d").date()
    except Exception:
        return Response(
            {"error": "Invalid date format"},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Only APPROVED bookings should block hours
    bookings = Booking.objects.filter(
    date=booking_date,
    hall_id=hall_id,
    status__in=["Pending", "Approved"]
)

    booked_hours = []
    for booking in bookings:
        booked_hours.extend(booking.hours)

    return Response(sorted(set(booked_hours)), status=status.HTTP_200_OK)

# ==================================================
# ADMIN – VIEW BOOKINGS
# ==================================================
@api_view(['GET'])
def admin_bookings(request):
    bookings = Booking.objects.all().order_by("-date")

    return Response(
        [
            {
                "id": b.id,
                "faculty_name": b.faculty_name,
                "department": b.department,
                "year": b.year,
                "program": b.program,
                "date": b.date,
                "hall": b.hall.name,
                "hours": b.hours,
                "students": b.students,
                "status": b.status,
            }
            for b in bookings
        ],
        status=status.HTTP_200_OK
    )


# ==================================================
# ADMIN – APPROVE BOOKING
# ==================================================
@api_view(['POST'])
def approve_booking(request, booking_id):
    try:
        booking = Booking.objects.get(id=booking_id)

        if booking.status == "Approved":
            return Response({"message": "Already approved"})

        booking.status = "Approved"
        booking.save()

        Notification.objects.create(
            booking=booking,
            message=f"Your booking for {booking.hall.name} on {booking.date} has been Approved."
        )

        return Response({"status": "Approved"})

    except Booking.DoesNotExist:
        return Response({"error": "Booking not found"}, status=404)



# ==================================================
# ADMIN – REJECT BOOKING
# ==================================================
@api_view(['POST'])
def reject_booking(request, booking_id):
    try:
        booking = Booking.objects.get(id=booking_id)

        if booking.status == "Rejected":
            return Response({"message": "Already rejected"})

        booking.status = "Rejected"
        booking.save()

        Notification.objects.create(
            booking=booking,
            message=f"Your booking for {booking.hall.name} on {booking.date} has been Rejected."
        )

        return Response({"status": "Rejected"})

    except Booking.DoesNotExist:
        return Response({"error": "Booking not found"}, status=404)


# ==================================================
# FETCH UNREAD NOTIFICATIONS
# ==================================================
@api_view(['GET'])
def notifications(request):
    notes = Notification.objects.filter(is_read=False).order_by("-created_at")

    return Response(
        [
            {
                "id": n.id,
                "message": n.message,
                "created_at": n.created_at
            }
            for n in notes
        ],
        status=status.HTTP_200_OK
    )


# ==================================================
# MARK NOTIFICATION AS READ
# ==================================================
@api_view(['POST'])
def mark_notification_read(request, notification_id):
    try:
        note = Notification.objects.get(id=notification_id)
        note.is_read = True
        note.save()
        return Response({"message": "Marked as read"})
    except Notification.DoesNotExist:
        return Response({"error": "Notification not found"}, status=404)

@api_view(['POST'])
def mark_notification_done(request, id):
    try:
        note = Notification.objects.get(id=id)
        note.is_read = True
        note.save()
        return Response({"message": "Notification removed"})
    except Notification.DoesNotExist:
        return Response({"error": "Notification not found"}, status=404)
    
@api_view(['POST'])
def send_complaint(request):

    # Get first librarian (dummy data)
    librarian = Librarian.objects.first()

    if not librarian:
        return Response({"error": "No librarian found in database"}, status=400)

    complaint = Complaint.objects.create(
        librarian=librarian,
        hall_name=request.data.get("hall_name"),
        department_name=request.data.get("department_name"),
        damage_description=request.data.get("damage_description"),
        status="Pending"
    )

    return Response({"message": "Complaint sent successfully"}, status=201)

# Admin views complaints
@api_view(['GET'])
def view_complaints(request):
    complaints = Complaint.objects.all()
    serializer = ComplaintSerializer(complaints, many=True)
    return Response(serializer.data)


# Admin reply
@api_view(['PUT'])
def reply_complaint(request, id):
    try:
        complaint = Complaint.objects.get(id=id)
    except Complaint.DoesNotExist:
        return Response({"error": "Complaint not found"}, status=status.HTTP_404_NOT_FOUND)

    admin_response = request.data.get('admin_response')
    complaint_status = request.data.get('status')

    if not admin_response or not complaint_status:
        return Response(
            {"error": "admin_response and status are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    complaint.admin_response = admin_response
    complaint.status = complaint_status
    complaint.save()

    serializer = ComplaintSerializer(complaint)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['GET'])
def get_librarian_complaints(request, librarian_id):
    complaints = Complaint.objects.filter(librarian_id=librarian_id)
    serializer = ComplaintSerializer(complaints, many=True)
    return Response(serializer.data)

from .models import UserAccount

@api_view(['POST'])
def login_user(request):
    username = request.data.get("username")
    password = request.data.get("password")
    role = request.data.get("role")

    try:
        user = UserAccount.objects.get(username=username, password=password, role=role)
        return Response({
            "status": "success",
            "role": user.role,
            "username": user.username
        })
    except UserAccount.DoesNotExist:
        return Response({"status": "failed", "message": "Invalid credentials"}, status=400)