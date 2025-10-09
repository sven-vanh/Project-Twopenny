# Import dependencies
import pandas as pd

#  Import source modules
from src import data_structures, strategies, auction, tournament

# Define the main function
def main():
    # Configure logging to see warning messages
    import logging
    logging.basicConfig(level=logging.WARNING, format='%(levelname)s: %(message)s')

    # ====
    # LOAD SCENARIO DATA
    # ====
    # Load the provided course and price data
    course_data = pd.read_csv("data/MIM2025_Clearing_Prices.csv")

    # Merge duplicate course titles (take the max price) and track the number of times that course appears
    course_data = course_data.groupby('Course Title').agg({
        'MiM2025 Clearing Price (17-21 Oct 2024)': 'max',
        'MiM2025 Clearing Price (24-28 Oct 2024)': 'max',
        'Course Code': 'count' # count occurrences
    }).reset_index().rename(columns={'Course Code': 'Occurrences'})

    # Create array of courses from data
    courses = []
    for _, row in course_data.iterrows():
        course = data_structures.Course(
            name=row['Course Title'], # grab the official course title
            spots=6 * row['Occurrences'] # currently MiM has 60 spots per course stream
        )

        # Append to courses list
        courses.append(course)

    # Load historical price data
    historical_prices = {}
    for _, row in course_data.iterrows():
        historical_prices[row['Course Title']] = {
            "R1_Price": row['MiM2025 Clearing Price (17-21 Oct 2024)'], # round 1 price
            "R2_Price": row['MiM2025 Clearing Price (24-28 Oct 2024)'] # round 2 price (7001 for closed courses)
        }


    # ====
    #  CREATE PLAYERS
    # ====
    # Create the user player
    user_student = data_structures.Student(
        student_id="USER_PLAYER",
        strategy_func=strategies.value_bid
    )

    # Assign valuations to the user
    user_student.assign_custom_valuations({
        "Tallinn & Helsinki Global Experience": 1500,
        "Global Strategy": 1250,
        "Managing Change": 1000,
        "Time Series Analysis": 1000,
        "Python for Finance": 1500,
        "Digital Strategy": 750,
    })

    # Add AI opponents
    # Initialize list with user
    student_list = [user_student]

    # Add AI opponents
    num_ai_opponents = 299
    for i in range(num_ai_opponents):
        ai_student = data_structures.Student(
            student_id=f"AI_{i+1}", # Unique ID
            strategy_func=strategies.random_bid # assume random bidding for now
        )
        ai_student.assign_valuations(courses, historical_prices) # Assign random valuations
        student_list.append(ai_student)


    # ====
    # EXECUTE SIMULATION
    # ====
    # Run a simulation iteration with all players
    sim = auction.Simulation(
        students=student_list,
        courses=courses,
        historical_data=historical_prices
    )

    # Run the two-round auction
    sim.run_auction_round(round_number=1)
    sim.run_auction_round(round_number=2)

    # Report student and course results
    student_results, course_results = sim.output_numerical_results()
    print(pd.DataFrame(student_results).head(25))
    print(pd.DataFrame(course_results).head(25))

    # Run a full tournament
    strategy_pool = {
        'value_bid': strategies.value_bid,
        'proportional_bid': strategies.proportional_bid,
        'random_bid': strategies.random_bid,
    }

    tournament_run = tournament.Tournament(
        courses=courses,
        historical_prices=historical_prices,
        strategy_pool=strategy_pool,
        num_simulations=500,  # Number of simulations per matchup
        num_opponents=300      # Number of students per simulation
    )

    tournament_results = tournament_run.run_round_robin('proportional_bid')
    print(tournament_results.head(25))


# Execute the main function
if __name__ == '__main__':
    main()