class Tournament:
    """Runs multiple simulations to compare strategies."""
    def __init__(self, strategy_pool, num_simulations=100):
        self.strategy_pool = strategy_pool # e.g., {'value_bidder': ai_value_bidding_strategy, ...}
        self.num_simulations = num_simulations
        self.results = []

    def run_head_to_head(self, strategy1_name, strategy2_name):
        """Pits two strategies against each other."""
        # Setup simulation with a population of students, half using strategy1, half using strategy2
        # Run the simulation many times
        # Aggregate and report which strategy performed better on average
        pass

    def run_round_robin(self, user_strategy_name):
        """Tests a user's strategy against a diverse pool of AI strategies."""
        # For each simulation:
        #   - Create one 'user' student with the strategy to test.
        #   - Create a pool of AI opponents, each with a randomly assigned strategy from the pool.
        #   - Run the simulation.
        #   - Store the results (e.g., utility score based on valuations of courses won).
        # Report the average performance of the user's strategy.
        pass