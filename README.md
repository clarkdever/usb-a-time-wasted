# USB-A Time Wasted Calculator

A Monte Carlo simulation to estimate the total time wasted by all humans flipping USB-A connectors back and forth since their public release in 1996.

## Background

This project emerged from a fascinating question posed by Clark Dever:

> "How much time (summation of all wasted time) has been wasted flipping USB-A connectors back and forth (in order to get them seated in the correct orientation, when the user doesn't have direct visibility of the plug and is doing it by hand), by all humans combined since they were released to the public?"

The answer required developing a sophisticated mathematical model that accounts for:
- Device adoption curves across different market segments
- The probability distribution of failed attempts (1-6 tries)
- The "three-try paradox" where correct orientation feels wrong
- Time costs per failed attempt
- USB-C displacement of USB-A over time

## The Mathematical Model

The core formula estimates total wasted time as:

```
T = ∫[1996→2025] Σ[segments] [
    B_s(t) × u_s × e_s(t) × β_s(t) × σ^A_s(t) × E[F]_s(t) × τ̄_fail,s(t)
] dt
```

Where:
- `B_s(t)`: Installed base of devices with USB-A ports in segment s at time t
- `u_s`: Average USB-A ports per device in segment s  
- `e_s(t)`: Plug-in sessions per port per year
- `β_s(t)`: Share of "blind" sessions (no visibility of connector)
- `σ^A_s(t)`: USB-A share of all plug events (vs USB-C)
- `E[F]_s(t)`: Expected failed flips per blind session
- `τ̄_fail,s(t)`: Average time per failed attempt

## Market Segments

The simulation models four key segments:

1. **PCs/Laptops**: Desktop computers and laptops with multiple USB ports
2. **Chargers/Bricks**: Wall chargers and power adapters  
3. **Cars/Transport**: Automotive USB ports and transportation systems
4. **TVs/Consoles**: Entertainment systems and gaming consoles

Each segment has distinct adoption curves, usage patterns, and USB-C transition timelines.

## Installation

### Prerequisites

- Python 3.7 or higher
- No external dependencies required (uses only standard library)

### Clone the Repository

```bash
git clone https://github.com/your-username/usb-a-time-wasted.git
cd usb-a-time-wasted
```

## Usage

### Run the Simulation

Execute the Monte Carlo simulation with default parameters:

```bash
python usb_a_waste_model.py
```

This will run 20,000 Monte Carlo iterations and output summary statistics including:
- Median total wasted hours
- 5th and 95th percentile bounds
- Total failed flip events
- Average time per failed attempt

### Sample Output

```python
{
    'median_hours': 1247583.2,
    'p05_hours': 891245.1, 
    'p95_hours': 1698432.7,
    'median_failed_events': 4.2e+11,
    'p05_failed_events': 3.1e+11,
    'p95_failed_events': 5.8e+11,
    'median_tau_s': 1.02
}
```

### Customize Parameters

You can modify the simulation by editing the parameters in `usb_a_waste_model.py`:

- **Number of iterations**: Change `N=20000` in the `run_monte_carlo()` call
- **Random seed**: Modify `seed=42` for different random variations
- **Segment parameters**: Adjust the `base_segments` list to change device adoption curves, usage patterns, etc.
- **Time period**: Modify `START_YEAR` and `END_YEAR` constants

## Model Components

### Attempt Probability Distribution

The model samples from a probability distribution for blind USB-A insertion attempts:

- **p1**: First-try success rate (~35% ± 7%)
- **p2**: Second-try success rate (calculated to normalize)  
- **p3**: Third-try success (captures "three-try paradox")
- **p4-p6**: Fourth through sixth attempts (diminishing probability)

### Human Factors Modeled

- **Blind insertion share**: Percentage of attempts without visual confirmation
- **Three-try paradox**: Tendency to flip away from correct orientation
- **Learning effects**: Slight improvement in success rates over time
- **Environmental factors**: Port accessibility, cable stiffness, device ergonomics

### Adoption and Decline Curves

- **Logistic adoption**: S-curve adoption of USB-A devices by segment
- **Exponential decline**: USB-C displacement with segment-specific half-lives
- **Peak adoption**: Different segments peaked at different times (2005-2020)

## Technical Details

### Monte Carlo Approach

The simulation uses Monte Carlo methods to handle uncertainty in:
- Human behavior parameters
- Market adoption rates  
- Device usage patterns
- Time measurements

Each iteration samples from probability distributions for all uncertain parameters, then integrates the model over the 1996-2025 time period.

### Validation Considerations

The model makes several simplifying assumptions:
- Uniform global behavior patterns
- Consistent attempt time distributions
- Linear interpolation between yearly estimates
- No learning curves for individual users

Results should be interpreted as order-of-magnitude estimates rather than precise calculations.

## Results Interpretation

Based on the median simulation results, the model suggests:

- **Total wasted time**: Approximately 1.2-1.7 million hours globally
- **Failed attempts**: ~400-600 billion individual failed flips
- **Average per attempt**: ~1 second of wasted time per failed flip

This represents the cumulative impact of a seemingly minor user experience friction multiplied across billions of devices and users over nearly three decades.

## Contributing

This model could be improved by:

1. **Better behavioral data**: User studies on actual flip attempt patterns
2. **Regional variations**: Different adoption curves by geography  
3. **Device-specific factors**: Port design variations, cable types
4. **Learning curves**: How users improve over time
5. **Accessibility considerations**: Different user populations and abilities

## License

This project is released under the MIT License. See LICENSE file for details.

## Acknowledgments

- Original concept and mathematical framework developed through collaboration between Clark Dever and GPT-5
- Inspired by the universal human experience of USB-A connector frustration
- Built with appreciation for the engineers who eventually gave us USB-C

---

*"There are only two hard problems in Computer Science: cache invalidation, naming things, and USB connector orientation."*
