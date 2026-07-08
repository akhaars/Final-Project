from django.contrib import admin

from .models import (
    OrganizerRequest,
    Organizer,
    Event,
    EventParticipant,
    Reminder,
    Comment,
)


@admin.register(OrganizerRequest)
class OrganizerRequestAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'status',
        'created_at'
    )

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        if obj.status == 'approved':
            Organizer.objects.get_or_create(
                user=obj.user
            )


@admin.register(Organizer)
class OrganizerAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'approved_at'
    )

    search_fields = (
        'user__username',
    )


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'organizer',
        'capacity',
        'occupied_places',
        'free_places',
        'is_approved',
        'start_date',
        'end_date'
    )

    list_filter = (
        'is_approved',
    )

    search_fields = (
        'title',
        'location',
        'description'
    )

    readonly_fields = (
        'occupied_places',
        'free_places',
    )


@admin.register(EventParticipant)
class EventParticipantAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'event',
        'status',
        'created_at'
    )

    list_filter = (
        'status',
    )

    search_fields = (
        'user__username',
        'event__title'
    )


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'event',
        'remind_at',
        'reminder_type'
    )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'author',
        'event',
        'created_at'
    )

    search_fields = (
        'author__username',
        'event__title'
    )