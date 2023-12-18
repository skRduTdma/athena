import json
import numpy as np
from template import *
from datetime import datetime
import matplotlib.pyplot as plt
from utils import get_file_path, get_formatted_timestr, ensure_json_file_and_load


class GraphManager:
    def __init__(self, uid_list):
        self.uid_list = uid_list

    def save_recommend(self, uid, response, timestamp, color):
        json_path = get_file_path(uid, timestamp, "recommendation_"+color)
        recom_dict = ensure_json_file_and_load(json_path)
        for i,res in enumerate(response):
            recom_dict[i] = res
        with open(json_path, "w") as file:
            json.dump(recom_dict, file)

    def save_summary(self, uid, response, timestamp):
        file_path = get_file_path(uid, timestamp, "summary")
        with open(file_path, "w", encoding="utf=8") as file:
            file.write(response)

    def save_metric(self, metric, uid, response, timestamp):
        if metric == "hat":
            json_path = get_file_path(uid, timestamp, "hat")
            formatted_timestr = get_formatted_timestr(timestamp)
            hat_dict = ensure_json_file_and_load(json_path)
            hat_dict[formatted_timestr] = list(map(int, response.split()))
            with open(json_path, "w") as file:
                json.dump(hat_dict, file)
        elif metric == "contribution":
            pass

        else:  # novelty, relevance, workability
            pass

    def save_graph(self, metric, uid, timestamp):
        if metric == "hat":
            json_path = get_file_path(uid, timestamp, "hat")
            formatted_timestr = get_formatted_timestr(timestamp)
            hat_dict = ensure_json_file_and_load(json_path)
            v = hat_dict[formatted_timestr]
            self.save_hat_status(v, uid, timestamp)
            self.save_hat_variations(hat_dict, uid, timestamp)

        elif metric == "contribution":
            pass

        else:  # novelty, relevance, workability
            pass

    def save_hat_status(self, v, uid, timestamp):
        # Define pairs and colors for the bars
        pairs = ["red/white", "blue/green", "black/yellow"]
        new_colors = [
            ["#e6194B", "#dddddd"],
            ["#4363d8", "#3cb44b"],
            ["#000000", "#ffe119"],
        ]
        edge_color = "#000000"  # Black edge color for bars for better visibility

        # Create the figure with transparent background and arrange the axes horizontally
        fig, axs = plt.subplots(3, 1, figsize=(9, 6), facecolor="none")
        fig.subplots_adjust(hspace=0.15)  # Add space between plots
        fig.patch.set_alpha(0)

        # Extracting values for each pair
        values = [[v[0], v[1]], [v[2], v[3]], [v[4], v[5]]]

        # Plotting each pair of bars with their respective colors and labels
        bar_width = 0.55  # Full width of the bars for better visibility
        for i, (pair, value, color) in enumerate(zip(pairs, values, new_colors)):
            axs[i].barh(
                pair,
                value[0],
                color=color[0],
                edgecolor=edge_color,
                linewidth=0.5,
                height=bar_width,
            )
            axs[i].barh(
                pair,
                value[1],
                left=value[0],
                color=color[1],
                edgecolor=edge_color,
                linewidth=0.5,
                height=bar_width,
            )
            axs[i].set_title(
                pair,
                fontdict={"fontsize": 14, "fontweight": "bold"},
                position=(0.5, 1.1),
            )
            axs[i].get_xaxis().set_ticks([])  # Remove x-ticks
            axs[i].get_yaxis().set_ticks([])  # Remove y-ticks
            axs[i].set_ylim(-0.5, 0.5)  # Adjust y-axis limits to make the bars wider
            axs[i].patch.set_alpha(
                0
            )  # Set individual subplot background to transparent
            axs[i].spines["top"].set_visible(False)
            axs[i].spines["right"].set_visible(False)
            axs[i].spines["bottom"].set_visible(False)
            axs[i].spines["left"].set_visible(False)
            axs[i].get_yaxis().set_visible(False)

        # Set the overall title with increased spacing to account for the repositioned subplots
        plt.suptitle(
            "Six Hats Results", y=1, fontsize=18, color="black", fontweight="bold"
        )

        file_path = get_file_path(uid, timestamp, "hat_status")
        plt.savefig(file_path, bbox_inches="tight", pad_inches=0.1, transparent=True)

    def save_hat_variations(self, data, uid, timestamp):
        # Function to apply a simple moving average for smoothing
        def smooth_values(values, window_size=2):
            smoothed_values = np.convolve(
                values, np.ones(window_size) / window_size, mode="valid"
            )
            smoothed_values = np.append(smoothed_values, smoothed_values[-1])
            return smoothed_values

        # Parse timestamps and sort the data by time
        timestamps = [datetime.strptime(ts, "%y%m%d_%H%M%S") for ts in data.keys()]
        sorted_indices = np.argsort(timestamps)
        sorted_timestamps = np.array(timestamps)[sorted_indices]

        # Calculating differences and smoothing
        red_white_diff = smooth_values(
            [data[key][0] - data[key][1] for key in sorted(data.keys())]
        )
        blue_green_diff = smooth_values(
            [data[key][2] - data[key][3] for key in sorted(data.keys())]
        )
        black_yellow_diff = smooth_values(
            [data[key][4] - data[key][5] for key in sorted(data.keys())]
        )

        # Determine the min and max values for y-axis adjustment
        all_diffs = np.concatenate([red_white_diff, blue_green_diff, black_yellow_diff])
        y_min, y_max = all_diffs.min(), all_diffs.max()

        # Adjust margins for clarity
        y_margin = (y_max - y_min) * 0.1
        y_min -= y_margin
        y_max += y_margin

        # Define the color for each value based on its sign
        def get_color(value, positive_color, negative_color):
            return positive_color if value >= 0 else negative_color

        # Create subplots with a transparent background
        fig, axs = plt.subplots(3, 1, figsize=(5.5, 7), facecolor="none")
        fig.patch.set_alpha(0)

        # Colors for the dots and areas
        colors = {
            "red_white": ("red", "white"),
            "blue_green": ("blue", "green"),
            "black_yellow": ("black", "yellow"),
        }

        # Plot each metric
        for ax, diffs, title, (positive_color, negative_color) in zip(
            axs,
            [red_white_diff, blue_green_diff, black_yellow_diff],
            ["Red/White", "Blue/Green", "Black/Yellow"],
            [colors["red_white"], colors["blue_green"], colors["black_yellow"]],
        ):
            dot_colors = [
                get_color(val, positive_color, negative_color) for val in diffs
            ]
            ax.plot(
                sorted_timestamps,
                diffs,
                label=title,
                color=positive_color,
                linestyle="-",
                marker="o",
                markersize=5,
            )
            ax.scatter(
                sorted_timestamps, diffs, color=dot_colors, edgecolor="black", zorder=5
            )
            ax.fill_between(
                sorted_timestamps,
                diffs,
                0,
                where=(diffs >= 0),
                color=positive_color,
                alpha=0.3,
                interpolate=True,
            )
            ax.fill_between(
                sorted_timestamps,
                diffs,
                0,
                where=(diffs < 0),
                color=negative_color,
                alpha=0.3,
                interpolate=True,
            )

            # Add title text at the bottom of each subplot
            ax.text(
                0.5,
                -0.1,
                f"{title} Variation Over Time",
                ha="center",
                va="top",
                transform=ax.transAxes,
                fontsize=14,
                fontweight="bold",
            )
            ax.set_ylim(y_min, y_max)  # Adjusted y-axis limits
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

        file_path = get_file_path(uid, timestamp, "hat_variation")
        plt.savefig(file_path, transparent=True)
