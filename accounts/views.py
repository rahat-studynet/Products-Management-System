# For Django views
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import login, logout as auth_logout
from django.db.models import Q

from .forms import SignUpForm, SignInForm


# For API views
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework import status
from rest_framework.authtoken.models import Token

from .serializers import UserSignUpAPISerializer, UserLoginAPISerializer


def home_view(request):
    # Show home page
    return render(request, 'accounts/home.html')


def signup_view(request):
    # Handle new user registration
    if request.method == 'POST':
        form = SignUpForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully. Please wait for admin approval.")
            return redirect('signin')

    else:
        form = SignUpForm()

    return render(request, 'accounts/signup.html', {'form': form})


def signin_view(request):
    # Handle user login
    if request.method == 'POST':
        form = SignInForm(request.POST)

        if form.is_valid():
            username_or_email = form.cleaned_data.get('username_or_email')
            password = form.cleaned_data.get('password')

            # Find user using username or email
            user = User.objects.filter(
                Q(username=username_or_email) | Q(email=username_or_email)
            ).first()

            if user is None:
                messages.error(request, "No account found with this username or email.")
                return redirect('signin')

            # Check password
            if not user.check_password(password):
                messages.error(request, "Incorrect password.")
                return redirect('signin')

            # Check admin approval
            if not user.is_active:
                messages.error(request, "Your account is not approved by admin yet.")
                return redirect('signin')

            # Login approved user
            login(request, user)

            # Role-based redirect
            if user.is_staff:
                return redirect('admin-dashboard')

            return redirect('products')

    else:
        form = SignInForm()

    return render(request, 'accounts/signin.html', {'form': form})


def logout_view(request):
    # Logout user and return to home page
    auth_logout(request)
    messages.success(request, "You have logged out successfully.")
    return redirect('accounts-home')


# ==================================================
# DRF API Views for User Authentication
# ==================================================

class UserSignUpAPIView(APIView):
    # Public API for user signup
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserSignUpAPISerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()

            return Response({
                "success": True,
                "message": "Account created successfully. Please wait for admin approval.",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "is_active": user.is_active,
                    "is_staff": user.is_staff
                }
            }, status=status.HTTP_201_CREATED)

        return Response({
            "success": False,
            "error": "Validation Error.",
            "details": serializer.errors,
            "suggestion": "Please check username, email, password, and confirm password."
        }, status=status.HTTP_400_BAD_REQUEST)


class UserLoginAPIView(APIView):
    # Public API for user login
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserLoginAPISerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.validated_data.get('user')

            # Create or get existing token
            token, created = Token.objects.get_or_create(user=user)

            # Role-based redirect URL
            if user.is_staff:
                redirect_url = "/admin-dashboard/"
            else:
                redirect_url = "/products/"

            return Response({
                "success": True,
                "message": "Login successful.",
                "token": token.key,
                "redirect_url": redirect_url,
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "is_active": user.is_active,
                    "is_staff": user.is_staff,
                    "is_superuser": user.is_superuser
                }
            }, status=status.HTTP_200_OK)

        return Response({
            "success": False,
            "error": "Login Failed.",
            "details": serializer.errors,
            "suggestion": "Please check username/email, password, and admin approval status."
        }, status=status.HTTP_400_BAD_REQUEST)