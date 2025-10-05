# Import dependencies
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

    # Randomly select courses to bid on
    courses_to_bid = random.sample(
        available_courses, min(num_courses_to_bid, len(available_courses))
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
