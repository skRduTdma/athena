from matplotlib import pyplot as plt
import numpy as np

class HorizontalPlotter:
    def __init__(self, window_size=(10, 6), colors=['blue', 'yellow', 'green'], step_size=10):
        self.window_size = window_size
        self.colors = colors
        self.step_size = step_size

    def plot(self, scenario):
        plt.figure(figsize=self.window_size)
        max_time_step = len(scenario)
        bar_width = self.window_size[0] / max_time_step  # Width of each bar

        # Adjust the y-axis to align bars with labels
        y_positions = np.arange(1, len(self.colors) + 1)

        for t, timestep in enumerate(scenario):
            for p, time in enumerate(timestep):
                if time > 0:
                    plt.barh(y_positions[2 - p], bar_width, left=t * bar_width, color=self.colors[p], edgecolor='white')

        plt.xlabel('Timestep')
        plt.ylabel('')
        plt.yticks(y_positions, ['Participant C', 'Participant B', 'Participant A'])  # Swap positions of A and C

        # Set x-axis ticks based on the step size
        x_ticks = np.arange(0, max_time_step * bar_width, self.step_size * bar_width)
        x_tick_labels = [str(int(tick / bar_width)) for tick in x_ticks]  # Convert tick positions back to timestep labels
        plt.xticks(x_ticks, x_tick_labels)

        plt.tight_layout()  # Remove unnecessary gaps

        return plt

if __name__ == '__main__':
    # Example usage
    horizontal_plotter = HorizontalPlotter(window_size=(10, 3))  # Adjusted window size for demonstration
    plt_horizontal = horizontal_plotter.plot(scenario1)
    plt_horizontal.show()
