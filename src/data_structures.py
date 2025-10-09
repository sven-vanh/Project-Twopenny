# Import dependencies
import random

# Structure for a single course to be bid on
class Course:
    """Represents a single elective course."""
    def __init__(self, name, spots):
        self.name = name
        self.spots = spots
        self.initial_spots = spots
        self.bids = []  # List of Bid objects for the current round
        self.winners = []  # List of Student objects who won a spot
        self.clearing_price = 0
        self.final_clearing_prices = []  # List to track clearing prices from all rounds

    def add_bid(self, bid):
        """Adds a student's bid to the course for this round."""
        self.bids.append(bid)

    def reset_for_next_round(self):
        """Clears bids for the next round and updates available spots."""
        self.spots -= len(self.winners)
        # Store the clearing price from this round before resetting
        if self.clearing_price > 0:
            self.final_clearing_prices.append(self.clearing_price)
        self.bids = []
        self.clearing_price = 0
        # Winners list is maintained to show final enrollment

    def __repr__(self):
        return f"Course({self.name}, Spots: {self.spots})"


# Structure for a student bidder (both player and AI)
class Student:
    """Represents a student bidder in the simulation."""
    def __init__(self, student_id, strategy_func, points=7000):
        self.student_id = student_id
        self.points = points
        self.initial_points = points
        self.strategy = strategy_func
        self.valuations = {}  # Dict: {course_name: value}
        self.courses_won = [] # List of Course objects won

    def assign_valuations(self, courses, historic_data):
        """
        Assigns private valuations to a student for all available courses.
        Total valuations are constrained to not exceed the student's budget (7000 points).
        
        Args:
            courses: List of Course objects available for bidding
            historic_data: Dict or list containing course names and their historic clearing prices
        """
        # Create a mapping of course names to historic clearing prices
        if isinstance(historic_data, dict):
            price_map = historic_data
        else:
            # Assume historic_data is a list of tuples (course_name, price) or similar structure
            price_map = {course_name: price for course_name, price in historic_data}
        
        # Separate courses into high-value (popular) and low-value based on historic prices
        course_prices = []
        for course in courses:
            historic_data_entry = price_map.get(course.name, 1000)  # Default price if not in historic data
            # Extract the price from the historic data (handle both dict and numeric formats)
            if isinstance(historic_data_entry, dict):
                # If it's a dict with R1_Price and R2_Price, use R1_Price (first round price)
                historic_price = historic_data_entry.get("R1_Price", 1000)
            else:
                historic_price = historic_data_entry
            course_prices.append((course.name, historic_price))
        
        # Sort by price to identify high-value vs low-value courses
        course_prices.sort(key=lambda x: x[1], reverse=True)
        
        # Split into high-value (top 75% most expensive) and low-value courses
        total_courses = len(course_prices)
        high_value_count = int(total_courses * 0.75)  # Top 75% of courses by price
        high_value_courses = course_prices[:high_value_count]
        low_value_courses = course_prices[high_value_count:]
        
        # Determine how many courses this student will have valuations for (7-12 courses)
        # This ensures students have backup courses for Round 2 if they win courses in Round 1
        num_courses_to_value = random.randint(7, min(12, total_courses))
        
        # Select 3-6 high-value courses and fill remainder with low-value courses
        num_high_value = random.randint(3, min(6, len(high_value_courses), num_courses_to_value))
        num_low_value = num_courses_to_value - num_high_value
        
        # Randomly select the specific courses
        selected_high_value = random.sample(high_value_courses, num_high_value) if high_value_courses else []
        selected_low_value = random.sample(low_value_courses, min(num_low_value, len(low_value_courses))) if low_value_courses else []
        
        # Generate valuations for selected courses
        self.valuations = {}
        total_valuation = 0
        
        # Generate initial valuations based on historic prices with normal distribution
        for course_name, historic_price in selected_high_value + selected_low_value:
            # Normal distribution around historic price with std dev of 750
            valuation = max(1, int(random.normalvariate(historic_price, 750)))
            self.valuations[course_name] = valuation
            total_valuation += valuation
        
        # Scale down valuations if they exceed budget (7000 points)
        max_budget = min(self.points, 7000)
        if total_valuation > max_budget:
            scaling_factor = max_budget / total_valuation
            for course_name in self.valuations:
                self.valuations[course_name] = max(1, int(self.valuations[course_name] * scaling_factor))
        


    def assign_custom_valuations(self, custom_valuations):
        """
        Assigns custom valuations provided as a dictionary.
        custom_valuations: dict of {course_name: value}
        Total valuations are constrained to not exceed 7000 points.
        """
        total_custom = sum(custom_valuations.values())
        max_budget = min(self.points, 7000)  # Cap at 7000 regardless of student's points
        
        if total_custom > max_budget:
            # Normalize all valuations to fit within budget  
            scaling_factor = max_budget / total_custom
            self.valuations = {}
            for course_name, valuation in custom_valuations.items():
                self.valuations[course_name] = max(1, int(valuation * scaling_factor))
            print(f"Warning: Student {self.student_id} custom valuations ({total_custom}) exceeded budget ({max_budget}). Scaled down by factor {scaling_factor:.3f}")
        else:
            self.valuations = custom_valuations

    def get_bids(self, available_courses, historical_data):
        """
        Calls the assigned bidding strategy to get the bids for the current round.
        The strategy function will return a list of Bid objects.
        """
        return self.strategy(self, available_courses, historical_data)

    def __repr__(self):
        return f"Student({self.student_id}, Points: {self.points}, Courses Won: {len(self.courses_won)})"


# Structure for a bid made by a `Student`
class Bid:
    """Represents a bid made by a student for a course."""
    def __init__(self, student_id, course_name, amount):
        self.student_id = student_id
        self.course_name = course_name
        self.amount = amount

    def __repr__(self):
        return f"Bid(Student: {self.student_id}, Course: {self.course_name}, Amount: {self.amount})"
