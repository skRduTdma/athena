class ContributionHandler:
    def __init__(self, num_participants = 3, default_value = 10, initial_state=None):
        self.num_participants = num_participants
        self.state = []
        self.metrics = []

        default_state = [default_value for _ in range(num_participants)]
        self.append_state(default_state)
        # Initialize with the provided initial state
        if initial_state is not None:
            for state in initial_state:
                self.append_state(state)

    def append_state(self, talking_times):
        if len(talking_times) != self.num_participants:
            raise ValueError("Talking times vector size must match the number of participants")
        # Normalize talking times to be in the range [0, 1]
        talking_time = [max(0, time) for time in talking_times]
        # Append the normalized times to the state and update metrics
        if len(self.state) == 0:
            accumulated_time = [0 for _ in range(self.num_participants)]
        else:
            accumulated_time = self.state[-1]
        for i in range(self.num_participants):
            accumulated_time[i] += talking_time[i]

        self.state.append(accumulated_time)

        self.append_metric()

    def append_metric(self):
        while len(self.metrics) < len(self.state):
            current_timestep = len(self.metrics)
            current_state = self.state[current_timestep]
            current_metric = [time / sum(current_state) for time in current_state]
            self.metrics.append(current_metric)

    def get_state(self, timestep):
        return self.state[timestep]
    
    def get_states(self):
        return self.state

    def get_metrics(self):
        return self.metrics

    def get_metric(self, timestep):
        return self.metrics[timestep]

if __name__ == "__main__":
    # Example usage
    handler = ContributionHandler(3)
    handler.append_state([10, 10, 10])  # Scenario 1
    handler.append_state([20, 20, 0])   # Scenario 2
    handler.append_state([0, 0, 30])    # Scenario 3

    handler.get_metrics()
