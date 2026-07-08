from rest_framework import serializers

from .models import (
    Category,
    OrganizerRequest,
    Organizer,
    Event,
    EventParticipant,
    Reminder,
    Comment,
)


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'


class OrganizerRequestSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = OrganizerRequest
        fields = '__all__'


class OrganizerSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Organizer
        fields = '__all__'


class EventSerializer(serializers.ModelSerializer):
    organizer = serializers.ReadOnlyField(
        source='organizer.user.username'
    )

    occupied_places = serializers.ReadOnlyField()

    free_places = serializers.ReadOnlyField()

    class Meta:
        model = Event
        fields = '__all__'


class EventParticipantSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(
        source='user.username'
    )

    class Meta:
        model = EventParticipant
        fields = '__all__'


class ReminderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reminder
        fields = '__all__'


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()

    password = serializers.CharField(
        write_only=True
    )


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(
        max_length=150
    )

    email = serializers.EmailField()

    password = serializers.CharField(
        write_only=True
    )


class CommentSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(
        source='author.username'
    )

    class Meta:
        model = Comment
        fields = '__all__'