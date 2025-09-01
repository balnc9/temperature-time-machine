import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm
from scipy import signal
import xarray as xr
import urllib.request
import os
from datetime import datetime, timedelta
import seaborn as sns
from matplotlib.animation import FuncAnimation
import requests
from io import BytesIO
import zipfile
import re

def create_output_directories():
    """Create directories for organizing output files."""
    directories = ['data', 'visualizations', 'animations']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    return directories

def download_climate_data():
    """Download climate data from multiple sources."""
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    # NOAA GHCN data
    url_ghcn = "https://www.ncei.noaa.gov/data/global-historical-climatology-network-daily/access/USW00094728.csv"
    filename_ghcn = os.path.join('data', 'climate_data.csv')
    
    # NOAA Global Temperature data
    url_noaa = "https://www.ncei.noaa.gov/access/monitoring/global-temperature-anomalies/globe/land_ocean/globe_land_ocean_since_1880.txt"
    filename_global = os.path.join('data', 'global_temperature.txt')
    
    if not os.path.exists(filename_ghcn):
        print("Downloading NOAA GHCN data...")
        try:
            urllib.request.urlretrieve(url_ghcn, filename_ghcn)
        except Exception as e:
            print(f"Error downloading NOAA GHCN data: {e}")
            raise
    
    if not os.path.exists(filename_global):
        print("Downloading NOAA Global Temperature data...")
        try:
            # Set a timeout of 30 seconds
            response = requests.get(url_noaa, timeout=30)
            response.raise_for_status()
            with open(filename_global, 'wb') as f:
                f.write(response.content)
        except requests.exceptions.RequestException as e:
            print(f"Error downloading NOAA Global Temperature data: {e}")
            # Create a simple fallback dataset if download fails
            print("Creating fallback dataset...")
            years = pd.date_range(start='1880', end='2023', freq='YE')
            fallback_data = pd.Series(0, index=years)
            fallback_data.to_csv(filename_global)
    
    return filename_ghcn, filename_global

def load_and_preprocess_data(filename_ghcn, filename_global):
    """Load and preprocess the climate data from multiple sources."""
    # Load NOAA data
    df_noaa = pd.read_csv(filename_ghcn, 
                         parse_dates=['DATE'],
                         low_memory=False)
    df_noaa.set_index('DATE', inplace=True)
    
    # Select only numeric columns for resampling
    numeric_columns = df_noaa.select_dtypes(include=[np.number]).columns
    df_numeric = df_noaa[numeric_columns]
    
    # Calculate monthly averages for numeric columns only
    monthly_data = df_numeric.resample('ME').mean()
    
    # Load NOAA Global Temperature data
    try:
        # Skip the header lines and read the data
        df_global = pd.read_csv(filename_global, 
                              skiprows=4,  # Skip header
                              sep=r'\s+',  # Space-separated
                              names=['Year', 'Value', 'No_Smoothing', 'Lowess_Smoothing'])
        
        # Create a datetime index
        df_global['Date'] = pd.to_datetime(df_global['Year'], format='%Y')
        df_global.set_index('Date', inplace=True)
        
        # Use the annual values
        yearly_global = df_global['Value']
        
    except Exception as e:
        print(f"Error loading NOAA Global Temperature data: {e}")
        print("Using fallback data...")
        # Create a simple DataFrame with years and zeros if loading fails
        years = pd.date_range(start='1880', end='2023', freq='YE')
        yearly_global = pd.Series(0, index=years)
    
    return monthly_data, yearly_global

def perform_linear_regression(data):
    """Perform linear regression on temperature data."""
    X = np.arange(len(data))
    X = sm.add_constant(X)
    
    model = sm.OLS(data['TMAX'], X)
    results = model.fit()
    
    return results, X

def perform_fft_analysis(data):
    """Perform FFT analysis on temperature data."""
    window = np.hanning(len(data))
    windowed_data = data['TMAX'] * window
    
    fft_result = np.fft.fft(windowed_data)
    freqs = np.fft.fftfreq(len(data))
    
    power = np.abs(fft_result)**2
    
    return freqs, power

