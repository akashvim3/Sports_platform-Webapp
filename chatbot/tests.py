from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
import json
from .models import ChatMessage, ChatSession


class ChatMessageModelTest(TestCase):
    """Test cases for ChatMessage model"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.session = ChatSession.objects.create(
            session_id='test_session_001',
            user=self.user
        )
        self.message = ChatMessage.objects.create(
            session_id='test_session_001',
            user=self.user,
            message='What are the live scores?',
            response='Here are the current live matches...'
        )

    def test_message_creation(self):
        """Test chat message is created correctly"""
        self.assertEqual(self.message.message, 'What are the live scores?')
        self.assertEqual(self.message.session_id, 'test_session_001')
        self.assertIsNotNone(self.message.response)

    def test_message_str_representation(self):
        """Test string representation of chat message"""
        self.assertIn('test_session_001', str(self.message))


class ChatSessionModelTest(TestCase):
    """Test cases for ChatSession model"""

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.session = ChatSession.objects.create(
            session_id='test_session_001',
            user=self.user
        )

    def test_session_creation(self):
        """Test chat session is created correctly"""
        self.assertEqual(self.session.session_id, 'test_session_001')
        self.assertEqual(self.session.user, self.user)

    def test_session_str_representation(self):
        """Test string representation of chat session"""
        self.assertIn('test_session_001', str(self.session))


class ChatbotViewTest(TestCase):
    """Test cases for chatbot views"""

    def setUp(self):
        self.client = Client()

    def test_chatbot_message_endpoint(self):
        """Test chatbot message endpoint"""
        data = {
            'message': 'Hello',
            'session_id': 'test_session_001'
        }
        response = self.client.post(
            reverse('chatbot:message'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)

        response_data = json.loads(response.content)
        self.assertIn('response', response_data)
        self.assertIn('session_id', response_data)

    def test_chatbot_message_without_session(self):
        """Test chatbot message without session ID"""
        data = {
            'message': 'Hello'
        }
        response = self.client.post(
            reverse('chatbot:message'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)

        response_data = json.loads(response.content)
        self.assertIn('session_id', response_data)

    def test_chatbot_empty_message(self):
        """Test chatbot with empty message"""
        data = {
            'message': '',
            'session_id': 'test_session_001'
        }
        response = self.client.post(
            reverse('chatbot:message'),
            data=json.dumps(data),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)


class ChatbotLogicTest(TestCase):
    """Test cases for chatbot logic"""

    def test_sports_assistant_initialization(self):
        """Test sports assistant initializes correctly"""
        from .chatbot_logic import SportsAssistant
        assistant = SportsAssistant()
        self.assertIsNotNone(assistant.conversation_history)
        self.assertEqual(len(assistant.conversation_history), 0)
