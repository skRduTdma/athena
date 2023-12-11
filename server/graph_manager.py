import json
import numpy as np
from template import *
from datetime import datetime
import matplotlib.pyplot as plt
from utils import get_file_path, get_formatted_timestr, ensure_json_file_and_load

from graph_painter import *

class GraphManager:
    def __init__(self, uid_list):   # 네글자 스트링, 숫자
        self.uid_list = uid_list
        self.painter = Painter().
            add_plotter("hat_status", BasicHatStatusPlotter()).
            add_plotter("hat_variation", BasicHatVariationPlotter())
        self.hat_status_plotter = BasicHatStatusPlotter()
        self.hat_variation_plotter = BasicHatVariationPlotter()

    def save_recommend(self, uid, response, timestamp, color):
        file_path = get_file_path(uid, timestamp, "recommendation_"+color)
        with open(file_path, "w", encoding="utf=8") as file:
            file.write(response)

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
        else:  # contribution, novelty, relevance, workability
            pass

    def save_graph(self, metric, uid, timestamp):
        if metric == "hat":
            json_path = get_file_path(uid, timestamp, "hat")
            formatted_timestr = get_formatted_timestr(timestamp)
            hat_dict = ensure_json_file_and_load(json_path)
            self.save_hat_status(hat_dict[formatted_timestr], uid, timestamp)
            self.save_hat_variations(hat_dict, uid, timestamp)

        else:  # contribution, novelty, relevance, workability
            pass

    def save_plot(self, metric, uid, timestep, data):
        self.painter.metric = metric
        fig = self.painter.create_plot(data)
        file_path = get_file_path(uid, timestamp, metric)
        fig.savefig(file_path, **self.painter.get_saving_options())

    '''
    def save_hat_status(self, data, uid, timestamp):
        fig = self.hat_status_plotter.create_plot(data)
        file_path = get_file_path(uid, timestamp, "hat_status")
        fig.savefig(file_path, **self.hat_status_plotter.get_saving_options())

    
    def save_hat_variations(self, data, uid, timestamp):
        fig = self.hat_variation_plotter.create_plot(data)
        file_path = get_file_path(uid, timestamp, "hat_variation")
        fig.savefig(file_path, **self.hat_variation_plotter.get_saving_options())
    '''
