from django.urls import path
from django.contrib.auth import views as auth_views

from .views import (
    front_event_list,
    front_event_detail,
    front_event_create,
    front_calendar,
    front_register,
    organizer_request_view,
    organizer_dashboard,
    join_event,
)

urlpatterns = [
    path('', front_event_list, name='event_list'),

    path(
        'event/<int:pk>/',
        front_event_detail,
        name='event_detail'
    ),

    path(
        'event/create/',
        front_event_create,
        name='event_create'
    ),

    path(
        'calendar/',
        front_calendar,
        name='calendar'
    ),

    path(
        'my-events/',
        organizer_dashboard,
        name='organizer_dashboard'
    ),

    path(
        'request-organizer/',
        organizer_request_view,
        name='organizer_request'
    ),

    path(
        'event/<int:pk>/join/',
        join_event,
        name='join_event'
    ),

    path(
        'register/',
        front_register,
        name='register'
    ),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='events/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(
            next_page='/'
        ),
        name='logout'
    ),
]