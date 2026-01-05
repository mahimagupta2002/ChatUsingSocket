import asyncio
import json
import aiohttp
from channels.generic.websocket import AsyncWebsocketConsumer
from django.utils import timezone


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        self.joined_rooms = set()
    async def disconnect(self, close_code):
        for room in self.joined_rooms:
            await self.channel_layer.group_discard(room, self.channel_name)
    async def receive(self, text_data):
        data = json.loads(text_data)
        msg_type = data.get("type")
        if msg_type == "chat":
            await self.handle_chat(data)

    # -------------------------
    # CHAT HANDLER
    # -------------------------
    async def handle_chat(self, data):
        message = data.get("message")
        sender_id = data.get("from")
        receiver_id = data.get("to")
        job_id = data.get("jobId")
        # room_name = data.get("group_name")
        room_name = f"chat_{min(sender_id, receiver_id)}_{max(sender_id, receiver_id)}"
        if room_name not in self.joined_rooms:
            await self.channel_layer.group_add(room_name, self.channel_name)
            self.joined_rooms.add(room_name)
        api_response = await self.save_message_via_api(
            group_name=room_name,
            job_id=job_id,
            sender_id=sender_id,
            receiver_id=receiver_id,
            message=message
        )
        await self.channel_layer.group_send(
            room_name,
            {
                "type": "chat",
                "from": sender_id,
                "to": receiver_id,
                "message": message,
                "created_at": timezone.now().isoformat()
            }
        )
    async def save_message_via_api(self, group_name, job_id, sender_id, receiver_id, message):
        url = "https://sisccltd.com/job_portal/api/sendMessage"

        payload = {
            "groupName": group_name,
            "jobId": job_id,
            "senderId": sender_id,
            "receiverId": receiver_id,
            "message": message
        }

        headers = {
            "Content-Type": "application/json"
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, headers=headers) as response:
                    return await response.json()
        except Exception as e:
            return {"success": False, "error": str(e)}

    # -------------------------
    # SEND MESSAGE TO CLIENT
    # -------------------------
    async def chat(self, event):
        await self.send(text_data=json.dumps(event))



