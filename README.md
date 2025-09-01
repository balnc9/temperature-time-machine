# Climate Data Analysis Project

This project analyzes historical climate data from NOAA's Global Historical Climatology Network (GHCN) to study temperature trends and patterns. The analysis includes linear regression, Fourier transform analysis, and various visualizations to understand temperature variations over time.

## Project Components

1. **Data Acquisition**: Downloads historical climate data from NOAA's GHCN database
2. **Data Analysis**:
   - Linear regression to identify temperature trends
   - FFT analysis to identify periodic patterns
   - Statistical analysis of temperature distributions
3. **Visualizations**:
   - Temperature time series with trend line
   - Temperature distribution histogram
   - Power spectrum from FFT analysis
   - Seasonal cycle analysis

## Requirements

All required packages are listed in `requirements.txt`. Install them using:

```bash
pip install -r requirements.txt
```

## Running the Project

Simply run the main script:

```bash
python climate_analysis.py
```

This will:
1. Download the climate data (if not already present)
2. Process and analyze the data
3. Generate four visualization plots
4. Print summary statistics and regression results

## Output Files

The script generates four visualization files:
1. `temperature_trend.png`: Shows temperature time series with linear trend
2. `temperature_distribution.png`: Displays the distribution of temperatures
3. `power_spectrum.png`: Shows the power spectrum from FFT analysis
4. `seasonal_cycle.png`: Illustrates the average seasonal temperature cycle

## Scientific Questions Addressed

1. What is the long-term temperature trend in the selected location?
2. What are the dominant periodic patterns in the temperature data?
3. How does the temperature distribution vary over time?
4. What is the nature of the seasonal cycle in the temperature data?

## Code Structure

- `climate_analysis.py`: Main script containing all analysis functions
- `requirements.txt`: List of required Python packages
- `climate_data.csv`: Downloaded climate data (generated when running the script) 