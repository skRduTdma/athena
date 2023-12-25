from dashboard import *
from discussion_manager import *
from IPython.display import display, Image
import io

class TextReader(FileReader):
    def __init__(self, file_path):
        super().__init__(file_path)

    def _file_to_dict(self, file) -> dict:
        # read text file, return {'text': text in file}
        text = file.read()
        return {'text': text}
    
class DashboardBuilder:
    def __init__(self, window_size=(1800, 720), font_size=40):

        self.file_readers = [TextReader(None), TextReader(None)]
        windows = [
            WindowFactory.build('text').set_font(name = 'JalnanGothic', size = font_size),
            WindowFactory.build('text').set_font(name = 'JalnanGothic', size = font_size),
            WindowFactory.build('image', image_path = 'dashboard/sample_image/sample_image1.png'),
            WindowFactory.build('image', image_path = 'dashboard/sample_image/sample_image2.png')
        ]

        for i in range(2):
            subscribe_with_translation(self.file_readers[i], windows[i], {'text': 'text'})

        self.dashboard = Dashboard(size = window_size, save_path = None)
        for i in range(2):
            self.dashboard.add_file_reader(self.file_readers[i])
            self.dashboard.add_window(windows[i], (i, 0), (1, 2))

        for i in range(2, 4):
            self.dashboard.add_window(windows[i], (2, i-2), (1, 1))

    def get_encoded_dashboard(self, uid_directory, formatted_timestr):
        summary_path = uid_directory / 'summary' / f'summary_{formatted_timestr}.txt'
        transcript_path = uid_directory / 'transcript' / f'transcript_{formatted_timestr}.txt'
        self.file_readers[0].file_path = summary_path
        self.file_readers[1].file_path = transcript_path
        
        dashboard_dir = uid_directory / 'dashboard'
        dashboard_image_path = dashboard_dir / f'dashboard_{formatted_timestr}.png'
        dashboard_dir.mkdir(parents=True, exist_ok=True)

        dashboard_image = self.dashboard.update()
        dashboard_image.save(dashboard_image_path, format="PNG")

        # Update dashboard and save image
        dashboard_image = self.dashboard.update()
        dashboard_image.save(dashboard_image_path, format="PNG")

        # Encode and return the dashboard image
        with open(dashboard_image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")