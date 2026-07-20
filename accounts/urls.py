from django.urls import path
from . import views
from .views import UserSignUpAPIView, UserLoginAPIView


urlpatterns = [
    # HTML pages
    # Home page
    path('', views.home_view, name='accounts-home'),

    # User authentication pages
    path('signup/', views.signup_view, name='signup'),
    path('signin/', views.signin_view, name='signin'),
    path('logout/', views.logout_view, name='logout'),

    # Rest Framework API endpoints
    path('signup/', UserSignUpAPIView.as_view(), name='api-signup'),
    path('login/', UserLoginAPIView.as_view(), name='api-login'),
]