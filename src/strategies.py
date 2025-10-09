# Import dependencies
import math
import random
import logging

from src.data_structures import Bid

# Define a series of bidding strategies available to users and AI opponents
# Each strategy is a function (`callable`) that takes as arguments:
# - student: the Student object representing the bidder (contains valuations, won bids, etc...)
# - available_courses: list of Course objects available to bid on this round
# - historical_data: dict of historical prices from previous rounds (if any)


# Define a random bidding strategy (for baseline AI performance)
def random_bid(student, available_courses, historical_data):
    """Bids a random amount up to a certain limit on a random number of courses."""
    # Initialize parameters
    bids = []
    points_to_spend = student.points
    
    # Check if no courses are available
    if not available_courses:
        logging.warning(f"Student {student.student_id}: No courses available for bidding")
        return []
    
    # Check if student already has their target number of courses (7 is max)
    if len(student.courses_won) >= 7:
        logging.warning(f"Student {student.student_id}: Already has target number of courses ({len(student.courses_won)})")
        return []
    
    # Calculate desired number of courses to bid on
    min_courses = max(0, 4 - len(student.courses_won))  # Ensure non-negative
    max_courses = max(0, 7 - len(student.courses_won))  # Ensure non-negative
    
    # If student wants negative courses or already satisfied, return empty bids
    if max_courses <= 0:
        logging.warning(f"Student {student.student_id}: Wants to bid on negative/zero courses (has {len(student.courses_won)} courses)")
        return []
    
    # Ensure min is not greater than max
    min_courses = min(min_courses, max_courses)
    num_courses_to_bid = random.randint(min_courses, max_courses)

    # Filter available courses to only those the student has valuations for
    courses_with_valuations = [c for c in available_courses if c.name in student.valuations]
    
    # If no courses with valuations available, return empty bids
    if not courses_with_valuations:
        logging.warning(f"Student {student.student_id}: No courses with valuations available for bidding")
        return []
    
    # Randomly select courses to bid on (only from courses with valuations)
    courses_to_bid = random.sample(
        courses_with_valuations, min(num_courses_to_bid, len(courses_with_valuations))
    )

    # Handle edge case where no courses selected (should not happen due to checks above, but safety net)
    if not courses_to_bid:
        logging.warning(f"Student {student.student_id}: No courses selected for bidding")
        return []

    # Distribute points somewhat randomly among selected courses
    avg_bid = points_to_spend // len(courses_to_bid)
    for course in courses_to_bid[:-1]:
        if points_to_spend <= 0:
            break
        # Bid a random amount around the average
        bid_amount = random.randint(1, max(1, min(avg_bid * 2, points_to_spend)))
        bids.append(Bid(student.student_id, course.name, bid_amount))
        points_to_spend -= bid_amount

    # Assign all remaining points to the last course
    if points_to_spend > 0 and courses_to_bid:
        last_course = courses_to_bid[-1]
        bids.append(Bid(student.student_id, last_course.name, points_to_spend))

    # Return the chosen bids
    return bids


# Define a strategy that bids the student's true valuation for each course
def value_bid(student, available_courses, historical_data):
    """Bids the student's true valuation for each available course."""
    bids = []
    points_to_spend = student.points
    
    # Check if no courses are available
    if not available_courses:
        logging.warning(f"Student {student.student_id}: No courses available for bidding")
        return []
    
    # Check if student already has their target number of courses (7 is max)
    if len(student.courses_won) >= 7:
        logging.warning(f"Student {student.student_id}: Already has target number of courses ({len(student.courses_won)})")
        return []
    
    num_courses_to_bid = min(7 - len(student.courses_won), len(available_courses))

    # Sort courses by student's valuation (high to low)
    sorted_courses = sorted(
        available_courses, key=lambda c: student.valuations.get(c.name, 0), reverse=True
    )

    # Bid true valuation on top N courses until points run out
    for course in sorted_courses[:num_courses_to_bid]:
        if points_to_spend <= 0:
            break
        valuation = student.valuations.get(course.name, 0)
        bid_amount = min(valuation, points_to_spend)
        if bid_amount > 0:
            bids.append(Bid(student.student_id, course.name, bid_amount))
            points_to_spend -= bid_amount

    return bids


