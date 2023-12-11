import abc
import matplotlib.pyplot as plt

class Plotter(abc.ABC):
    def get_saving_option(self):
        return {}

    @abc.abstractmethod
    def create_plot(self, data):
        pass