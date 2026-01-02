from django.urls import path

from . import views

urlpatterns = [
    path("room/", views.room, name="room"),
    # path("history/<int:user_id>/<int:otheruser_id>/", views.chat_history, name="chat_history")
]