# Define a proportional bidding strategy
def proportional_bid(student, available_courses, historical_data):
    """Distributes points proportionally based on the student's valuations for courses."""
    bids = []
    points_to_spend = student.points
    
    # Check if no courses are available
    if not available_courses:
        logging.warning(f"Student {student.student_id}: No courses available for bidding")
        return []
    
    # Check if student already has their target number of courses (7 is max)
    if len(student.courses_won) >= 7:
        logging.warning(f"Student {student.student_id}: Already has target number of courses ({len(student.courses_won)})")
        return []
    
    # Filter available courses to only those the student has valuations for
    courses_with_valuations = [c for c in available_courses if c.name in student.valuations and student.valuations[c.name] > 0]
    
    # If no courses with valuations available, return empty bids
    if not courses_with_valuations:
        logging.warning(f"Student {student.student_id}: No courses with positive valuations available for bidding")
        return []
    
    # Calculate the total valuation across all valued courses
    total_valuation = sum(student.valuations.get(c.name, 0) for c in courses_with_valuations)
    
    # If total valuation is zero, cannot distribute proportionally
    if total_valuation == 0:
        logging.warning(f"Student {student.student_id}: Total valuation is zero, cannot bid proportionally")
        return []
    
    # Distribute points proportionally based on valuations
    for course in courses_with_valuations:
        valuation = student.valuations.get(course.name, 0)
        # Calculate proportional bid amount
        proportional_amount = int((valuation / total_valuation) * points_to_spend)
        
        if proportional_amount > 0:
            bids.append(Bid(student.student_id, course.name, proportional_amount))
    
    # Handle rounding errors by adding remaining points to the highest valued course
    total_bid = sum(bid.amount for bid in bids)
    if total_bid < points_to_spend and bids:
        # Find the bid for the highest valued course
        highest_valued_course = max(courses_with_valuations, key=lambda c: student.valuations.get(c.name, 0))
        for bid in bids:
            if bid.course_name == highest_valued_course.name:
                bid.amount += (points_to_spend - total_bid)
                break
    
    return bids


