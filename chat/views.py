from django.shortcuts import render,redirect
from django.views import View
from django.contrib.auth import authenticate ,login as dj_login,logout as dj_logout
from .models import *
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
import requests

def room(request):
    url = "https://sisccltd.com/job_portal/api/getApplicantsListByJob/694a7607fe4af570049e298c"
    userdata = []
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            userdata = data.get("applicants", [])
    except Exception as e:
        print("API error:", e)
    return render(request, "chat/room.html", {'userdata':userdata})

# def chat_history(request, user_id, otheruser_id):
#     user = MongoUser.objects.filter(id=user_id).first()
#     other_user = MongoUser.objects.filter(id=otheruser_id).first()

#     if not user or not other_user:
#         return JsonResponse({"messages": []})

#     groupname = f"chat_{min(user.id, other_user.id)}_{max(user.id, other_user.id)}"

#     chats = ChatMessage.objects.filter(
#         groupname=groupname
#     ).order_by("created_at")
    
#     ChatMessage.objects.filter(
#         groupname=groupname,
#         receiver=user,
#         is_read=False
#     ).update(is_read=True)

#     data = [{
#         "from": chat.sender.id,
#         "to": chat.receiver.id,
#         "message": chat.message,
#         "created_at": chat.created_at.isoformat(),
#     } for chat in chats]

#     return JsonResponse({"messages": data})

# def chat_count(request, user_id, otheruser_id):
#     user = MongoUser.objects.filter(id=user_id).first()
#     other_user = MongoUser.objects.filter(id=otheruser_id).first()

#     if not user or not other_user:
#         return JsonResponse({"count": 0})

#     groupname = f"chat_{min(user.id, other_user.id)}_{max(user.id, other_user.id)}"

#     unread_count = ChatMessage.objects.filter(
#         groupname=groupname,
#         receiver=user,
#         is_read=False
#     ).count()

#     return JsonResponse({
#         "message": "Unread Messages Count",
#         "count": unread_count
#     })