def create_animated_temperature_trend(data, regression_results, X):
    """Create an animated visualization of temperature trends."""
    fig, ax = plt.subplots(figsize=(12, 6))
    
    def update(frame):
        ax.clear()
        # Plot data up to current frame
        current_data = data.iloc[:frame+1]
        current_X = X[:frame+1]
        
        ax.plot(current_data.index, current_data['TMAX'], 
                label='Monthly Average Temperature', 
                color='blue', alpha=0.6)
        ax.plot(current_data.index, regression_results.predict(current_X), 
                'r--', label='Linear Trend', linewidth=2)
        
        ax.set_title(f'Temperature Trend (Up to {current_data.index[-1].strftime("%Y-%m")})')
        ax.set_xlabel('Date')
        ax.set_ylabel('Temperature (°C)')
        ax.legend()
        plt.tight_layout()
    
    anim = FuncAnimation(fig, update, frames=len(data), 
                        interval=50, repeat=False)
    anim.save(os.path.join('animations', 'temperature_trend_animation.gif'), 
              writer='pillow')
    plt.close()

def create_visualizations(data, regression_results, X, freqs, power, global_data):
    """Create multiple visualizations of the climate data."""
    sns.set_style("whitegrid")
    plt.rcParams['figure.figsize'] = [12, 6]
    plt.rcParams['font.size'] = 12
    
    # 1. Temperature Time Series with Trend
    plt.figure()
    plt.plot(data.index, data['TMAX'], label='Monthly Average Temperature', color='blue', alpha=0.6)
    plt.plot(data.index, regression_results.predict(X), 'r--', label='Linear Trend', linewidth=2)
    plt.title('Monthly Average Temperature with Linear Trend')
    plt.xlabel('Date')
    plt.ylabel('Temperature (°C)')
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join('visualizations', 'temperature_trend.png'))
    plt.close()
    
    # 2. Temperature Distribution
    plt.figure()
    sns.histplot(data=data['TMAX'], bins=30, kde=True)
    plt.title('Temperature Distribution')
    plt.xlabel('Temperature (°C)')
    plt.ylabel('Density')
    plt.tight_layout()
    plt.savefig(os.path.join('visualizations', 'temperature_distribution.png'))
    plt.close()
    
    # 3. FFT Power Spectrum
    plt.figure()
    positive_freq_mask = freqs > 0
    plt.plot(1/freqs[positive_freq_mask], power[positive_freq_mask], color='green')
    plt.title('Power Spectrum of Temperature Data')
    plt.xlabel('Period (months)')
    plt.ylabel('Power')
    plt.xscale('log')
    plt.tight_layout()
    plt.savefig(os.path.join('visualizations', 'power_spectrum.png'))
    plt.close()
    
    # 4. Seasonal Cycle
    plt.figure()
    monthly_avg = data.groupby(data.index.month)['TMAX'].mean()
    plt.plot(monthly_avg.index, monthly_avg.values, 'o-', color='purple', linewidth=2)
    plt.title('Average Seasonal Cycle')
    plt.xlabel('Month')
    plt.ylabel('Temperature (°C)')
    plt.xticks(range(1, 13))
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join('visualizations', 'seasonal_cycle.png'))
    plt.close()
    
    # 5. Global vs Local Temperature Comparison
    plt.figure()
    # Resample local data to yearly averages
    yearly_local = data['TMAX'].resample('YE').mean()
    # Normalize both datasets to have zero mean
    yearly_local_norm = yearly_local - yearly_local.mean()
    global_data_norm = global_data - global_data.mean()
    
    plt.plot(yearly_local_norm.index, yearly_local_norm.values, 
             'b-', label='Local Temperature (Normalized)', alpha=0.6)
    plt.plot(global_data_norm.index, global_data_norm.values, 
             'r-', label='Global Temperature (Normalized)', alpha=0.6)
    plt.title('Comparison of Local vs Global Temperature Trends')
    plt.xlabel('Year')
    plt.ylabel('Normalized Temperature Anomaly')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join('visualizations', 'global_vs_local.png'))
    plt.close()
    
    # Create animated temperature trend
    create_animated_temperature_trend(data, regression_results, X)

def main():
    # Create output directories
    create_output_directories()
    
    # Download and load data
    filename_ghcn, filename_global = download_climate_data()
    data, global_data = load_and_preprocess_data(filename_ghcn, filename_global)
    
    # Perform analysis
    regression_results, X = perform_linear_regression(data)
    freqs, power = perform_fft_analysis(data)
    
    # Create visualizations
    create_visualizations(data, regression_results, X, freqs, power, global_data)
    
    # Print summary statistics
    print("\nSummary Statistics:")
    print(data['TMAX'].describe())
    print("\nLinear Regression Results:")
    print(regression_results.summary())
    
    # Print global temperature statistics
    print("\nGlobal Temperature Statistics:")
    print(global_data.describe())
    
    print("\nOutput files have been saved in the following directories:")
    print("- data/: Raw data files")
    print("- visualizations/: Static plots")
    print("- animations/: Animated visualizations")

if __name__ == "__main__":
    main() 