# Define a greedy declining balance strategy (GDBS)
def greedy_declining_balance(student, available_courses, historical_data):
    """
    Allocates points using a greedy declining balance approach:
    - Sorts courses by valuation (highest to lowest)
    - Allocates 50% of available points to highest valued course
    - Allocates 45% of remaining points to second highest
    - Allocates 40% of remaining points to third highest, and so on (declines by 5% each time)
    - Splits any leftover points proportionally across all bids
    """
    bids = []
    points_to_spend = student.points
    
    # Check if no courses are available
    if not available_courses:
        logging.warning(f"Student {student.student_id}: No courses available for bidding")
        return []
    
    # Check if student already has their target number of courses (7 is max)
    if len(student.courses_won) >= 7:
        logging.warning(f"Student {student.student_id}: Already has target number of courses ({len(student.courses_won)})")
        return []
    
    # Filter available courses to only those the student has valuations for
    courses_with_valuations = [c for c in available_courses if c.name in student.valuations and student.valuations[c.name] > 0]
    
    # If no courses with valuations available, return empty bids
    if not courses_with_valuations:
        logging.warning(f"Student {student.student_id}: No courses with positive valuations available for bidding")
        return []
    
    # Sort courses by student's valuation (high to low)
    sorted_courses = sorted(
        courses_with_valuations, key=lambda c: student.valuations.get(c.name, 0), reverse=True
    )
    
    # Limit to courses needed to reach 7 total
    max_courses_needed = 7 - len(student.courses_won)
    sorted_courses = sorted_courses[:max_courses_needed]
    
    # Allocate points using declining percentages
    remaining_points = points_to_spend
    allocation_percentage = 0.50  # Start at 50%
    percentage_decline = 0.05      # Decline by 5% each iteration
    
    bid_amounts = {}  # Track bid amounts for each course
    
    for course in sorted_courses:
        # Calculate bid amount as percentage of remaining points
        bid_amount = int(allocation_percentage * remaining_points)
        
        if bid_amount > 0:
            bid_amounts[course.name] = bid_amount
            remaining_points -= bid_amount
        
        # Reduce percentage for next course (minimum 5% to ensure some allocation)
        allocation_percentage = max(0.05, allocation_percentage - percentage_decline)
    
    # Distribute any leftover points proportionally across all bids
    if remaining_points > 0 and bid_amounts:
        total_allocated = sum(bid_amounts.values())
        
        # Calculate proportional distribution
        for course_name in bid_amounts:
            proportion = bid_amounts[course_name] / total_allocated
            additional_points = int(proportion * remaining_points)
            bid_amounts[course_name] += additional_points
            remaining_points -= additional_points
        
        # Add any final rounding remainder to the highest valued course
        if remaining_points > 0:
            highest_course = sorted_courses[0].name
            bid_amounts[highest_course] += remaining_points
    
    # Create Bid objects from the calculated amounts
    for course_name, amount in bid_amounts.items():
        if amount > 0:
            bids.append(Bid(student.student_id, course_name, amount))
    
    return bids


# Define a strategy that references historical clearing prices
def historical_price_bid(student, available_courses, historical_data):
    """Bids just above historical clearing prices for valued courses."""
    bids = []
    points_to_spend = student.points

    if not available_courses:
        logging.warning(f"Student {student.student_id}: No courses available for bidding")
        return []

    if len(student.courses_won) >= 7:
        logging.warning(f"Student {student.student_id}: Already has target number of courses ({len(student.courses_won)})")
        return []

    # Consider only courses the student values
    valued_courses = [c for c in available_courses if student.valuations.get(c.name, 0) > 0]
    if not valued_courses:
        logging.warning(f"Student {student.student_id}: No valued courses available for bidding")
        return []

    max_courses_needed = 7 - len(student.courses_won)
    if max_courses_needed <= 0:
        logging.warning(f"Student {student.student_id}: No remaining course capacity for bidding")
        return []

    def _historical_price(course_name):
        data = historical_data.get(course_name, {}) if isinstance(historical_data, dict) else {}
        if isinstance(data, dict):
            primary = data.get("R1_Price")
            secondary = data.get("R2_Price")
            if primary is not None and primary > 0:
                return primary
            if secondary is not None and secondary > 0:
                return secondary
        elif isinstance(data, (int, float)):
            return data
        return 1000  # fallback baseline

    # Rank courses by how undervalued they are relative to historical price
    ranked_courses = sorted(
        valued_courses,
        key=lambda course: (
            student.valuations.get(course.name, 0) / max(1, _historical_price(course.name)),
            student.valuations.get(course.name, 0)
        ),
        reverse=True
    )

    ranked_courses = ranked_courses[:max_courses_needed]

    bid_map = {}
    premium_factor = 1.05

    for course in ranked_courses:
        if points_to_spend <= 0:
            break
        valuation = student.valuations.get(course.name, 0)
        if valuation <= 0:
            continue

        target_price = _historical_price(course.name)
        target_bid = max(1, int(math.ceil(target_price * premium_factor)))
        bid_amount = min(points_to_spend, valuation, target_bid)

        if bid_amount <= 0:
            continue

        bid = Bid(student.student_id, course.name, bid_amount)
        bids.append(bid)
        bid_map[course.name] = bid
        points_to_spend -= bid_amount

    # Allocate remaining points proportionally to remaining valuation headroom
    if points_to_spend > 0 and bid_map:
        headroom = {
            name: max(0, student.valuations.get(name, 0) - bid.amount)
            for name, bid in bid_map.items()
        }
        total_headroom = sum(headroom.values())

        if total_headroom > 0:
            for name, room in headroom.items():
                if room <= 0 or points_to_spend <= 0:
                    continue
                additional = min(points_to_spend, int(points_to_spend * (room / total_headroom)))
                if additional > 0:
                    bid_map[name].amount += additional
                    points_to_spend -= additional

        # Assign any final remainder to the highest valuation course
        if points_to_spend > 0:
            target_name = max(bid_map.keys(), key=lambda n: student.valuations.get(n, 0))
            bid_map[target_name].amount += points_to_spend
            points_to_spend = 0

    return bids


