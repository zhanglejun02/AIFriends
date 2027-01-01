from django.contrib import admin

from conversation.models import ConversationSession, ConversationTurn

admin.site.register(ConversationSession)
admin.site.register(ConversationTurn)
