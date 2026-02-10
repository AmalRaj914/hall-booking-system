from rest_framework import serializers
from .models import Hall, Booking
from .models import Notification
from .models import Complaint

class HallSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hall
        fields = '__all__'


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = '__all__'
class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'
class ComplaintSerializer(serializers.ModelSerializer):
    librarian_name = serializers.CharField(source='librarian.name', read_only=True)

    class Meta:
        model = Complaint
        fields = '__all__'