from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
import uuid
from .models import ChatMessage, ChatSession
from .chatbot_logic import SportsAssistant


@csrf_exempt
@require_http_methods(["POST"])
def chatbot_message(request):
    """Handle chatbot messages"""
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id')

        if not user_message:
            return JsonResponse({'error': 'Message is required'}, status=400)

        # Generate session ID if not provided
        if not session_id:
            session_id = str(uuid.uuid4())

        # Get or create chat session
        chat_session, created = ChatSession.objects.get_or_create(
            session_id=session_id,
            defaults={'user': request.user if request.user.is_authenticated else None}
        )

        # Get chatbot response
        assistant = SportsAssistant()
        bot_response = assistant.get_response(user_message, session_id)

        # Save message
        ChatMessage.objects.create(
            session_id=session_id,
            user=request.user if request.user.is_authenticated else None,
            message=user_message,
            response=bot_response
        )

        return JsonResponse({
            'response': bot_response,
            'session_id': session_id
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def chat_history(request, session_id):
    """Get chat history for a session"""
    messages = ChatMessage.objects.filter(
        session_id=session_id
    ).order_by('created_at')[:50]

    history = [{
        'message': msg.message,
        'response': msg.response,
        'created_at': msg.created_at.isoformat()
    } for msg in messages]

    return JsonResponse({'history': history})
