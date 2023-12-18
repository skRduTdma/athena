class GameStatusManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(GameStatusManager, cls).__new__(cls)
            cls.current_hat = "Red"  # Default starting hat color
            cls.current_scenario = "withAthena"  # Default scenario
            cls.hat_order = ["Red", "White", "Green", "Yellow", "Black", "Blue"]
            cls.hat_index = 0
        return cls._instance

    def get_current_status(self):
        return {
            "current_hat": self.current_hat,
            "current_scenario": self.current_scenario,
        }

    def update_hat(self):
        self.hat_index = (self.hat_index + 1) % len(self.hat_order)
        self.current_hat = self.hat_order[self.hat_index]

    def set_scenario(self, scenario):
        self.current_scenario = scenario
