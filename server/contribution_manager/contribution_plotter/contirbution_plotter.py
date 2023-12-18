from .ternary_plotter import TernaryPlotter
from .horizontal_plotter import HorizontalPlotter
from matplotlib import pyplot as plt

class ContributionPlotter:
    def __init__(self, colors=['blue', 'red', 'green']):
        self.colors = colors
        self.plotters = {
            'ternary': TernaryPlotter((10,8), colors).plot,
            'horizontal': HorizontalPlotter((10,2), colors).plot
        }

    def plot(self, metrics, mode):
        if mode in self.plotters:
            return self.plotters[mode](metrics)
        else:
            raise ValueError("Invalid plotting mode")

    def plot_stacked_bar(self, scenario):
        # Implementation for stacked bar chart plotter
        pass  # Placeholder

    def plot_line_graph(self, scenario):
        # Implementation for line graph plotter
        pass  # Placeholder

    def plot_heatmap(self, scenario):
        # Customized heatmap plotter
        plt.figure(figsize=(self.window_size[0], self.window_size[0] / 2))  # Longer horizontally, shorter vertically
        heatmap_data = np.array(scenario).T
        heatmap_data = np.flipud(heatmap_data)  # Flip to put Participant A on top
        plt.imshow(heatmap_data, cmap='viridis', aspect='auto')  # Clear color scheme
        plt.xlabel('Time Step')
        plt.ylabel('Participant')
        plt.yticks(range(3), ['Participant A', 'Participant B', 'Participant C'][::-1])
        return plt