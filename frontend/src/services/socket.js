export const connectWebSocket = (scanId, onMessage) => {
    // Determine the WS URL (using the proxy /ws ensures we connect via Vite correctly if proxy ws=true, 
    // or we can connect directly if we prefer). The prompt specifies connecting to the proxied or direct WS.
    // "8. Frontend uses /api prefix... proxied by Vite"
    // "7. WebSocket connects directly to ws://localhost:8000/ws/{scan_id} (Vite proxies /ws too)"
    
    // We'll use the current host's protocol to decide ws vs wss
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    // Use the Vite dev server's host since it proxies /ws to localhost:8000
    const wsUrl = `${protocol}//${window.location.host}/ws/${scanId}`;
    
    const socket = new WebSocket(wsUrl);

    socket.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            onMessage(data);
        } catch (e) {
            console.error("Failed to parse websocket message", e);
        }
    };

    socket.onerror = (error) => {
        console.error("WebSocket error:", error);
    };

    return {
        socket,
        disconnect: () => socket.close()
    };
};
