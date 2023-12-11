class Painter():
    def __init__(self):
        self._metric = None
        self.metric_plotter_dict = {
        }

    def add_plotter(self, metric, plotter):
        self.metric_plotter_dict[metric] = plotter
        return self     # allow chaining

    @property
    def metric(self):
        return self._metric
    
    @metric.setter
    def metric(self, metric):
        if metric in self.metric_plotter_dict:
            self._metric = metric
        else:
            raise ValueError(f"Invalid metric: {metric}")

    def create_plot(self, data):
        self._check_current_metric_valid()
        return self.metric_plotter_dict[self.metric].create_plot(data)

    def get_saving_options(self):
        self._check_current_metric_valid()
        return self.metric_plotter_dict[self.metric].get_saving_options()
    
    def _check_current_metric_valid(self):
        assert self.metric is not None, "Metric is not set"
        assert self.metric in self.metric_plotter_dict, f"Invalid metric: {self.metric}"
