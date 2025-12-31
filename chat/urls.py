from django.urls import path

from . import views

urlpatterns = [
    path("conversation/", views.index, name="index"),
    path("room", views.room, name="room"),
    path('admin-login/',views.AdminLoginView.as_view(),name='AdminLogin'),
    path('user-register/',views.UserRegistrationView.as_view(),name='UserRegistration'),
    path("history/<int:user_id>/<int:otheruser_id>/", views.chat_history, name="chat_history")
]