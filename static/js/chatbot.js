/**
 * SportScore Live Chatbot - Complete Implementation
 * AI-powered sports assistant for real-time sports queries
 * Version: 2.0
 */

class SportsChatbot {
    constructor() {
        // Configuration
        this.config = {
            apiEndpoint: '/chatbot/message/',
            historyEndpoint: '/chatbot/history/',
            maxHistoryMessages: 50,
            typingDelay: 500,
            autoScrollThreshold: 100,
            maxRetries: 3
        };

        // State
        this.state = {
            sessionId: this.getOrCreateSessionId(),
            isOpen: false,
            isProcessing: false,
            autoScroll: true,
            unreadCount: 0,
            retryCount: 0
        };

        // Initialize
        this.init();
    }

    /**
     * Initialize chatbot
     */
    init() {
        console.log('Initializing SportsChatbot...');

        // Wait for DOM
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => this.setup());
        } else {
            this.setup();
        }
    }

    /**
     * Setup chatbot
     */
    setup() {
        this.initializeElements();
        this.attachEventListeners();
        this.loadChatHistory();
        this.addWelcomeMessage();
        this.setupQuickActions();

        console.log('SportsChatbot initialized successfully');
    }

    /**
     * Initialize DOM elements
     */
    initializeElements() {
        this.elements = {
            toggle: document.getElementById('chatbot-toggle'),
            window: document.getElementById('chatbot-window'),
            close: document.getElementById('chatbot-close'),
            input: document.getElementById('chatbot-input'),
            send: document.getElementById('chatbot-send'),
            messages: document.getElementById('chatbot-messages'),
            badge: document.getElementById('unread-badge')
        };

        // Validate required elements
        const requiredElements = ['toggle', 'window', 'input', 'send', 'messages'];
        const missing = requiredElements.filter(key => !this.elements[key]);

        if (missing.length > 0) {
            console.error('Chatbot: Missing required elements:', missing);
            return false;
        }

        return true;
    }

    /**
     * Attach event listeners
     */
    attachEventListeners() {
        // Toggle button
        this.elements.toggle?.addEventListener('click', (e) => {
            e.preventDefault();
            this.toggleChat();
        });

        // Close button
        this.elements.close?.addEventListener('click', (e) => {
            e.preventDefault();
            this.closeChat();
        });

        // Send button
        this.elements.send?.addEventListener('click', (e) => {
            e.preventDefault();
            this.sendMessage();
        });

        // Input field events
        if (this.elements.input) {
            // Enter key to send
            this.elements.input.addEventListener('keypress', (e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    this.sendMessage();
                }
            });

            // Auto-resize textarea
            this.elements.input.addEventListener('input', (e) => {
                this.autoResizeInput(e.target);
            });

            // Show typing indicator to other users (future feature)
            this.elements.input.addEventListener('keyup', this.debounce(() => {
                this.onTyping();
            }, 300));
        }

        // Scroll event
        if (this.elements.messages) {
            this.elements.messages.addEventListener('scroll', () => {
                this.onScroll();
            });
        }

        // Click outside to close (optional)
        document.addEventListener('click', (e) => {
            if (this.state.isOpen &&
                !this.elements.window?.contains(e.target) &&
                !this.elements.toggle?.contains(e.target)) {
                // Uncomment to enable click-outside-to-close
                // this.closeChat();
            }
        });

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + K to toggle chat
            if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
                e.preventDefault();
                this.toggleChat();
            }

            // ESC to close chat
            if (e.key === 'Escape' && this.state.isOpen) {
                this.closeChat();
            }
        });

        // Window resize
        window.addEventListener('resize', this.debounce(() => {
            this.adjustChatPosition();
        }, 250));
    }

    /**
     * Get or create session ID
     */
    getOrCreateSessionId() {
        let sessionId = localStorage.getItem('chatbot_session_id');

        if (!sessionId) {
            sessionId = this.generateSessionId();
            localStorage.setItem('chatbot_session_id', sessionId);
        }

        return sessionId;
    }

    /**
     * Generate unique session ID
     */
    generateSessionId() {
        const timestamp = Date.now();
        const random = Math.random().toString(36).substring(2, 11);
        return `session_${timestamp}_${random}`;
    }

    /**
     * Toggle chat window
     */
    toggleChat() {
        if (this.state.isOpen) {
            this.closeChat();
        } else {
            this.openChat();
        }
    }

    /**
     * Open chat window
     */
    openChat() {
        this.state.isOpen = true;
        this.elements.window?.classList.remove('hidden');
        this.elements.window?.classList.add('animate-slideUp');
        this.elements.input?.focus();
        this.clearUnreadBadge();
        this.scrollToBottom();

        // Track event
        this.trackEvent('chat_opened');

        // Remove animation class after animation completes
        setTimeout(() => {
            this.elements.window?.classList.remove('animate-slideUp');
        }, 300);
    }

    /**
     * Close chat window
     */
    closeChat() {
        this.state.isOpen = false;
        this.elements.window?.classList.add('animate-slideDown');

        setTimeout(() => {
            this.elements.window?.classList.add('hidden');
            this.elements.window?.classList.remove('animate-slideDown');
        }, 300);

        // Track event
        this.trackEvent('chat_closed');
    }

    /**
     * Send message to chatbot
     */
    async sendMessage() {
        const message = this.elements.input?.value.trim();

        // Validate message
        if (!message) {
            this.shakeInput();
            return;
        }

        // Check if already processing
        if (this.state.isProcessing) {
            console.log('Already processing a message');
            return;
        }

        // Set processing state
        this.state.isProcessing = true;
        this.setInputState(false);

        // Display user message
        this.addMessage(message, 'user');

        // Clear input
        this.elements.input.value = '';
        this.autoResizeInput(this.elements.input);

        // Show typing indicator
        this.showTypingIndicator();

        // Track event
        this.trackEvent('message_sent', {
            message_length: message.length,
            session_id: this.state.sessionId
        });

        try {
            // Fetch response from server
            const response = await this.fetchChatbotResponse(message);

            // Remove typing indicator
            this.removeTypingIndicator();

            // Handle response
            if (response.response) {
                // Add bot response
                this.addMessage(response.response, 'bot');

                // Update session ID if changed
                if (response.session_id && response.session_id !== this.state.sessionId) {
                    this.state.sessionId = response.session_id;
                    localStorage.setItem('chatbot_session_id', response.session_id);
                }

                // Reset retry count
                this.state.retryCount = 0;

                // Track response
                this.trackEvent('response_received', {
                    response_length: response.response.length
                });
            } else if (response.error) {
                // Handle error
                this.handleError(response.error);
            } else {
                // Unexpected response
                this.handleError('Unexpected response format');
            }

        } catch (error) {
            console.error('Chatbot error:', error);
            this.removeTypingIndicator();

            // Retry logic
            if (this.state.retryCount < this.config.maxRetries) {
                this.state.retryCount++;
                this.addMessage(
                    `Connection error. Retrying... (${this.state.retryCount}/${this.config.maxRetries})`,
                    'bot',
                    'warning'
                );

                // Retry after delay
                setTimeout(() => {
                    this.sendMessage();
                }, 1000 * this.state.retryCount);
            } else {
                // Max retries reached
                this.handleError(error.message || 'Connection failed');
                this.state.retryCount = 0;
            }

        } finally {
            // Reset processing state
            this.state.isProcessing = false;
            this.setInputState(true);
            this.elements.input?.focus();
        }
    }

    /**
     * Fetch chatbot response from server
     */
    async fetchChatbotResponse(message) {
        const url = this.config.apiEndpoint;
        const csrfToken = this.getCsrfToken();

        const response = await fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken,
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify({
                message: message,
                session_id: this.state.sessionId
            }),
            credentials: 'same-origin'
        });

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        return await response.json();
    }

    /**
     * Add message to chat
     */
    addMessage(text, sender, type = 'normal') {
        if (!this.elements.messages) return;

        // Create message container
        const messageDiv = document.createElement('div');
        const isUser = sender === 'user';

        messageDiv.className = `flex items-start space-x-2 message-animation mb-4 ${
            isUser ? 'flex-row-reverse space-x-reverse' : ''
        }`;

        // Create avatar/icon
        const iconDiv = document.createElement('div');
        if (isUser) {
            iconDiv.className = 'bg-purple-100 rounded-full p-2 flex-shrink-0';
            iconDiv.innerHTML = '<i class="fas fa-user text-purple-600 text-sm"></i>';
        } else {
            iconDiv.className = 'bg-indigo-100 rounded-full p-2 flex-shrink-0';
            iconDiv.innerHTML = '<i class="fas fa-robot text-indigo-600 text-sm"></i>';
        }

        // Create message bubble
        const bubbleDiv = document.createElement('div');
        bubbleDiv.className = `rounded-lg p-3 shadow-sm max-w-xs ${
            isUser ? 'user-message ml-auto' : 'bot-message bg-white'
        }`;

        // Add type-specific styling
        if (type === 'error') {
            bubbleDiv.classList.add('border-2', 'border-red-300', 'bg-red-50');
        } else if (type === 'warning') {
            bubbleDiv.classList.add('border-2', 'border-yellow-300', 'bg-yellow-50');
        }

        // Create message text
        const textP = document.createElement('p');
        textP.className = `text-sm ${isUser ? 'text-white' : 'text-gray-800'}`;
        textP.innerHTML = this.formatMessage(text);

        // Create timestamp
        const timeSpan = document.createElement('span');
        timeSpan.className = 'text-xs text-gray-400 mt-1 block';
        timeSpan.textContent = this.getCurrentTime();

        // Assemble message
        bubbleDiv.appendChild(textP);
        bubbleDiv.appendChild(timeSpan);
        messageDiv.appendChild(iconDiv);
        messageDiv.appendChild(bubbleDiv);

        // Add to messages container
        this.elements.messages.appendChild(messageDiv);

        // Auto-scroll to bottom
        this.scrollToBottom();

        // Save to history
        this.saveMessageToHistory(text, sender, type);

        // Show notification if chat is closed and message is from bot
        if (!this.state.isOpen && sender === 'bot') {
            this.showNotification();
        }
    }

    /**
     * Format message text (support for links, emphasis, etc.)
     */
    formatMessage(text) {
        // Escape HTML
        let formatted = this.escapeHtml(text);

        // Convert URLs to links
        formatted = formatted.replace(
            /(https?://[^s]+)/g,
            '<a href="$1" target="_blank" rel="noopener noreferrer" class="text-blue-600 underline">$1</a>'
        );

        // Convert line breaks
        formatted = formatted.replace(/
/g, '<br>');

        // Support for bold text **text**
        formatted = formatted.replace(/**([^*]+)**/g, '<strong>$1</strong>');

        // Support for italic text *text*
        formatted = formatted.replace(/*([^*]+)*/g, '<em>$1</em>');

        return formatted;
    }

    /**
     * Show typing indicator
     */
    showTypingIndicator() {
        if (!this.elements.messages) return;

        // Remove existing indicator
        this.removeTypingIndicator();

        const typingDiv = document.createElement('div');
        typingDiv.id = 'typing-indicator';
        typingDiv.className = 'flex items-start space-x-2 mb-4 message-animation';
        typingDiv.innerHTML = `
            <div class="bg-indigo-100 rounded-full p-2 flex-shrink-0">
                <i class="fas fa-robot text-indigo-600 text-sm"></i>
            </div>
            <div class="bg-white rounded-lg p-3 shadow-sm">
                <div class="flex space-x-1">
                    <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                    <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
                    <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.4s"></div>
                </div>
            </div>
        `;

        this.elements.messages.appendChild(typingDiv);
        this.scrollToBottom();
    }

    /**
     * Remove typing indicator
     */
    removeTypingIndicator() {
        const indicator = document.getElementById('typing-indicator');
        if (indicator) {
            indicator.remove();
        }
    }

    /**
     * Scroll to bottom of messages
     */
    scrollToBottom(force = false) {
        if (!this.elements.messages) return;

        if (this.state.autoScroll || force) {
            setTimeout(() => {
                this.elements.messages.scrollTop = this.elements.messages.scrollHeight;
            }, 100);
        }
    }

    /**
     * Handle scroll event
     */
    onScroll() {
        if (!this.elements.messages) return;

        const { scrollTop, scrollHeight, clientHeight } = this.elements.messages;
        const isNearBottom = scrollHeight - scrollTop - clientHeight < this.config.autoScrollThreshold;

        this.state.autoScroll = isNearBottom;
    }

    /**
     * Show notification badge
     */
    showNotification() {
        if (!this.elements.badge) return;

        this.state.unreadCount++;
        this.elements.badge.textContent = this.state.unreadCount;
        this.elements.badge.style.display = 'flex';

        // Play notification sound (optional)
        this.playNotificationSound();
    }

    /**
     * Clear notification badge
     */
    clearUnreadBadge() {
        if (!this.elements.badge) return;

        this.state.unreadCount = 0;
        this.elements.badge.textContent = '0';
        this.elements.badge.style.display = 'none';
    }

    /**
     * Play notification sound
     */
    playNotificationSound() {
        try {
            const audio = new Audio('data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBjGJ0fDTgjMGHm7A7+OZSAMUX7Pp69FdFApFn+DyvmwhBjGJ0fDTgjMGHm7A7+OZSAMUX7Pp69FdFApFn+DyvmwhBjGJ0fDTgjMGHm7A7+OZSAMUX7Pp69FdFApFn+DyvmwhBjGJ0fDTgjMGHm7A7+OZSAMUXrPp69FdFA==');
            audio.volume = 0.3;
            audio.play().catch(e => console.log('Cannot play sound:', e));
        } catch (e) {
            console.log('Sound not supported');
        }
    }

    /**
     * Set input state (enabled/disabled)
     */
    setInputState(enabled) {
        if (!this.elements.input || !this.elements.send) return;

        this.elements.input.disabled = !enabled;
        this.elements.send.disabled = !enabled;

        if (enabled) {
            this.elements.send.classList.remove('opacity-50', 'cursor-not-allowed');
            this.elements.input.placeholder = 'Type your message...';
        } else {
            this.elements.send.classList.add('opacity-50', 'cursor-not-allowed');
            this.elements.input.placeholder = 'Processing...';
        }
    }

    /**
     * Shake input for emphasis
     */
    shakeInput() {
        if (!this.elements.input) return;

        this.elements.input.classList.add('animate-shake');
        setTimeout(() => {
            this.elements.input?.classList.remove('animate-shake');
        }, 500);
    }

    /**
     * Auto-resize input field
     */
    autoResizeInput(input) {
        if (!input) return;

        input.style.height = 'auto';
        const newHeight = Math.min(input.scrollHeight, 120);
        input.style.height = newHeight + 'px';
    }

    /**
     * Handle error
     */
    handleError(errorMessage) {
        const message = errorMessage || 'Something went wrong. Please try again.';
        this.addMessage(
            `⚠️ ${message}`,
            'bot',
            'error'
        );

        this.trackEvent('error', { error: message });
    }

    /**
     * Save message to history
     */
    saveMessageToHistory(message, sender, type = 'normal') {
        try {
            const history = this.getChatHistory();

            history.push({
                message,
                sender,
                type,
                timestamp: Date.now()
            });

            // Keep only last N messages
            if (history.length > this.config.maxHistoryMessages) {
                history.splice(0, history.length - this.config.maxHistoryMessages);
            }

            localStorage.setItem(
                `chat_history_${this.state.sessionId}`,
                JSON.stringify(history)
            );
        } catch (error) {
            console.error('Error saving chat history:', error);
        }
    }

    /**
     * Get chat history
     */
    getChatHistory() {
        try {
            const key = `chat_history_${this.state.sessionId}`;
            const history = localStorage.getItem(key);
            return history ? JSON.parse(history) : [];
        } catch (error) {
            console.error('Error loading chat history:', error);
            return [];
        }
    }

    /**
     * Load chat history
     */
    loadChatHistory() {
        const history = this.getChatHistory();

        if (history.length > 0) {
            // Load last 10 messages
            const recentMessages = history.slice(-10);

            recentMessages.forEach(item => {
                this.addMessageWithoutSaving(item.message, item.sender, item.type);
            });

            this.scrollToBottom(true);
        }
    }

    /**
     * Add message without saving
     */
    addMessageWithoutSaving(text, sender, type = 'normal') {
        if (!this.elements.messages) return;

        const messageDiv = document.createElement('div');
        const isUser = sender === 'user';

        messageDiv.className = `flex items-start space-x-2 mb-4 ${
            isUser ? 'flex-row-reverse space-x-reverse' : ''
        }`;

        const iconDiv = document.createElement('div');
        if (isUser) {
            iconDiv.className = 'bg-purple-100 rounded-full p-2 flex-shrink-0';
            iconDiv.innerHTML = '<i class="fas fa-user text-purple-600 text-sm"></i>';
        } else {
            iconDiv.className = 'bg-indigo-100 rounded-full p-2 flex-shrink-0';
            iconDiv.innerHTML = '<i class="fas fa-robot text-indigo-600 text-sm"></i>';
        }

        const bubbleDiv = document.createElement('div');
        bubbleDiv.className = `rounded-lg p-3 shadow-sm max-w-xs ${
            isUser ? 'user-message ml-auto' : 'bot-message bg-white'
        }`;

        const textP = document.createElement('p');
        textP.className = `text-sm ${isUser ? 'text-white' : 'text-gray-800'}`;
        textP.innerHTML = this.formatMessage(text);

        bubbleDiv.appendChild(textP);
        messageDiv.appendChild(iconDiv);
        messageDiv.appendChild(bubbleDiv);

        this.elements.messages.appendChild(messageDiv);
    }

    /**
     * Clear chat history
     */
    clearHistory() {
        if (!confirm('Are you sure you want to clear chat history?')) {
            return;
        }

        try {
            localStorage.removeItem(`chat_history_${this.state.sessionId}`);
            this.elements.messages.innerHTML = '';
            this.addWelcomeMessage();
            this.trackEvent('history_cleared');
        } catch (error) {
            console.error('Error clearing history:', error);
        }
    }

    /**
     * Add welcome message
     */
    addWelcomeMessage() {
        const welcomeMessage = "Hello! I'm your sports assistant. 👋

Ask me about:
• Live scores
• Upcoming fixtures
• Tournament standings
• Team information

How can I help you today?";

        // Check if welcome message already exists
        const history = this.getChatHistory();
        if (history.length === 0) {
            this.addMessage(welcomeMessage, 'bot');
        }
    }

    /**
     * Setup quick actions
     */
    setupQuickActions() {
        const quickActions = [
            { text: '⚽ Live Matches', message: 'Show me current live matches' },
            { text: '📅 Fixtures', message: 'What are the upcoming fixtures?' },
            { text: '🏆 Standings', message: 'Show tournament standings' },
            { text: '⭐ Top Teams', message: 'Who are the top teams?' }
        ];

        // You can add quick action buttons dynamically here
        // This is a placeholder for future implementation
    }

    /**
     * Adjust chat position based on screen size
     */
    adjustChatPosition() {
        if (!this.elements.window) return;

        const isMobile = window.innerWidth < 768;

        if (isMobile) {
            this.elements.window.style.width = 'calc(100vw - 32px)';
            this.elements.window.style.right = '16px';
            this.elements.window.style.bottom = '80px';
        } else {
            this.elements.window.style.width = '';
            this.elements.window.style.right = '';
            this.elements.window.style.bottom = '';
        }
    }

    /**
     * On typing callback
     */
    onTyping() {
        // Placeholder for future typing indicator to server
        console.log('User is typing...');
    }

    /**
     * Get current time
     */
    getCurrentTime() {
        const now = new Date();
        return now.toLocaleTimeString('en-US', {
            hour: '2-digit',
            minute: '2-digit'
        });
    }

    /**
     * Escape HTML
     */
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    /**
     * Get CSRF token
     */
    getCsrfToken() {
        // Try cookie first
        const cookies = document.cookie.split('; ');
        for (let cookie of cookies) {
            const [name, value] = cookie.split('=');
            if (name === 'csrftoken') {
                return decodeURIComponent(value);
            }
        }

        // Try meta tag
        const meta = document.querySelector('meta[name="csrf-token"]');
        if (meta) {
            return meta.getAttribute('content');
        }

        // Try hidden input
        const input = document.querySelector('input[name="csrfmiddlewaretoken"]');
        if (input) {
            return input.value;
        }

        console.warn('CSRF token not found');
        return '';
    }

    /**
     * Track event (analytics)
     */
    trackEvent(eventName, properties = {}) {
        console.log('Chatbot Event:', eventName, properties);

        // Google Analytics
        if (typeof gtag !== 'undefined') {
            gtag('event', eventName, {
                event_category: 'Chatbot',
                ...properties
            });
        }

        // Facebook Pixel
        if (typeof fbq !== 'undefined') {
            fbq('trackCustom', eventName, properties);
        }

        // Custom analytics endpoint
        // fetch('/api/analytics/', { ... });
    }

    /**
     * Debounce helper
     */
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    /**
     * Destroy chatbot
     */
    destroy() {
        // Remove event listeners
        // Clean up resources
        console.log('Chatbot destroyed');
    }
}

// Initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeChatbot);
} else {
    initializeChatbot();
}

function initializeChatbot() {
    // Create global instance
    window.sportsChatbot = new SportsChatbot();

    // Add shake animation CSS if not present
    if (!document.getElementById('chatbot-animations')) {
        const style = document.createElement('style');
        style.id = 'chatbot-animations';
        style.textContent = `
            @keyframes shake {
                0%, 100% { transform: translateX(0); }
                25% { transform: translateX(-10px); }
                75% { transform: translateX(10px); }
            }
            .animate-shake {
                animation: shake 0.3s ease-in-out;
            }
            @keyframes slideUp {
                from {
                    opacity: 0;
                    transform: translateY(20px) scale(0.95);
                }
                to {
                    opacity: 1;
                    transform: translateY(0) scale(1);
                }
            }
            .animate-slideUp {
                animation: slideUp 0.3s ease-out;
            }
            @keyframes slideDown {
                from {
                    opacity: 1;
                    transform: translateY(0) scale(1);
                }
                to {
                    opacity: 0;
                    transform: translateY(20px) scale(0.95);
                }
            }
            .animate-slideDown {
                animation: slideDown 0.3s ease-in;
            }
        `;
        document.head.appendChild(style);
    }

    console.log('✅ SportsChatbot ready!');
}

// Export for module systems
if (typeof module !== 'undefined' && module.exports) {
    module.exports = SportsChatbot;
}