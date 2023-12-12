import React, { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";
import config from "./config.json";
import GameStatus from "./GameStatus";

const CHECK_INTERVAL = 5000; // 5 seconds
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
  const sortedTranscriptions = [...transcriptions].sort((a, b) => a.time.localeCompare(b.time));

  // Function to parse time strings into a Date object
  const parseTimeToDate = (timeStr) => {
    const [datePart, timePart] = timeStr.split('_');
    const year = parseInt(datePart.substring(0, 2), 10) + 2000; // Adjust for YY to YYYY
    const month = parseInt(datePart.substring(2, 4), 10) - 1; // Month index starts from 0
    const day = parseInt(datePart.substring(4, 6), 10);
    const hours = parseInt(timePart.substring(0, 2), 10);
    const minutes = parseInt(timePart.substring(2, 4), 10);
    const seconds = parseInt(timePart.substring(4, 6), 10);
    return new Date(year, month, day, hours, minutes, seconds);
  };

  // Then, group sorted transcriptions by the same user and time proximity
  const groupedTranscriptions = sortedTranscriptions.reduce((acc, transcript) => {
    const lastTranscriptGroup = acc.length > 0 ? acc[acc.length - 1] : null;

    // Check if the current transcript should merge with the previous group
    if (lastTranscriptGroup && lastTranscriptGroup.user_id === transcript.user_id) {
      const lastTranscriptTime = parseTimeToDate(lastTranscriptGroup.endTime);
      const currentTranscriptTime = parseTimeToDate(transcript.time);
      const timeDiff = (currentTranscriptTime - lastTranscriptTime) / 1000; // Difference in seconds

      // Merge if the time difference is below a certain threshold (e.g., 60 seconds)
      if (timeDiff <= 60) {
        lastTranscriptGroup.transcripts.push(transcript);
        lastTranscriptGroup.endTime = transcript.time; // Update end time of the group
      } else {
        acc.push({ user_id: transcript.user_id, transcripts: [transcript], startTime: transcript.time, endTime: transcript.time });
      }
    } else {
      acc.push({ user_id: transcript.user_id, transcripts: [transcript], startTime: transcript.time, endTime: transcript.time });
    }
    return acc;
  }, []);

  return (
    <div className="transcription-container">
      {groupedTranscriptions.map((group, index) => (
        <div key={index} className={`transcription user-${group.user_id}`}>
          <div className="transcript-header">
            <span className="user-id">{group.user_id}</span>
            <span className="timestamp">{group.startTime} - {group.endTime}</span>
          </div>
          <p className="transcript-text">
            {group.transcripts.map(t => t.transcript).join(' ')}
          </p>
        </div>
      ))}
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
      <GameStatus />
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
