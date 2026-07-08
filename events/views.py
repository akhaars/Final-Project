from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.contrib.auth import login as django_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm

from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django import forms

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.authtoken.models import Token

from .models import (
    Event,
    Category,
    Organizer,
    OrganizerRequest,
    EventParticipant,
    Comment
)

from .serializers import (
    EventSerializer,
    LoginSerializer,
    RegisterSerializer
)


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    username = serializer.validated_data['username']

    if User.objects.filter(username=username).exists():
        return Response(
            {"error": "Username already exists"},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = User.objects.create_user(
        username=username,
        email=serializer.validated_data['email'],
        password=serializer.validated_data['password']
    )

    token = Token.objects.create(user=user)

    return Response(
        {
            "message": "User created successfully",
            "token": token.key
        },
        status=status.HTTP_201_CREATED
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)

    if serializer.is_valid():
        user = authenticate(
            username=serializer.validated_data['username'],
            password=serializer.validated_data['password']
        )

        if user:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({"token": token.key})

        return Response(
            {"error": "Invalid credentials"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    request.user.auth_token.delete()
    return Response(
        {"message": "Logged out successfully"}
    )


class EventListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        events = Event.objects.all()

        serializer = EventSerializer(
            events,
            many=True
        )

        return Response(serializer.data)

    def post(self, request):
        serializer = EventSerializer(
            data=request.data
        )

        if serializer.is_valid():
            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class EventDetailAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        event = get_object_or_404(
            Event,
            pk=pk
        )

        serializer = EventSerializer(event)

        return Response(serializer.data)


class EventForm(forms.ModelForm):
    class Meta:
        model = Event

        fields = [
            'title',
            'description',
            'location',
            'capacity',
            'start_date',
            'end_date'
        ]

        widgets = {
            'start_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
            'end_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            ),
        }


class OrganizerRequestForm(forms.ModelForm):
    class Meta:
        model = OrganizerRequest

        fields = [
            'motivation'
        ]


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment

        fields = [
            'text'
        ]


def front_event_list(request):

    events = Event.objects.filter(
        is_approved=True
    )

    search = request.GET.get(
        'search',
        ''
    )

    if search:
        events = events.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(location__icontains=search)
        )

    return render(
        request,
        'events/event_list.html',
        {
            'events': events,
        }
    )


def front_event_detail(request, pk):
    event = get_object_or_404(
        Event,
        pk=pk,
        is_approved=True
    )

    comments = event.comments.all()

    joined = False

    if request.user.is_authenticated:
        joined = EventParticipant.objects.filter(
            user=request.user,
            event=event
        ).exists()

    if request.method == 'POST':
        if request.user.is_authenticated:
            form = CommentForm(request.POST)

            if form.is_valid():
                comment = form.save(
                    commit=False
                )

                comment.author = request.user
                comment.event = event
                comment.save()

                return redirect(
                    'event_detail',
                    pk=pk
                )

    else:
        form = CommentForm()

    return render(
        request,
        'events/event_detail.html',
        {
            'event': event,
            'comments': comments,
            'form': form,
            'joined': joined,
        }
    )


@login_required
def join_event(request, pk):
    event = get_object_or_404(
        Event,
        pk=pk
    )

    EventParticipant.objects.get_or_create(
        user=request.user,
        event=event
    )

    return redirect(
        'event_detail',
        pk=pk
    )


@login_required
def organizer_request_view(request):
    existing = OrganizerRequest.objects.filter(
        user=request.user,
        status='pending'
    ).exists()

    if existing:
        return redirect(
            'event_list'
        )

    if request.method == 'POST':
        form = OrganizerRequestForm(
            request.POST
        )

        if form.is_valid():
            req = form.save(
                commit=False
            )

            req.user = request.user
            req.save()

            return redirect(
                'event_list'
            )

    else:
        form = OrganizerRequestForm()

    return render(
        request,
        'events/organizer_request.html',
        {
            'form': form
        }
    )


@login_required
def organizer_dashboard(request):
    organizer = get_object_or_404(
        Organizer,
        user=request.user
    )

    events = Event.objects.filter(
        organizer=organizer
    )

    return render(
        request,
        'events/dashboard.html',
        {
            'events': events
        }
    )


@login_required
def front_event_create(request):

    organizer = Organizer.objects.filter(
        user=request.user
    ).first()

    if not organizer:
        return redirect('organizer_request')

    if request.method == 'POST':
        form = EventForm(request.POST)

        if form.is_valid():

            if organizer:
                event = form.save(commit=False)
                event.organizer = organizer
                event.save()

                return redirect(
                    'organizer_dashboard'
                )

            return render(
                request,
                'events/event_form.html',
                {
                    'form': form,
                    'error': 'Organizer approval required'
                }
            )

    else:
        form = EventForm()

    return render(
        request,
        'events/event_form.html',
        {
            'form': form
        }
    )


def front_calendar(request):
    events = Event.objects.filter(
        is_approved=True
    ).order_by(
        'start_date'
    )

    return render(
        request,
        'events/calendar.html',
        {
            'events': events
        }
    )


def front_register(request):
    if request.method == 'POST':
        form = UserCreationForm(
            request.POST
        )

        if form.is_valid():
            user = form.save()

            django_login(
                request,
                user
            )

            return redirect(
                'event_list'
            )

    else:
        form = UserCreationForm()

    return render(
        request,
        'events/register.html',
        {
            'form': form
        }
    )