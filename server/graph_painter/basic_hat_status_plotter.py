import matplotlib.pyplot as plt

class BasicHatStatusPlotter:
    def __init__(self):
        # Define pairs and colors for the bars
        self.pairs = ["red/white", "blue/green", "black/yellow"]
        self.new_colors = [
            ["#e6194B", "#dddddd"],
            ["#4363d8", "#3cb44b"],
            ["#000000", "#ffe119"],
        ]
        self.edge_color = "#000000"  # Black edge color for bars for better visibility
        self.bar_width = 0.55  # Full width of the bars for better visibility
        
        self.__saving_options = {
            'bbox_inches': 'tight',
            'pad_inches': 0.1,
            'transparent': True
            }

    def get_saving_options(self):
        return self.__saving_options
    
    def create_plot(self, data):
        # Extracting values for each pair
        values = [[data[0], data[1]], [data[2], data[3]], [data[4], data[5]]]

        # Create the figure with transparent background and arrange the axes horizontally
        fig, axs = plt.subplots(3, 1, figsize=(9, 6), facecolor="none")
        fig.subplots_adjust(hspace=0.15)  # Add space between plots
        fig.patch.set_alpha(0)

        # Plotting each pair of bars with their respective colors and labels
        for i, (pair, value, color) in enumerate(zip(self.pairs, values, self.new_colors)):
            axs[i].barh(
                pair,
                value[0],
                color=color[0],
                edgecolor=self.edge_color,
                linewidth=0.5,
                height=self.bar_width,
            )
            axs[i].barh(
                pair,
                value[1],
                left=value[0],
                color=color[1],
                edgecolor=self.edge_color,
                linewidth=0.5,
                height=self.bar_width,
            )
            axs[i].set_title(
                pair,
                fontdict={"fontsize": 14, "fontweight": "bold"},
                position=(0.5, 1.1),
            )
            axs[i].get_xaxis().set_ticks([])  # Remove x-ticks
            axs[i].get_yaxis().set_ticks([])  # Remove y-ticks
            axs[i].set_ylim(-0.5, 0.5)  # Adjust y-axis limits to make the bars wider
            axs[i].patch.set_alpha(0)  # Set individual subplot background to transparent
            axs[i].spines["top"].set_visible(False)
            axs[i].spines["right"].set_visible(False)
            axs[i].spines["bottom"].set_visible(False)
            axs[i].spines["left"].set_visible(False)
            axs[i].get_yaxis().set_visible(False)

        # Set the overall title with increased spacing to account for the repositioned subplots
        plt.suptitle(
            "Six Hats Results", y=1, fontsize=18, color="black", fontweight="bold"
        )

        return fig