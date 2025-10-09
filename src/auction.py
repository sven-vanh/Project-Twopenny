class Simulation:
    """Manages the entire bidding simulation flow."""
    def __init__(self, students, courses, historical_data):
        self.students = {s.student_id: s for s in students}
        self.courses = {c.name: c for c in courses}
        self.historical_data = historical_data

    def run_auction_round(self, round_number):
        """Runs a single round of bidding and allocation."""
        print(f"\n--- Starting Round {round_number} ---")
        
        # 1. Collect bids from all students
        all_bids = []
        for student in self.students.values():
            # Filter for courses with available spots and that student hasn't already won
            available_courses = [c for c in self.courses.values() 
                               if c.spots > 0 and c not in student.courses_won]
            student_bids = student.get_bids(available_courses, self.historical_data)
            all_bids.extend(student_bids)

        # 2. Deduct bid amounts from students' points and add bids to courses
        for bid in all_bids:
            if bid.course_name in self.courses:
                # Deduct the bid amount from student's points
                student = self.students[bid.student_id]
                if student.points >= bid.amount:
                    student.points -= bid.amount
                    self.courses[bid.course_name].add_bid(bid)
                else:
                    # Student doesn't have enough points for this bid - skip it
                    print(f"Warning: Student {student.student_id} tried to bid {bid.amount} but only has {student.points} points")

        # 3. Resolve auctions for each course
        for course in self.courses.values():
            if not course.bids:
                continue

            # Sort bids from high to low
            course.bids.sort(key=lambda b: b.amount, reverse=True)
            
            # Determine winners and clearing price
            if len(course.bids) >= course.spots:
                course.clearing_price = course.bids[course.spots - 1].amount
                winning_bids = course.bids[:course.spots]
                losing_bids = course.bids[course.spots:]
            else: # Fewer bidders than spots
                course.clearing_price = 1 # or min bid
                winning_bids = course.bids
                losing_bids = []

            # 4. Process refunds and allocate courses
            # Process winners
            for bid in winning_bids:
                student = self.students[bid.student_id]
                refund = bid.amount - course.clearing_price
                student.points += refund
                student.courses_won.append(course)
                course.winners.append(student)

            # Process losers
            for bid in losing_bids:
                student = self.students[bid.student_id]
                student.points += bid.amount # Full refund

        # 5. Prepare courses for the next round
        for course in self.courses.values():
            course.reset_for_next_round()

    def print_results(self):
        """Prints a summary of the simulation outcome."""
        print("\n--- Simulation Results ---")
        for student in self.students.values():
            print(f"\nStudent ID: {student.student_id}")
            print(f"  Points Remaining: {student.points}")
            print(f"  Courses Won ({len(student.courses_won)}):")
            for course in student.courses_won:
                print(f"    - {course.name}")
        
        print("\n--- Course Enrollment ---")
        for course in self.courses.values():
            print(f"\nCourse: {course.name}")
            print(f"  Initial Spots: {course.initial_spots}")
            print(f"  Winners: {len(course.winners)}")


    def output_numerical_results(self):
        """Outputs numerical results for further analysis."""
        # Calculate results at a student level
        student_results = []
        for student in self.students.values():
            total_valuation = sum(student.valuations.get(c.name, 0) for c in student.courses_won)
            student_results.append({
                'student_id': student.student_id,
                'points_remaining': student.points,
                'courses_won': len(student.courses_won),
                'courses_valued': len(student.valuations),
                'total_valuation': total_valuation
            })

        # Calculate results at a course level
        course_results = []
        for course in self.courses.values():
            # Use the last clearing price from the final_clearing_prices list, or 0 if none
            last_clearing_price = course.final_clearing_prices[-1] if course.final_clearing_prices else 0
            course_results.append({
                'course_name': course.name,
                'initial_spots': course.initial_spots,
                'winners': len(course.winners),
                'clearing_price': last_clearing_price
            })

        # Return the two
        return student_results, course_results