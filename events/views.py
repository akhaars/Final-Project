from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework.authtoken.models import Token

from .models import Event
from .serializers import (
    EventSerializer,
    LoginSerializer,
    RegisterSerializer,
)


# ===========================
# REGISTER
# ===========================
@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)

    if serializer.is_valid():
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


# ===========================
# LOGIN
# ===========================
@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)

    if serializer.is_valid():
        user = authenticate(
            username=serializer.validated_data["username"],
            password=serializer.validated_data["password"]
        )

        if user:
            token, created = Token.objects.get_or_create(user=user)

            return Response({
                "token": token.key
            })

        return Response(
            {"error": "Invalid credentials"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ===========================
# LOGOUT
# ===========================
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    request.user.auth_token.delete()

    return Response({
        "message": "Logged out successfully"
    })


# ===========================
# EVENTS LIST + CREATE
# ===========================
class EventListCreateAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):
        events = Event.objects.filter(owner=request.user)
        serializer = EventSerializer(events, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = EventSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save(owner=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ===========================
# EVENT DETAIL
# ===========================
class EventDetailAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get_object(self, pk, user):
        return get_object_or_404(Event, pk=pk, owner=user)

    def get(self, request, pk):
        event = self.get_object(pk, request.user)
        serializer = EventSerializer(event)
        return Response(serializer.data)

    def put(self, request, pk):
        event = self.get_object(pk, request.user)
        serializer = EventSerializer(event, data=request.data)

        if serializer.is_valid():
            serializer.save(owner=request.user)
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        event = self.get_object(pk, request.user)
        event.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)