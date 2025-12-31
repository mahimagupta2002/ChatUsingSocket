import json
import asyncio
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from chat.models import User, ChatWithInterviewer

BOT_USER=User.objects.filter(is_superuser=True).first()
BOT_USER_ID=BOT_USER.id

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        self.joined_rooms = set()

    # async def connect(self):
    #     self.user = self.scope["user"]
    #     if self.user.is_anonymous:
    #         await self.close()
    #         return
    #     await self.accept()
    #     self.joined_groupname = set()
    #     self.user_group = f"user_{self.user.id}"
    #     await self.channel_layer.group_add(self.user_group, self.channel_name)
    #     self.joined_groupname.add(self.user_group)
    async def disconnect(self, close_code):
        for room in self.joined_rooms:
            await self.channel_layer.group_discard(room, self.channel_name)
    async def receive(self, text_data):
        data = json.loads(text_data)
        msg_type = data.get("type")
        if msg_type == "chat":
            await self.handle_chat(data)

    # -------------------------
    # DATABASE HELPERS
    # -------------------------
    @database_sync_to_async
    def get_user(self, user_id):
        return User.objects.filter(id=user_id).first()

    @database_sync_to_async
    def save_chat(self, sender, receiver, message, groupname):
        return ChatWithInterviewer.objects.create(
            groupname=groupname,
            sender=sender,
            receiver=receiver,
            message=message
        )

    # -------------------------
    # CHAT HANDLER
    # -------------------------
    async def handle_chat(self, data):
        message = data.get("message")
        try:
            sender_id = int(data.get("from"))
            receiver_id = int(data.get("to"))
        except (TypeError, ValueError):
            return
        if not sender_id or not receiver_id or not message:
            return

        # Create 1-to-1 room
        room_name = f"chat_{min(sender_id, receiver_id)}_{max(sender_id, receiver_id)}"

        # Join room if not joined
        if room_name not in self.joined_rooms:
            await self.channel_layer.group_add(room_name, self.channel_name)
            self.joined_rooms.add(room_name)

        sender = await self.get_user(sender_id)
        receiver = await self.get_user(receiver_id)

        if not sender or not receiver:
            return

        chat = await self.save_chat(sender, receiver, message, room_name)

        await self.channel_layer.group_send(
            room_name,
            {
                "type": "chat",
                "from": sender.id,
                "to": receiver.id,
                "message": message,
                "chat_id": chat.id,
                "created_at": str(chat.created_at),
            }
        )

        # 🤖 Bot auto-reply
        if receiver.id == BOT_USER_ID:
            await self.send_auto_reply(sender, message)

    async def chat(self, event):
        await self.send(text_data=json.dumps(event))

    def get_bot_reply(self, message):
        msg = message.lower().strip()
        if msg in ["hi", "hii", "hello", "hey"]:
            return "Hi 👋 How can I help you?"
        if "interview" in msg and "time" in msg:
            return "Your interview is scheduled tomorrow at 11:00 AM."
        if "interview" in msg and "date" in msg:
            return "Your interview date is tomorrow."
        if "location" in msg:
            return "The interview will be conducted online via Google Meet."
        if "thank" in msg:
            return "You're welcome 😊"
        return "Thank you for your message. Our team will contact you shortly."
    async def send_auto_reply(self, user, user_message):
        await asyncio.sleep(1)

        bot = await self.get_user(BOT_USER_ID)
        reply_text = self.get_bot_reply(user_message)

        room_name = f"chat_{min(bot.id, user.id)}_{max(bot.id, user.id)}"

        bot_chat = await self.save_chat(bot, user, reply_text, room_name)

        await self.channel_layer.group_send(
            room_name,
            {
                "type": "chat",
                "from": bot.id,
                "to": user.id,
                "message": reply_text,
                "chat_id": bot_chat.id,
                "created_at": str(bot_chat.created_at),
            }
        )



