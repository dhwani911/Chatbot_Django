from django.urls import path
from .chat_views import chat

urlpatterns = [path("", chat, name="chat_api")]
