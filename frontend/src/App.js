import React, { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";
import config from "./config.json";

const CHECK_INTERVAL = 10000; // 10 seconds
const BACKEND_URL = "http://localhost:" + config.backend_port;

// Header component
const Header = () => (
  <header className="App-header">
    <h1>Athena</h1>
    <p>Creative Group Discussion in VR supported by LLMs</p>
  </header>
);

const Status = ({ userStatuses }) => {
  const userEntries = Object.entries(userStatuses);
  const isConnected = userEntries.length > 0;

  return (
    <div className="status-container">
      {isConnected ? (
        userEntries.map(([userId, isConnected]) => (
          <div key={userId} className="user-status">
            User {userId} Status: {isConnected ? "Connected" : "Disconnected"}
          </div>
        ))
      ) : (
        <div className="no-users">No users are currently connected.</div>
      )}
    </div>
  );
};

const App = () => {
  const [userStatuses, setUserStatuses] = useState({});

  useEffect(() => {
    const interval = setInterval(() => {
      axios
        .get(`${BACKEND_URL}/check_connectivity`)
        .then((response) => {
          console.log(response);
          setUserStatuses(response.data);
        })
        .catch((error) => {
          console.error("Error checking connectivity", error);
        });
    }, CHECK_INTERVAL);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="App">
      <Header />
      <Status userStatuses={userStatuses} />
    </div>
  );
};

export default App;
