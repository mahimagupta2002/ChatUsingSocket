from django.shortcuts import render,redirect
from django.views import View
from django.contrib.auth import authenticate ,login as dj_login,logout as dj_logout
from .models import *
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required

class AdminLoginView(View):
    def get(self,request):
        return render(request,'chat/admin-login.html')
    def post(self,request):
        phone_number=request.POST.get('phone_number')
        password=request.POST.get('password')
        user= authenticate(request=request, phone_number=phone_number, password=password)
        if user:
            user=User.objects.get(phone_number=phone_number)
            dj_login(request,user)
            return redirect ('room')
        return redirect('AdminLogin')
    
def index(request):
    return render(request, "chat/index.html")

def room(request):
    print(request.user.id)
    userdata = User.objects.exclude(id=request.user.id)
    return render(request, "chat/room.html", {'userdata':userdata})

class UserRegistrationView(View):
    def get(self,request):
        return render(request,'chat/registrationUser.html')
    def post(self,request):
        full_name=request.POST.get('full_name')
        email=request.POST.get('email')
        phone_number=request.POST.get('phone_number')
        password=request.POST.get('password')
        userdata=User.objects.create_customer(user_type='Customer', phone_number=phone_number ,password=password)
        userdata.full_name=full_name
        userdata.email=email
        userdata.save()
        return redirect('room')
    


def chat_history(request, user_id, otheruser_id):
    user = User.objects.filter(id=user_id).first()
    other_user = User.objects.filter(id=otheruser_id).first()

    if not user or not other_user:
        return JsonResponse({"messages": []})

    groupname = f"chat_{min(user.id, other_user.id)}_{max(user.id, other_user.id)}"

    chats = ChatWithInterviewer.objects.filter(
        groupname=groupname
    ).order_by("created_at")

    data = [{
        "from": chat.sender.id,
        "to": chat.receiver.id,
        "message": chat.message,
        "created_at": chat.created_at.isoformat(),
    } for chat in chats]

    return JsonResponse({"messages": data})
