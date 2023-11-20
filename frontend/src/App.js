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

const Transcription = ({ transcriptions }) => {
  // Sort transcriptions by time
  const sortedTranscriptions = transcriptions.sort((a, b) => a.time.localeCompare(b.time));

  return (
    <div className="transcription-container">
      {sortedTranscriptions.length > 0 ? (
        sortedTranscriptions.map((transcriptData, index) => (
          <div key={index} className={`transcription user-${transcriptData.user_id}`}>
            <div className="transcript-header">
              <span className="user-id">{transcriptData.user_id}</span>
              <span className="timestamp">{transcriptData.time}</span>
            </div>
            <p className="transcript-text">{transcriptData.transcript}</p>
          </div>
        ))
      ) : (
        <div className="no-transcription">No transcriptions available.</div>
      )}
    </div>
  );
};

const App = () => {
  const [userStatuses, setUserStatuses] = useState({});
  const [discussions, setDiscussions] = useState([]);
  const [transcriptions, setTranscriptions] = useState([]);
  const [selectedDiscussion, setSelectedDiscussion] = useState('');

  useEffect(() => {
    // Fetch list of discussions
    axios.get(`${BACKEND_URL}/list_discussions`)
      .then(response => setDiscussions(response.data.discussions))
      .catch(error => console.error("Error fetching discussions", error));
  }, []);

  useEffect(() => {
    if (!selectedDiscussion) return;
  
    const fetchStatuses = () => {
      axios.get(`${BACKEND_URL}/check_connectivity?discussion_date=${selectedDiscussion}`)
        .then(response => setUserStatuses(response.data))
        .catch(error => console.error("Error checking connectivity", error));
    };
  
    const fetchTranscriptions = () => {
      axios.get(`${BACKEND_URL}/get_transcriptions?discussion_date=${selectedDiscussion}`)
        .then(response => setTranscriptions(response.data.transcriptions))
        .catch(error => console.error("Error fetching transcriptions", error));
    };
  
    fetchStatuses();
    fetchTranscriptions();

    const interval = setInterval(() => {
      fetchStatuses();
      fetchTranscriptions();
    }, CHECK_INTERVAL);

    return () => clearInterval(interval);
  }, [selectedDiscussion]);

  // Function to handle discussion selection
  const handleDiscussionSelect = (event) => {
    setSelectedDiscussion(event.target.value);
  };
  
  return (
    <div className="App">
      <Header />
      <div className="discussion-selector">
        <label>Select Discussion: </label>
        <select onChange={handleDiscussionSelect} value={selectedDiscussion}>
          <option value="">--Choose a discussion--</option>
          {discussions.map((discussion, index) => (
            <option key={index} value={discussion}>{discussion}</option>
          ))}
        </select>
      </div>
      <Status userStatuses={userStatuses} />
      <Transcription transcriptions={transcriptions} />
    </div>
  );
};

export default App;
