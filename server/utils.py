import logging
from datetime import datetime
from pathlib import Path

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)

DATA_PATH = "./discussion_data"
discussion_INTERVAL = 15 * 60  # 15 minutes in seconds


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
    new_dir_timestamp_str = datetime.fromtimestamp(current_timestamp).strftime(
        "%y%m%d_%H%M"
    )
    new_discussion_dir = Path(DATA_PATH) / f"discussion_{new_dir_timestamp_str}"
    new_discussion_dir.mkdir(parents=True, exist_ok=True)
    return new_discussion_dir


def get_file_path(user_id: str, timestamp: int, file_type: str = "audio") -> str:
    try:
        formatted_time = datetime.fromtimestamp(timestamp).strftime("%y%m%d_%H%M%S")
        discussion_directory = get_recent_discussion_directory(timestamp)
        specific_directory = discussion_directory / user_id

        if file_type == "audio":
            file_subdirectory = specific_directory / "audio"
            file_name = f"audio_{formatted_time}.wav"
        elif file_type == "tracking":
            file_subdirectory = specific_directory / "trackings"
            file_name = f"tracking_{formatted_time}.json"
        elif file_type == "transcript":
            file_subdirectory = specific_directory / "transcripts"
            file_name = f"transcript_{formatted_time}.txt"
        elif file_type == "graph":
            file_subdirectory = specific_directory / "graphs"
            file_name = f"graph_{formatted_time}.png"
        else:
            raise ValueError(f"Invalid file type specified: {file_type}")

        file_subdirectory.mkdir(parents=True, exist_ok=True)
        file_path = file_subdirectory / file_name
        logger.info(f"Generated file path for {file_type}: {file_path}")

        return str(file_path)
    except Exception as e:
        logger.error(f"An error occurred while creating file path for {file_type}: {e}")
        raise
