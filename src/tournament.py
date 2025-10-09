import pandas as pd
import random
from src.data_structures import Student
from src.auction import Simulation


class Tournament:
    """Runs multiple simulations to compare strategies."""
    def __init__(self, courses, historical_prices, strategy_pool, num_simulations=100, num_opponents=50):
        """
        Initialize tournament.
        
        Args:
            courses: List of Course objects to use in simulations
            historical_prices: Dict of historical price data
            strategy_pool: Dict mapping strategy names to strategy functions
            num_simulations: Number of simulations to run per matchup
            num_opponents: Number of AI opponents in each simulation
        """
        self.courses = courses
        self.historical_prices = historical_prices
        self.strategy_pool = strategy_pool
        self.num_simulations = num_simulations
        self.num_opponents = num_opponents
        self.results = []

    def _create_students(self, strategy1_name, strategy2_name, split_ratio=0.5):
        """
        Create a population of students with two strategies.
        
        Args:
            strategy1_name: Name of first strategy
            strategy2_name: Name of second strategy
            split_ratio: Proportion of students using strategy1 (default 0.5 for even split)
        
        Returns:
            List of Student objects
        """
        students = []
        num_strategy1 = int(self.num_opponents * split_ratio)
        num_strategy2 = self.num_opponents - num_strategy1
        
        strategy1_func = self.strategy_pool[strategy1_name]
        strategy2_func = self.strategy_pool[strategy2_name]
        
        # Create students with strategy 1
        for i in range(num_strategy1):
            student = Student(
                student_id=f"{strategy1_name}_{i}",
                strategy_func=strategy1_func,
                points=7000
            )
            student.assign_valuations(self.courses, self.historical_prices)
            students.append(student)
        
        # Create students with strategy 2
        for i in range(num_strategy2):
            student = Student(
                student_id=f"{strategy2_name}_{i}",
                strategy_func=strategy2_func,
                points=7000
            )
            student.assign_valuations(self.courses, self.historical_prices)
            students.append(student)
        
        return students

    def _run_single_simulation(self, students):
        """
        Run a single auction simulation with given students.
        
        Args:
            students: List of Student objects
        
        Returns:
            Dict containing simulation results for each student
        """
        # Create fresh Course objects to avoid state contamination between simulations
        # We can't use deepcopy because of circular references (Student.courses_won <-> Course.winners)
        from src.data_structures import Course
        sim_courses = [Course(name=course.name, spots=course.initial_spots) for course in self.courses]
        
        # Create and run simulation
        sim = Simulation(students, sim_courses, self.historical_prices)
        sim.run_auction_round(round_number=1)
        sim.run_auction_round(round_number=2)
        
        # Extract results
        results = []
        for student in students:
            total_valuation = sum(student.valuations.get(c.name, 0) for c in student.courses_won)
            results.append({
                'student_id': student.student_id,
                'strategy': student.student_id.rsplit('_', 1)[0],  # Extract strategy name
                'points_remaining': student.points,
                'courses_won': len(student.courses_won),
                'total_valuation': total_valuation,
                'utility': total_valuation  # Can adjust utility calculation if needed
            })
        
        return results

    def run_head_to_head(self, strategy1_name, strategy2_name):
        """
        Pits two strategies against each other in multiple simulations.
        
        Args:
            strategy1_name: Name of first strategy
            strategy2_name: Name of second strategy
        
        Returns:
            DataFrame with detailed results for each simulation
        """
        print(f"\n=== Head-to-Head: {strategy1_name} vs {strategy2_name} ===")
        print(f"Running {self.num_simulations} simulations...")
        
        all_results = []
        
        for sim_num in range(self.num_simulations):
            # Create students for this simulation
            students = self._create_students(strategy1_name, strategy2_name, split_ratio=0.5)
            
            # Run simulation
            sim_results = self._run_single_simulation(students)
            
            # Add simulation number to results
            for result in sim_results:
                result['simulation'] = sim_num
                all_results.append(result)
        
        # Convert to DataFrame
        df = pd.DataFrame(all_results)
        
        # Print summary
        print("\n--- Summary ---")
        summary = df.groupby('strategy').agg({
            'utility': ['mean', 'std'],
            'courses_won': ['mean', 'std'],
            'points_remaining': ['mean', 'std']
        }).round(2)
        print(summary)
        
        return df

    def run_round_robin(self, user_strategy_name):
        """
        Tests a user's strategy against a diverse pool of AI strategies in round-robin format.
        
        Each simulation includes one user student competing against opponents using
        randomly assigned strategies from the pool.
        
        Args:
            user_strategy_name: Name of the strategy to test
        
        Returns:
            DataFrame with detailed results for each simulation
        """
        print(f"\n=== Round Robin: Testing '{user_strategy_name}' ===")
        print(f"Running {self.num_simulations} simulations against mixed opponents...")
        
        all_results = []
        user_strategy_func = self.strategy_pool[user_strategy_name]
        
        # Get list of opponent strategies (all strategies except the user's)
        opponent_strategies = [name for name in self.strategy_pool.keys() if name != user_strategy_name]
        
        for sim_num in range(self.num_simulations):
            students = []
            
            # Create the user student
            user_student = Student(
                student_id=f"USER_{sim_num}",
                strategy_func=user_strategy_func,
                points=7000
            )
            user_student.assign_valuations(self.courses, self.historical_prices)
            students.append(user_student)
            
            # Create opponent students with randomly assigned strategies
            for i in range(self.num_opponents):
                opponent_strategy_name = random.choice(opponent_strategies)
                opponent_strategy_func = self.strategy_pool[opponent_strategy_name]
                
                opponent = Student(
                    student_id=f"{opponent_strategy_name}_{i}",
                    strategy_func=opponent_strategy_func,
                    points=7000
                )
                opponent.assign_valuations(self.courses, self.historical_prices)
                students.append(opponent)
            
            # Run simulation
            sim_results = self._run_single_simulation(students)
            
            # Mark user results and add simulation number
            for result in sim_results:
                result['simulation'] = sim_num
                result['is_user'] = result['student_id'].startswith('USER_')
                all_results.append(result)
        
        # Convert to DataFrame
        df = pd.DataFrame(all_results)
        
        # Print summary
        print("\n--- User Strategy Performance ---")
        user_results = df[df['is_user']]
        print(f"Average Utility: {user_results['utility'].mean():.2f} ± {user_results['utility'].std():.2f}")
        print(f"Average Courses Won: {user_results['courses_won'].mean():.2f} ± {user_results['courses_won'].std():.2f}")
        print(f"Average Points Remaining: {user_results['points_remaining'].mean():.2f} ± {user_results['points_remaining'].std():.2f}")
        
        print("\n--- Opponent Strategy Performance (Aggregated) ---")
        opponent_results = df[~df['is_user']]
        opponent_summary = opponent_results.groupby('strategy').agg({
            'utility': ['mean', 'std', 'count'],
            'courses_won': 'mean',
            'points_remaining': 'mean'
        }).round(2)
        print(opponent_summary)
        
        return df