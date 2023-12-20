import json
import numpy as np
from template import *
from datetime import datetime
import matplotlib.pyplot as plt

from graph_painter import *

class GraphManager:
    def __init__(self, discussion_manager):
        self.discussion_manager = discussion_manager
        self.painter = Painter() \
            .add_plotter("hat_status", BasicHatStatusPlotter()) \
            .add_plotter("hat_variation", BasicHatVariationPlotter())

    def save_graph(self, metric, uid, timestamp):
        if metric == "hat":
            json_path = get_file_path(uid, timestamp, "hat")
            formatted_timestr = get_formatted_timestr(timestamp)
            hat_dict = ensure_json_file_and_load(json_path)
            self.save_plot("hat_status", uid, timestamp, hat_dict[formatted_timestr])
            self.save_plot("hat_variation", uid, timestamp, hat_dict)
        else:  # contribution, novelty, relevance, workability
            pass
        
    #   Have to be refactored into genearlized function like:
    #   def save_graph(metric, uid, timestamp):
    #       json_path = get_file_path(uid, timestamp, metric)
    #       and so on...

    def save_plot(self, metric, uid, timestep, data):
        self.painter.metric = metric
        fig = self.painter.create_plot(data)
        file_path = get_file_path(uid, timestamp, metric)
        fig.savefig(file_path, **self.painter.get_saving_options())
