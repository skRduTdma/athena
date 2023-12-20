from matplotlib import pyplot as plt
import os
# Plot saving class
class PlotSaver:
    def __init__(self, save_path):
        self.save_path = save_path

    def save_plot(self, plt, filename):
        full_path = os.path.join(self.save_path, filename)
        plt.savefig(full_path, format='png')