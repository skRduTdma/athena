from abc import ABC, abstractmethod
from ..publisher import Publisher
import os

class FileReader(ABC, Publisher):
    def __init__(self, file_path):
        super().__init__()
        self.file_path = file_path

    def read_file(self):
        # Check if file exists
        if not os.path.isfile(self.file_path):
            raise FileNotFoundError("File {} does not exist".format(self.file_path))
        
        # Read data from path
        with open(self.file_path, "r", encoding="utf-8") as file:
            data = self._file_to_dict(file)
        
        return data

    @abstractmethod
    def _file_to_dict(self, file) -> dict:
        """
        Abstract method to read data from a file.
        Should be implemented by subclasses for specific file formats.
        """
        pass

    def update(self):
        data_to_publish = self.read_file()
        for key, data_to_publish in data_to_publish.items():
            self.publish(key, data_to_publish)