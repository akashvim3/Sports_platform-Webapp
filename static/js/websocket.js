// WebSocket Manager for Live Updates
class WebSocketManager {
    constructor() {
        this.connections = {};
        this.reconnectAttempts = {};
        this.maxReconnectAttempts = 5;
        this.reconnectDelay = 3000;
    }

    connect(name, url, handlers) {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}${url}`;

        try {
            const socket = new WebSocket(wsUrl);

            socket.onopen = (event) => {
                console.log(`WebSocket connected: ${name}`);
                this.reconnectAttempts[name] = 0;
                if (handlers.onOpen) handlers.onOpen(event);
            };

            socket.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    if (handlers.onMessage) handlers.onMessage(data);
                } catch (error) {
                    console.error('Error parsing WebSocket message:', error);
                }
            };

            socket.onerror = (error) => {
                console.error(`WebSocket error (${name}):`, error);
                if (handlers.onError) handlers.onError(error);
            };

            socket.onclose = (event) => {
                console.log(`WebSocket closed: ${name}`);
                delete this.connections[name];

                if (handlers.onClose) handlers.onClose(event);

                // Attempt to reconnect
                if (this.reconnectAttempts[name] < this.maxReconnectAttempts) {
                    this.reconnectAttempts[name] = (this.reconnectAttempts[name] || 0) + 1;
                    console.log(`Reconnecting ${name} (attempt ${this.reconnectAttempts[name]})...`);
                    setTimeout(() => {
                        this.connect(name, url, handlers);
                    }, this.reconnectDelay);
                } else {
                    console.error(`Max reconnection attempts reached for ${name}`);
                }
            };

            this.connections[name] = socket;
            return socket;

        } catch (error) {
            console.error(`Failed to create WebSocket connection (${name}):`, error);
            return null;
        }
    }

    send(name, data) {
        const socket = this.connections[name];
        if (socket && socket.readyState === WebSocket.OPEN) {
            socket.send(JSON.stringify(data));
            return true;
        }
        console.warn(`WebSocket ${name} is not open`);
        return false;
    }

    close(name) {
        const socket = this.connections[name];
        if (socket) {
            socket.close();
            delete this.connections[name];
        }
    }

    closeAll() {
        Object.keys(this.connections).forEach(name => {
            this.close(name);
        });
    }
}

// Global WebSocket manager instance
window.wsManager = new WebSocketManager();

// Clean up on page unload
window.addEventListener('beforeunload', () => {
    window.wsManager.closeAll();
});
