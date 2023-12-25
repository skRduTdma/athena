# This python code should be run in server/ directory
# Recommend to run this code in jupyter notebook

from dashboard import *
from discussion_manager import *
from IPython.display import display, Image
import io

window_size = (1800, 720)
font_size = 40
save_path = 'test.png'

class DiscussionManagerFake(DiscussionManager):
    # Change this to the timestamp of the discussion you want to see
    total_timestamp = ['231219_165651', '231219_165706', '231219_165721']

    def __init__(self, discussion_path = 'discussion_231219_1656/5869/'):
        self.file_path = Path(discussion_path)
        self.cur_timestamp = 0

    def get_file_path(self, user_id, timestamp, file_type):
        file_dir = self.file_path / file_type / f'{file_type}_{timestamp}.txt'
        return str(file_dir)

class TextReader(FileReader):
    def __init__(self, file_path):
        super().__init__(file_path)

    def _file_to_dict(self, file) -> dict:
        # read text file, return {'text': text in file}
        text = file.read()
        return {'text': text}
    
#================================================================================================
# Building the dashboard
# Will be replaced with config file or corresponding function call
#================================================================================================

file_readers = [TextReader(None), TextReader(None)]
windows = [
    WindowFactory.build('text').set_font(name = 'JalnanGothic', size = font_size),
    WindowFactory.build('text').set_font(name = 'JalnanGothic', size = font_size),
    WindowFactory.build('image', image_path = 'dashboard/sample_image/sample_image1.png'),
    WindowFactory.build('image', image_path = 'dashboard/sample_image/sample_image2.png')
]

for i in range(2):
    subscribe_with_translation(file_readers[i], windows[i], {'text': 'text'})

dashboard = Dashboard(size = window_size, save_path = save_path)
for i in range(2):
    dashboard.add_file_reader(file_readers[i])
    dashboard.add_window(windows[i], (i, 0), (1, 2))

for i in range(2, 4):
    dashboard.add_window(windows[i], (2, i-2), (1, 1))

#================================================================================================
# Running the dashboard
#================================================================================================

discussion_manager = DiscussionManagerFake()
for timestep in DiscussionManagerFake.total_timestamp:
    file_readers[0].file_path = discussion_manager.get_file_path(0, timestep, 'summary')
    file_readers[1].file_path = discussion_manager.get_file_path(0, timestep, 'transcript')

    # Render the sequential dashboard
    dashboard_image = dashboard.update()

    buffer = io.BytesIO()
    dashboard_image.save(buffer, format="PNG")
    image_bytes = buffer.getvalue()

    # Use IPython's Image class to display the image
    display(Image(image_bytes))