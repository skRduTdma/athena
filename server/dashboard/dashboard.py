from .window_manager import WindowManager
from .window import Window
from .file_reader import FileReader

from .publisher import Publisher
from .subscriber import Subscriber

class Dashboard():
    def __init__(self, size, save_path):
        self.window_manager = WindowManager(size)
        self.file_readers = []
        self.save_path = save_path

    def update(self):
        for cur_file_reader in self.file_readers:
            cur_file_reader.update()
        
        rendered_window = self.window_manager.render()
        if self.save_path is not None:
            rendered_window.save(self.save_path, format="PNG")
        return rendered_window

    def add_window(self, window: Window, relative_position: tuple, relative_size: tuple):
        self.window_manager.add_window(window, relative_position, relative_size)
        
    def add_file_reader(self, file_reader: FileReader):
        self.file_readers.append(file_reader)

    @property
    def windows(self):
        return self.window_manager.windows