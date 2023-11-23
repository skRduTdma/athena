import json
import numpy as np
from template import *
import matplotlib.pyplot as plt
from utils import get_file_path, get_formatted_timestr, ensure_json_file_and_load


class GraphManager:
    def __init__(self, uid_list):
        self.uid_list = uid_list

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
            self.save_hat_graph(v, uid, timestamp)

        elif metric == "contribution":
            pass

        else:  # novelty, relevance, workability
            pass

    def save_hat_graph(self, v, uid, timestamp):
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

        file_path = get_file_path(uid, timestamp, "graph")
        plt.savefig(file_path, bbox_inches="tight", pad_inches=0.1, transparent=True)
