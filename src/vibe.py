

# ==============================================================================
# 4. TOURNAMENT STRUCTURE (CONCEPT)
# ==============================================================================



# ==============================================================================
# 5. EXAMPLE USAGE
# ==============================================================================

if __name__ == '__main__':
    # --- Setup ---
    # 1. Define Courses
    course_list = [
        Course("Intro to Finance", 50),
        Course("Marketing Fundamentals", 50),
        Course("Advanced Algorithms", 30),
        Course("Behavioral Economics", 40),
        Course("Data Science for Business", 30),
        Course("Strategic Management", 50),
        Course("Negotiation", 60),
        Course("Corporate Law", 40),
    ]

    # 2. Load Historical Data (dummy example)
    historical_prices = {
        "Intro to Finance": {"R1_Price": 1200, "R2_Price": 400},
        "Marketing Fundamentals": {"R1_Price": 800, "R2_Price": 200},
        "Advanced Algorithms": {"R1_Price": 2000, "R2_Price": 800},
    }

    # 3. Create Students with different strategies
    student_list = []
    # Add the user
    user_student = Student("USER_PLAYER", user_strategy)
    user_student.assign_valuations(course_list)
    student_list.append(user_student)
    
    # Add AI opponents
    num_ai_opponents = 199
    for i in range(num_ai_opponents):
        # Alternate strategies for variety
        strategy = ai_value_bidding_strategy if i % 2 == 0 else ai_historical_bidding_strategy
        ai_student = Student(f"AI_{i+1}", strategy)
        ai_student.assign_valuations(course_list) # Assign random valuations
        student_list.append(ai_student)

    # --- Run Simulation ---
    sim = Simulation(student_list, course_list, historical_prices)
    sim.run_auction_round(round_number=1)
    # The state of students and courses is updated internally
    sim.run_auction_round(round_number=2)
    
    # --- Report Results ---
    sim.print_results()
