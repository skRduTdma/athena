import React, { useState, useEffect } from "react";
import "./App.css";

// Header component
const Header = () => (
  <header className="App-header">
    <h1>Athena</h1>
    <p>Real-time Discussion Monitoring</p>
  </header>
);

// Status component
const Status = ({ isConnected }) => (
  <div id="status">
    HMD Status: {isConnected ? "Connected" : "Disconnected"}
  </div>
);

// WebSocket utility hook
const useWebSocket = (url, onMessage) => {
  useEffect(() => {
    const ws = new WebSocket(url);

    ws.onmessage = (message) => {
      onMessage(JSON.parse(message.data));
    };

    return () => {
      ws.close();
    };
  }, [url, onMessage]);
};

// Main App component
const App = () => {
  const [isConnected, setConnected] = useState(false);

  // Function to handle messages received from the WebSocket
  const handleMessage = (data) => {
    if (data.event === "conversation-started") {
      console.log("Conversation has started");
      // Handle conversation started event
    }
  };

  // Establish WebSocket connection
  useWebSocket("ws://localhost:8484", handleMessage);

  // Function to check HMD connectivity
  const checkConnectivity = () => {
    fetch("/api/hmd-connectivity")
      .then((response) => response.json())
      .then((data) => {
        setConnected(data.connected);
      });
  };

  return (
    <div className="App">
      <Header />
      <Status isConnected={isConnected} />
      <button onClick={checkConnectivity}>Check HMD Connectivity</button>
    </div>
  );
};

export default App;
