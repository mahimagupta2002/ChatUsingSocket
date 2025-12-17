import json
import asyncio
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from chat.models import User, ChatWithInterviewer

BOT_USER=User.objects.filter(is_superuser=True).first()
BOT_USER_ID=BOT_USER.id

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.user = self.scope["user"]
        if self.user.is_anonymous:
            await self.close()
            return
        await self.accept()
        self.joined_groupname = set()
        self.user_group = f"user_{self.user.id}"
        await self.channel_layer.group_add(self.user_group, self.channel_name)
        self.joined_groupname.add(self.user_group)
    async def disconnect(self, close_code):
        for grp in self.joined_groupname:
            await self.channel_layer.group_discard(grp, self.channel_name)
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
        sender_id = data.get("from")
        receiver_id = data.get("to")
        message_text = data.get("message")
        if not message_text:
            return
        sender = await self.get_user(sender_id)
        receiver = await self.get_user(receiver_id)
        if not sender or not receiver:
            return
        
        groupname = f"chat_{min(sender.id, receiver.id)}_{max(sender.id, receiver.id)}"
        chat_obj = await self.save_chat(sender, receiver, message_text, groupname)
        payload = {
            "type": "chat_message",
            "from": sender.id,
            "to": receiver.id,
            "message": message_text,
            "chat_id": chat_obj.id,
            "created_at": str(chat_obj.created_at),
        }
        await self.channel_layer.group_send(
            f"user_{sender.id}",
            payload
        )
        await self.channel_layer.group_send(
            f"user_{receiver.id}",
            payload
        )
        if receiver == BOT_USER:
            print(BOT_USER_ID,'BOT_USER_ID')
            await self.send_auto_reply(sender,message_text)

    async def chat_message(self, event):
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

        groupname = f"chat_{min(bot.id, user.id)}_{max(bot.id, user.id)}"

        bot_chat = await self.save_chat(bot, user, reply_text, groupname)

        payload = {
            "type": "chat_message",
            "from": bot.id,
            "to": user.id,
            "message": reply_text,
            "chat_id": bot_chat.id,
            "created_at": str(bot_chat.created_at),
        }

        await self.channel_layer.group_send(
            f"user_{user.id}",
            payload
        )


