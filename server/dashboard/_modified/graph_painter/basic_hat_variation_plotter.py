import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

class BasicHatVariationPlotter:
    def __init__(self):
        # Colors for the dots and areas
        self.colors = {
            "red_white": ("red", "white"),
            "blue_green": ("blue", "green"),
            "black_yellow": ("black", "yellow"),
        }
        self.__saving_options = {
            transparent: True
        }

    def get_saving_options(self):
        return self.__saving_options
    
    @staticmethod
    def _smooth_values(values, window_size=2):
        # Function to apply a simple moving average for smoothing
        smoothed_values = np.convolve(
            values, np.ones(window_size) / window_size, mode="valid"
        )
        smoothed_values = np.append(smoothed_values, smoothed_values[-1])
        return smoothed_values

    @ staticmethod
    def _get_color(value, positive_color, negative_color):
        # Define the color for each value based on its sign
        return positive_color if value >= 0 else negative_color

    def create_plot(self, data):
        # Parse timestamps and sort the data by time
        timestamps = [datetime.strptime(ts, "%y%m%d_%H%M%S") for ts in data.keys()]
        sorted_indices = np.argsort(timestamps)
        sorted_timestamps = np.array(timestamps)[sorted_indices]

        # Calculating differences and smoothing
        red_white_diff = self._smooth_values(
            [data[key][0] - data[key][1] for key in sorted(data.keys())]
        )
        blue_green_diff = self._smooth_values(
            [data[key][2] - data[key][3] for key in sorted(data.keys())]
        )
        black_yellow_diff = self._smooth_values(
            [data[key][4] - data[key][5] for key in sorted(data.keys())]
        )

        # Determine the min and max values for y-axis adjustment
        all_diffs = np.concatenate([red_white_diff, blue_green_diff, black_yellow_diff])
        y_min, y_max = all_diffs.min(), all_diffs.max()
        
        # Adjust margins for clarity
        y_margin = (y_max - y_min) * 0.1
        y_min -= y_margin
        y_max += y_margin

        # Create subplots with a transparent background
        fig, axs = plt.subplots(3, 1, figsize=(5.5, 7), facecolor="none")
        fig.patch.set_alpha(0)

        # Plot each metric
        for ax, diffs, title, (positive_color, negative_color) in zip(
            axs,
            [red_white_diff, blue_green_diff, black_yellow_diff],
            ["Red/White", "Blue/Green", "Black/Yellow"],
            [self.colors["red_white"], self.colors["blue_green"], self.colors["black_yellow"]],
        ):
            dot_colors = [self._get_color(val, positive_color, negative_color) for val in diffs]
            ax.plot(sorted_timestamps, diffs, label=title, color=positive_color, linestyle="-", marker="o", markersize=5)
            ax.scatter(sorted_timestamps, diffs, color=dot_colors, edgecolor="black", zorder=5)
            ax.fill_between(sorted_timestamps, diffs, 0, where=(diffs >= 0), color=positive_color, alpha=0.3, interpolate=True)
            ax.fill_between(sorted_timestamps, diffs, 0, where=(diffs < 0), color=negative_color, alpha=0.3, interpolate=True)
            ax.text(0.5, -0.1, f"{title} Variation Over Time", ha="center", va="top", transform=ax.transAxes, fontsize=14, fontweight="bold")
            ax.set_ylim(y_min, y_max)
            ax.set_facecolor("none")
            ax.get_xaxis().set_ticks([])
            ax.get_yaxis().set_ticks([])
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["bottom"].set_visible(False)
            ax.spines["left"].set_visible(False)

        # fig.suptitle('Temporal Variation of Metric Values', fontsize=16)
        fig.autofmt_xdate()
        fig.tight_layout()
        return fig
