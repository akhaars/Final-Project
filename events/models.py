from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=30)

    def __str__(self):
        return self.name


class OrganizerRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='organizer_requests'
    )

    motivation = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.username} - {self.status}'


class Organizer(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='organizer_profile'
    )

    approved_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


class EventManager(models.Manager):
    def upcoming(self):
        return self.filter(start_date__gte=timezone.now())


class Event(models.Model):
    organizer = models.ForeignKey(
        Organizer,
        on_delete=models.CASCADE,
        related_name='events'
    )

    

    title = models.CharField(max_length=200)

    description = models.TextField()

    location = models.CharField(max_length=200)

    capacity = models.PositiveIntegerField(default=50)

    start_date = models.DateTimeField()

    end_date = models.DateTimeField()

    is_approved = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    objects = EventManager()

    @property
    def occupied_places(self):
        return self.participants.filter(status='approved').count()

    @property
    def free_places(self):
        return self.capacity - self.occupied_places

    @property
    def fill_percent(self):
        if self.capacity == 0:
            return 0

        return int(
            self.occupied_places * 100 / self.capacity
        )    

    def __str__(self):
        return self.title


class EventParticipant(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='event_participations'
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='participants'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'event')

    def __str__(self):
        return f'{self.user.username} -> {self.event.title}'


class Reminder(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='reminders'
    )

    remind_at = models.DateTimeField()

    reminder_type = models.CharField(
        max_length=20,
        choices=[
            ('email', 'Email'),
            ('popup', 'Popup')
        ]
    )

    def __str__(self):
        return f'{self.event.title} reminder'


class Comment(models.Model):
    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='comments'
    )

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments'
    )

    text = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.author.username}'