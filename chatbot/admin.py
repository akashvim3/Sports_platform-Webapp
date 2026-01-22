from django.contrib import admin
from .models import ChatMessage, ChatSession


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['session_id', 'user', 'message_preview', 'response_preview', 'created_at']
    list_filter = ['created_at', 'user']
    search_fields = ['message', 'response', 'session_id']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']

    def message_preview(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message

    message_preview.short_description = 'Message'

    def response_preview(self, obj):
        return obj.response[:50] + '...' if len(obj.response) > 50 else obj.response

    response_preview.short_description = 'Response'


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ['session_id', 'user', 'created_at', 'updated_at', 'message_count']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['session_id', 'user__username']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at', 'updated_at']

    def message_count(self, obj):
        return ChatMessage.objects.filter(session_id=obj.session_id).count()

    message_count.short_description = 'Messages'