# Define a snake draft-inspired strategy
def snake_draft_bid(student, available_courses, historical_data):
    """Alternates aggressive and conservative bids as it snakes through valued courses."""
    bids = []
    points_to_spend = student.points

    if not available_courses:
        logging.warning(f"Student {student.student_id}: No courses available for bidding")
        return []

    if len(student.courses_won) >= 7:
        logging.warning(f"Student {student.student_id}: Already has target number of courses ({len(student.courses_won)})")
        return []

    valued_courses = [c for c in available_courses if student.valuations.get(c.name, 0) > 0]
    if not valued_courses:
        logging.warning(f"Student {student.student_id}: No valued courses available for bidding")
        return []

    sorted_courses = sorted(
        valued_courses,
        key=lambda course: student.valuations.get(course.name, 0),
        reverse=True
    )

    # Create snake order: highest, lowest, 2nd highest, 2nd lowest, ...
    snake_order = []
    left, right = 0, len(sorted_courses) - 1
    take_high = True
    while left <= right:
        if take_high:
            snake_order.append(sorted_courses[left])
            left += 1
        else:
            snake_order.append(sorted_courses[right])
            right -= 1
        take_high = not take_high

    max_courses_needed = 7 - len(student.courses_won)
    if max_courses_needed <= 0:
        logging.warning(f"Student {student.student_id}: No remaining course capacity for bidding")
        return []

    snake_order = snake_order[:max_courses_needed]

    aggressive_pct = 0.40
    conservative_pct = 0.15
    aggressive_floor = 0.20
    conservative_floor = 0.05

    bid_map = {}

    for idx, course in enumerate(snake_order):
        if points_to_spend <= 0:
            break
        valuation = student.valuations.get(course.name, 0)
        if valuation <= 0:
            continue

        is_aggressive = (idx % 2 == 0)
        pct = aggressive_pct if is_aggressive else conservative_pct
        bid_amount = int(points_to_spend * pct)
        bid_amount = max(1, min(bid_amount, valuation, points_to_spend))

        bid = Bid(student.student_id, course.name, bid_amount)
        bids.append(bid)
        bid_map[course.name] = bid
        points_to_spend -= bid_amount

        if is_aggressive:
            aggressive_pct = max(aggressive_floor, aggressive_pct - 0.05)
        else:
            conservative_pct = max(conservative_floor, conservative_pct - 0.03)

    # Distribute any remaining points proportionally to valuations among bid courses
    if points_to_spend > 0 and bid_map:
        total_value = sum(student.valuations.get(name, 0) for name in bid_map)
        for name, bid in bid_map.items():
            if points_to_spend <= 0:
                break
            proportion = student.valuations.get(name, 0) / max(1, total_value)
            additional = min(points_to_spend, int(points_to_spend * proportion))
            if additional > 0:
                bid.amount += additional
                points_to_spend -= additional

        if points_to_spend > 0:
            top_course = max(bid_map.keys(), key=lambda n: student.valuations.get(n, 0))
            bid_map[top_course].amount += points_to_spend

    return bids

