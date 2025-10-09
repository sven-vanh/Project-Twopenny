# Project Twopenny - Course Bidding Auction Simulator

A simulation framework for testing and comparing bidding strategies in course allocation auctions, based on the MiM 2025 bidding system.

## Features

- **Multi-round auction simulation** with realistic clearing price mechanics
- **Multiple bidding strategies** including value-based, proportional, and historical price-based approaches
- **Tournament system** for head-to-head and round-robin strategy comparison
- **Pandas DataFrame exports** for detailed result analysis

## Quick Start

### Running a Single Simulation

```python
python main.py
```

### Running Tournaments

```python
python tournament_example.py
```

This will run:
1. Head-to-head comparison between two strategies
2. Round-robin tournament testing one strategy against all others
3. Multiple head-to-head matchups

Results are exported to CSV files for analysis.

## Tournament System

### Head-to-Head Comparison

Compare two strategies directly with an even split of students:

```python
from src.tournament import Tournament

tournament = Tournament(courses, historical_prices, strategy_pool, 
                       num_simulations=50, num_opponents=50)

results_df = tournament.run_head_to_head('value_bid', 'proportional_bid')
results_df.to_csv('comparison.csv', index=False)
```

### Round-Robin Tournament

Test one strategy against a diverse pool of opponents:

```python
results_df = tournament.run_round_robin('my_strategy')
```

Each simulation includes one user student with your strategy, competing against opponents using randomly assigned strategies from the pool.

## Available Strategies

- `random_bid` - Baseline random bidding
- `value_bid` - Bids proportionally to course valuations
- `proportional_bid` - Allocates budget proportionally across courses
- `greedy_declining_balance` - Greedy approach with declining bid amounts
- `historical_price_bid` - Uses historical clearing prices
- `snake_draft_bid` - Snake draft style bidding

## Output Data Structure

Tournament methods return pandas DataFrames with the following columns:

| Column | Description |
|--------|-------------|
| `simulation` | Simulation number (0 to num_simulations-1) |
| `student_id` | Unique student identifier |
| `strategy` | Strategy name used by this student |
| `points_remaining` | Bidding points left after auction |
| `courses_won` | Number of courses won |
| `total_valuation` | Sum of valuations for courses won |
| `utility` | Utility score (total_valuation) |
| `is_user` | Boolean flag (round-robin only) |

## Project Structure

```
src/
  ├── auction.py          # Core auction simulation logic
  ├── data_structures.py  # Student, Course, and Bid classes
  ├── strategies.py       # Bidding strategy implementations
  ├── tournament.py       # Tournament system for strategy comparison
  └── vibe.py            # Additional utilities
  
data/
  └── MIM2025_Clearing_Prices.csv  # Historical course price data

main.py                   # Single simulation example
tournament_example.py     # Tournament examples
tournament_quick_reference.py  # Quick reference guide
```

## Analyzing Results

Use pandas to analyze tournament results:

```python
import pandas as pd

# Load results
df = pd.read_csv('results_head_to_head.csv')

# Compare strategies
summary = df.groupby('strategy').agg({
    'utility': ['mean', 'std'],
    'courses_won': 'mean',
    'points_remaining': 'mean'
})
print(summary)

# Statistical test
from scipy import stats
strategy1 = df[df['strategy'] == 'value_bid']['utility']
strategy2 = df[df['strategy'] == 'proportional_bid']['utility']
t_stat, p_value = stats.ttest_ind(strategy1, strategy2)
print(f"T-statistic: {t_stat:.3f}, p-value: {p_value:.4f}")
```

## Creating Custom Strategies

Define a function with this signature:

```python
def my_custom_strategy(student, available_courses, historical_data):
    """
    Args:
        student: Student object with valuations, points, courses_won
        available_courses: List of Course objects available to bid on
        historical_data: Dict of historical clearing prices
    
    Returns:
        List of Bid objects
    """
    from src.data_structures import Bid
    
    bids = []
    # Your bidding logic here
    for course in available_courses:
        if course.name in student.valuations:
            amount = calculate_bid_amount(...)
            bids.append(Bid(student.student_id, course.name, amount))
    
    return bids
```

Add to strategy pool:

```python
strategy_pool['my_strategy'] = my_custom_strategy
```

## Requirements

- Python 3.8+
- pandas
- numpy (if using statistical analysis)

See `pyproject.toml` for complete dependencies.

## License

[Add your license here]

## Credits

Based on the MiM 2025 course bidding system.
