import re
from pathlib import Path
from datetime import datetime, timedelta

DATA_PATH = "./discussion_data"
TIMEOUT = timedelta(seconds=10)  # Define the timeout duration


class FrontendUtils:
    def list_discussions(self):
        base_path = Path(DATA_PATH)
        return [
            d.name
            for d in base_path.iterdir()
            if d.is_dir() and d.name.startswith("discussion_")
        ]

    def check_connectivity(self, last_active, target_discussion=None):
        current_time = datetime.now()
        base_path = Path(DATA_PATH)
        statuses = {}

        if not target_discussion:
            target_discussion = self.list_discussions()[-1]

        for discussion_dir in base_path.iterdir():
            if discussion_dir.is_dir() and discussion_dir.name.startswith(
                "discussion_"
            ):
                if target_discussion and not target_discussion in discussion_dir.name:
                    continue

                for user_dir in discussion_dir.iterdir():
                    user_id = user_dir.name
                    if user_id in last_active:
                        last_time = last_active[user_id]
                        statuses[user_id] = (current_time - last_time) < TIMEOUT

        return statuses

    def get_transcriptions(self, target_discussion=None, user_id=None):
        transcript_data = []
        base_path = Path(DATA_PATH)

        if not target_discussion:
            target_discussion = self.list_discussions()[-1]

        for discussion_dir in base_path.iterdir():
            if discussion_dir.is_dir() and discussion_dir.name.startswith(
                "discussion_"
            ):
                if target_discussion and not target_discussion in discussion_dir.name:
                    continue

                for user_dir in discussion_dir.iterdir():
                    if user_id and user_id != user_dir.name:
                        continue

                    transcript_dir = user_dir / "transcripts"
                    if transcript_dir.exists():
                        for transcript_file in transcript_dir.glob("*.txt"):
                            with open(transcript_file, "r", encoding="utf-8") as file:
                                transcript_content = file.read()
                                time_part = re.search(
                                    r"(\d+_\d+)\.txt$", transcript_file.name
                                ).group(1)
                                transcript_data.append(
                                    {
                                        "user_id": user_dir.name,
                                        "transcript": transcript_content,
                                        "time": time_part,
                                    }
                                )

        return transcript_data
