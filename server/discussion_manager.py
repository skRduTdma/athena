import os
import time
import glob
import json
import base64
import logging
from pathlib import Path
from datetime import datetime
from stt_manager import STTManager

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)


class DiscussionManager:
    def __init__(self):
        self.discussion_path = "./discussion_data"
        self.current_dir = self.make_new_dir(time.time())
        self.last_active = {}
        self.stt_manager = STTManager()
        self.cur_mode = "withAthena"
        self.hat_order = ["Red", "White", "Green", "Yellow", "Black", "Blue"]
        self.stage_idx = 0

    def make_new_dir(self, current_timestamp: int):
        new_dir_timestamp_str = self.get_formatted_timestr(
            current_timestamp, "directory"
        )
        new_discussion_dir = (
            Path(self.discussion_path) / f"discussion_{new_dir_timestamp_str}"
        )
        new_discussion_dir.mkdir(parents=True, exist_ok=True)
        return new_discussion_dir

    def get_formatted_timestr(self, timestamp: int, type="file") -> str:
        if type == "directory":
            return datetime.fromtimestamp(timestamp).strftime("%y%m%d_%H%M")
        return datetime.fromtimestamp(timestamp).strftime("%y%m%d_%H%M%S")

    def get_recent_dashboard(self, user_id: str, mode: str = "run"):
        if mode == "run":
            dashboard = self.get_recent_image(user_id, "dashboard")
        else:
            dashboard = self.get_encoded_image_from_path("status_test/radar_sample.png")
        return dashboard

    def get_recent_recommendation(self, user_id: str, mode: str = "run"):
        if mode == "run":
            return None
        elif mode == "test":
            try:
                specific_directory = os.path.join(
                    self.current_dir, user_id, "recommendation_green"
                )

                file_pattern = os.path.join(specific_directory, f"recommendation_*.json")
                file_list = glob.glob(file_pattern)

                if not file_list:
                    raise FileNotFoundError(f"No recommendation files found for the user.")

                recent_file = max(file_list, key=os.path.getmtime)
                logger.info(f"Most recent recommendation file path: {recent_file}")

                with open(recent_file, "r", encoding="utf-8") as file:
                    file_content = json.load(file)
                    recommendation = {}
                    i = 0
                    for key in file_content:
                        if file_content[key] != "":
                            recommendation["option" + str(i)] = file_content[key].replace("\n", "<br>")
                            i += 1
                    if len(recommendation.keys()) < 3:
                        for j in range(i, 3):
                            recommendation["option" + str(j)] = "추천 안됨"
                return recommendation
            except Exception as e:
                logger.error(
                    f"An error occurred while retrieving the most recent recommendation for {user_id}: {e}"
                )
                raise
        else:
            recommendation = {
                "option0": "추천 1",
                "option1": "추천 2",
                "option2": "추천 3",
            }
        return recommendation

    def get_recent_image(self, user_id: str, image_type: str = "dashboard"):
        try:
            # Construct the path for the specific user's graph directory
            graph_directory = os.path.join(self.current_dir, user_id, image_type)

            # Get the list of graph files for the user
            graph_files = glob.glob(os.path.join(graph_directory, "*.png"))

            if not graph_files:
                raise FileNotFoundError("No graph files found for the user.")

            # Find the most recent graph file
            recent_graph_file = max(graph_files, key=os.path.getmtime)

            logger.info(f"Most recent graph file path: {recent_graph_file}")
            return self.get_encoded_image_from_path(recent_graph_file)
        except Exception as e:
            logger.error(
                f"An error occurred while retrieving the most recent graph status for {user_id}: {e}"
            )
            raise

    def get_recent_text(self, user_id: str, file_type: str = "summary"):
        try:
            # Determine the specific directory based on file type
            if file_type == "summary":
                specific_directory = os.path.join(
                    self.current_dir, user_id, "summaries"
                )
            elif file_type[:9] == "recommend":
                specific_directory = os.path.join(
                    self.current_dir, user_id, "recommends"
                )
            else:
                raise ValueError(f"Invalid file type specified: {file_type}")

            file_pattern = os.path.join(specific_directory, f"{file_type}_*.txt")
            file_list = glob.glob(file_pattern)

            if not file_list:
                raise FileNotFoundError(f"No {file_type} files found for the user.")

            recent_file = max(file_list, key=os.path.getmtime)
            logger.info(f"Most recent {file_type} file path: {recent_file}")

            with open(recent_file, "r", encoding="utf-8") as file:
                file_content = file.read()

            return file_content
        except Exception as e:
            logger.error(
                f"An error occurred while retrieving the most recent {file_type} for {user_id}: {e}"
            )
            raise

    def get_file_path(
        self, user_id: str, timestamp: int, file_type: str = "audio"
    ) -> str:
        try:
            formatted_time = self.get_formatted_timestr(timestamp)
            file_subdirectory = self.current_dir / user_id / file_type
            file_name = file_type + "_" + formatted_time
            if file_type == "audio":
                file_name += ".wav"
            elif file_type == "hat":
                file_name += ".json"
            elif file_type == "transcript":
                file_name += ".txt"
            elif file_type == "hat_status":
                file_name += ".png"
            elif file_type == "hat_variation":
                file_name += ".png"
            elif file_type == "summary":
                file_name += ".txt"
            elif file_type[:9] == "recommend":
                file_name += ".json"
            else:
                raise ValueError(f"Invalid file type specified: {file_type}")

            file_subdirectory.mkdir(parents=True, exist_ok=True)
            file_path = file_subdirectory / file_name
            logger.info(f"Generated file path for {file_type}: {file_path}")

            return str(file_path)
        except Exception as e:
            logger.error(
                f"An error occurred while creating file path for {file_type}: {e}"
            )
            raise

    def update_active(self, uid):
        self.last_active[uid] = datetime.now()

    def save_recommend(self, uid, response, timestamp, color):
        json_path = self.get_file_path(uid, timestamp, "recommendation_" + color)
        recom_dict = self.ensure_json_file_and_load(json_path)
        for i, res in enumerate(response):
            recom_dict[i] = res
        with open(json_path, "w", encoding="utf=8") as file:
            json.dump(recom_dict, file, ensure_ascii=False)

    def save_summary(self, uid, response, timestamp):
        file_path = self.get_file_path(uid, timestamp, "summary")
        with open(file_path, "w", encoding="utf=8") as file:
            file.write(response)

    def save_metric(self, metric, uid, response, timestamp):
        if metric == "hat":
            json_path = self.get_file_path(uid, timestamp, "hat")
            formatted_timestr = self.get_formatted_timestr(timestamp)
            hat_dict = self.ensure_json_file_and_load(json_path)
            hat_dict[formatted_timestr] = list(map(int, response.split()))
            with open(json_path, "w") as file:
                json.dump(hat_dict, file)
        elif metric == "contribution":
            pass

        else:  # novelty, relevance, workability
            pass

    def save_audio(self, uid, timestamp, audio_segment):
        file_path = self.get_file_path(uid, timestamp, "audio")
        audio_segment.export(file_path, format="wav")
        logger.warning(f"Processed audio data and saved as {file_path}")

    def save_trascript(self, uid, timestamp):
        audio_path = self.get_file_path(uid, timestamp, "audio")
        transcript = self.stt_manager.transcribe_audio(audio_path)
        transcript_path = self.get_file_path(uid, timestamp, "transcript")
        with open(transcript_path, "w", encoding="utf-8") as f:
            f.write(transcript)
        return transcript

    def save_graph(self, metric, uid, timestamp):
        if metric == "hat":
            json_path = self.get_file_path(uid, timestamp, "hat")
            formatted_timestr = self.get_formatted_timestr(timestamp)
            hat_dict = self.ensure_json_file_and_load(json_path)
            v = hat_dict[formatted_timestr]
            self.save_hat_status(v, uid, timestamp)
            self.save_hat_variations(hat_dict, uid, timestamp)

        elif metric == "contribution":
            pass

        else:  # novelty, relevance, workability
            pass

    def ensure_json_file_and_load(self, json_path):
        if not os.path.exists(json_path):
            with open(json_path, "w") as f:
                json.dump({}, f)
        with open(json_path, "r") as f:
            return json.load(f)

    def get_encoded_image_from_path(self, image_path: str):
        with open(image_path, "rb") as image_file:
            encoded_image = base64.b64encode(image_file.read()).decode("utf-8")
        return encoded_image

    def get_current_status(self):
        return {
            "current_hat": self.hat_order[self.stage_idx],
            "current_mode": self.cur_mode,
        }

    def update_hat(self):
        self.stage_idx = (self.stage_idx + 1) % len(self.hat_order)

    def set_scenario(self, mode):
        self.cur_mode = mode
