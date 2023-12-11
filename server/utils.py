import os
import json
import glob
import base64
import logging
from datetime import datetime
from pathlib import Path

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

DATA_PATH = "./discussion_data"
discussion_INTERVAL = 15 * 60  # 15 minutes in seconds


def ensure_json_file_and_load(json_path):
    # Check if the file exists
    if not os.path.exists(json_path):
        result_dict = {}
        with open(json_path, "w") as f:
            json.dump(result_dict, f)
    else:
        # If the file exists, load its contents
        with open(json_path, "r") as f:
            result_dict = json.load(f)
    return result_dict


def get_formatted_timestr(timestamp: int, type="file") -> str:
    if type == "directory":
        return datetime.fromtimestamp(timestamp).strftime("%y%m%d_%H%M")
    return datetime.fromtimestamp(timestamp).strftime("%y%m%d_%H%M%S")


def get_recent_discussion_directory(current_timestamp: int):
    # Get all discussion directories
    all_discussion_dirs = [
        d for d in Path(DATA_PATH).iterdir() if d.is_dir() and "discussion_" in d.name
    ]

    # Check each directory for the most recent one within the 15-minute interval
    for discussion_dir in sorted(all_discussion_dirs, reverse=True):
        # Extract the timestamp from the directory name
        dir_timestamp_str = (
            discussion_dir.name.split("_")[1] + "_" + discussion_dir.name.split("_")[2]
        )
        dir_timestamp = datetime.strptime(dir_timestamp_str, "%y%m%d_%H%M").timestamp()

        # If the directory's timestamp is within the last 15 minutes, return it
        if current_timestamp - dir_timestamp < discussion_INTERVAL:
            return discussion_dir

    # If no recent directory is found, create a new one
    new_dir_timestamp_str = get_formatted_timestr(current_timestamp, "directory")
    new_discussion_dir = Path(DATA_PATH) / f"discussion_{new_dir_timestamp_str}"
    new_discussion_dir.mkdir(parents=True, exist_ok=True)
    return new_discussion_dir


def get_file_path(user_id: str, timestamp: int, file_type: str = "audio") -> str:
    try:
        formatted_time = get_formatted_timestr(timestamp)
        discussion_directory = get_recent_discussion_directory(timestamp)
        specific_directory = discussion_directory / user_id

        if file_type == "audio":
            file_subdirectory = specific_directory / "audio"
            file_name = f"audio_{formatted_time}.wav"
        elif file_type == "hat":
            file_subdirectory = specific_directory / "metrics"
            file_name = f"hat.json"
        elif file_type == "transcript":
            file_subdirectory = specific_directory / "transcripts"
            file_name = f"transcript_{formatted_time}.txt"
        elif file_type == "hat_status":
            file_subdirectory = specific_directory / file_type
            file_name = f"hat_status_{formatted_time}.png"
        elif file_type == "hat_variation":
            file_subdirectory = specific_directory / file_type
            file_name = f"hat_variation_{formatted_time}.png"
        elif file_type == "summary":
            file_subdirectory = specific_directory / "summaries"
            file_name = f"summary_{formatted_time}.txt"
        elif file_type[:9] == "recommend":
            file_subdirectory = specific_directory / "recommends"
            file_name = f"recommend_{formatted_time}.txt"
        else:
            raise ValueError(f"Invalid file type specified: {file_type}")

        file_subdirectory.mkdir(parents=True, exist_ok=True)
        file_path = file_subdirectory / file_name
        logger.info(f"Generated file path for {file_type}: {file_path}")

        return str(file_path)
    except Exception as e:
        logger.error(f"An error occurred while creating file path for {file_type}: {e}")
        raise


def get_recent_image(user_id: str, image_type: str = "hat_status"):
    try:
        # Find the most recent discussion directory
        all_discussion_dirs = [
            d
            for d in Path(DATA_PATH).iterdir()
            if d.is_dir() and "discussion_" in d.name
        ]
        recent_discussion_directory = all_discussion_dirs[-1]

        # Construct the path for the specific user's graph directory
        graph_directory = os.path.join(recent_discussion_directory, user_id, image_type)

        # Get the list of graph files for the user
        graph_files = glob.glob(os.path.join(graph_directory, "*.png"))

        if not graph_files:
            raise FileNotFoundError("No graph files found for the user.")

        # Find the most recent graph file
        recent_graph_file = max(graph_files, key=os.path.getmtime)

        logger.info(f"Most recent graph file path: {recent_graph_file}")
        return get_encoded_image_from_path(recent_graph_file)
    except Exception as e:
        logger.error(
            f"An error occurred while retrieving the most recent graph status for {user_id}: {e}"
        )
        raise


def get_encoded_image_from_path(image_path: str):
    # Read and encode the image
    with open(image_path, "rb") as image_file:
        encoded_image = base64.b64encode(image_file.read()).decode("utf-8")
    return encoded_image

def get_recent_text(user_id: str, file_type: str = "summary"):
    try:
        # Find the most recent discussion directory
        all_discussion_dirs = [
            d
            for d in Path(DATA_PATH).iterdir()
            if d.is_dir() and "discussion_" in d.name
        ]
        recent_discussion_directory = all_discussion_dirs[-1]

        # Determine the specific directory based on file type
        if file_type == "summary":
            specific_directory = os.path.join(recent_discussion_directory, user_id, "summaries")
        elif file_type[:9] == "recommend":
            specific_directory = os.path.join(recent_discussion_directory, user_id, "recommends")
        else:
            raise ValueError(f"Invalid file type specified: {file_type}")

        file_pattern = os.path.join(specific_directory, f"{file_type}_*.txt")
        file_list = glob.glob(file_pattern)

        if not file_list:
            raise FileNotFoundError(f"No {file_type} files found for the user.")

        recent_file = max(file_list, key=os.path.getmtime)
        logger.info(f"Most recent {file_type} file path: {recent_file}")

        with open(recent_file, "r", encoding='utf-8') as file:
            file_content = file.read()

        return file_content
    except Exception as e:
        logger.error(
            f"An error occurred while retrieving the most recent {file_type} for {user_id}: {e}"
        )
        raise
