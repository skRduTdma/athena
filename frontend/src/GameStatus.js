import React, { useState, useEffect } from "react";
import axios from "axios";
import config from "./config.json";

const BACKEND_URL = "http://localhost:" + config.backend_port;

const GameStatus = () => {
  const [gameStatus, setGameStatus] = useState({
    current_hat: "",
    current_scenario: "",
  });

  // Function to fetch game status
  const fetchGameStatus = () => {
    axios
      .get(`${BACKEND_URL}/get_game_status`)
      .then((response) => {
        setGameStatus(response.data);
      })
      .catch((error) => console.error("Error fetching game status", error));
  };

  // Function to update hat color
  const updateHat = () => {
    axios
      .post(`${BACKEND_URL}/update_hat`)
      .then(() => {
        fetchGameStatus(); // Refresh status after update
      })
      .catch((error) => console.error("Error updating hat", error));
  };

  useEffect(() => {
    fetchGameStatus();
  }, []);

  return (
    <div className="game-status-container">
      <div>Current Hat: {gameStatus.current_hat}</div>
      <div>Current Scenario: {gameStatus.current_scenario}</div>
      <button onClick={updateHat}>Next Hat</button>
    </div>
  );
};

export default GameStatus;