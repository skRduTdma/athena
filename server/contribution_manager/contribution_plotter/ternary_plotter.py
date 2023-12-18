from matplotlib import pyplot as plt
import numpy as np

class TernaryPlotter:
    def __init__(self, window_size=(8, 7), colors=['blue', 'yellow', 'green']):
        self.window_size = window_size
        self.colors = colors

    def plot(self, metric):
        plt.figure(figsize=self.window_size)
        corners = np.array([[0, 0], [1, 0], [0.5, np.sqrt(3) / 2]])  # Corners of the triangle ABC

        # Function to convert metrics to 2D coordinates for point P
        def metric_to_coordinates(metrics):
            x = metrics[0] * corners[0, 0] + metrics[1] * corners[1, 0] + metrics[2] * corners[2, 0]
            y = metrics[0] * corners[0, 1] + metrics[1] * corners[1, 1] + metrics[2] * corners[2, 1]
            return x, y

        # Function to fill sub-triangles formed with point P
        def fill_sub_triangles(point):
            x, y = point
            # Sub-triangle PBC
            plt.fill([x, corners[1, 0], corners[2, 0]], [y, corners[1, 1], corners[2, 1]], self.colors[0], alpha=0.3)
            # Sub-triangle PAC
            plt.fill([x, corners[0, 0], corners[2, 0]], [y, corners[0, 1], corners[2, 1]], self.colors[1], alpha=0.3)
            # Sub-triangle PAB
            plt.fill([x, corners[0, 0], corners[1, 0]], [y, corners[0, 1], corners[1, 1]], self.colors[2], alpha=0.3)

        # Plot the triangle ABC
        for i, corner in enumerate(corners):
            plt.plot([corner[0], corners[(i + 1) % 3][0]], [corner[1], corners[(i + 1) % 3][1]], 'k-')

        point = metric_to_coordinates(metric)
        fill_sub_triangles(point)

        plt.xlim(-0.1, 1.1)
        plt.ylim(-0.1, 1.1)
        plt.axis('off')
        return plt
