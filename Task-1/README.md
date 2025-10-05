# Comprehensive Data Analysis of an Industrial Cyclone System

## Project Overview

This project provides a comprehensive data analysis of an industrial cyclone system. The analysis covers data preparation, exploratory data analysis (EDA), identification of shutdown periods, anomaly detection, clustering analysis to identify operational patterns, and short-term forecasting of key sensor variables. The goal is to extract actionable insights from the sensor data collected over a 3.5-year period.

## Dataset

The analysis is based on a dataset from an industrial cyclone system.

* **Source File**: `data.xlsx`
* **Time Period**: January 1, 2017 to August 7, 2020
* **Sampling Frequency**: 5-minute intervals
* **Total Records**: 377,719
* **Variables**: 6 sensor measurements + 1 timestamp column
  * `Cyclone_Inlet_Gas_Temp`: Temperature of gas entering the cyclone
  * `Cyclone_Material_Temp`: Temperature of material in the cyclone
  * `Cyclone_Outlet_Gas_draft`: Gas draft at cyclone outlet
  * `Cyclone_cone_draft`: Draft pressure in cyclone cone
  * `Cyclone_Gas_Outlet_Temp`: Temperature of gas exiting the cyclone
  * `Cyclone_Inlet_Draft`: Draft pressure at cyclone inlet

## Analysis Script

The core analysis is performed by the `quick_analysis.py` Python script. This script is optimized for performance on large datasets, incorporating sampling techniques for computationally intensive tasks like clustering and anomaly detection, and generates all the necessary outputs.

## Setup and Execution

### 1. Prerequisites

* Python 3.x installed
* `pip` (Python package installer) installed

### 2. Install Dependencies

Navigate to the project directory in your terminal and install the required Python libraries using the `requirements.txt` file:

```bash
cd "/Users/namanrathi946/Downloads/Exact Space"
pip install -r requirements.txt
```

### 3. Run the Analysis

Execute the `quick_analysis.py` script from your terminal:

```bash
python "/Users/namanrathi946/Downloads/Exact Space/quick_analysis.py"
```

This script will:
* Load and clean the `data.xlsx` file
* Identify shutdown periods and save them to `shutdown_periods.csv`
* Detect anomalous periods and save them to `anomalous_periods.csv`
* Perform clustering analysis and save a summary to `clusters_summary.csv`
* Generate short-term forecasts and save them to `forecasts.csv`
* Create various visualizations and save them as PNG images in the `plots/` directory

## Generated Outputs

### Processed Data & Analysis Results (CSV Files)

* **`cyclone_data_processed.csv`**: The cleaned and preprocessed version of the original dataset

* **`shutdown_periods.csv`**: A CSV file detailing identified shutdown periods, including start time, end time, duration, and reason
  * Example: `2017-03-22 01:40:00,2017-03-22 21:40:00,20.0,Temperature below threshold`

* **`anomalous_periods.csv`**: A CSV file listing detected anomalous periods, including start time, end time, duration, affected variable, anomaly type, and max Z-score
  * Example: `2017-01-23 05:20:00,2017-01-23 05:20:00,0.083,Cyclone_Inlet_Gas_Temp,IQR Outlier,3.0`

* **`clusters_summary.csv`**: A summary of the clustering analysis, showing cluster IDs, counts, percentages, and mean values for each sensor variable within each cluster

* **`forecasts.csv`**: Short-term forecasts for key sensor variables, including forecast horizons, current values, predicted values, and calculated changes

### Visualizations (plots/ directory)

The `plots/` directory contains the following PNG image files:

* `cyclone_distributions.png`: Histograms showing the distribution of each sensor variable
* `cyclone_boxplots.png`: Box plots for each sensor variable, useful for outlier detection
* `cyclone_correlation.png`: A heatmap illustrating the correlation matrix between all numeric sensor variables
* `cyclone_timeseries.png`: Time series plots for all sensor variables (sampled for readability)
* `cyclone_pair_plot.png`: A grid of scatter plots for all pairwise relationships between sensor variables
* `Cyclone_Inlet_Gas_Temp_shutdown_timeseries.png`: Time series plot with identified shutdown periods highlighted
* `Cyclone_Inlet_Gas_Temp_anomaly_timeseries.png`: Time series plot with detected anomalous points marked
* `shutdown_duration_distribution.png`: Histogram showing the distribution of shutdown durations
* `anomaly_counts_per_variable.png`: Bar plot showing the number of anomalies detected for each sensor variable
* `Cyclone_Inlet_Gas_Temp_rolling_mean_timeseries.png`: Time series plot with an overlaid rolling average to show trends

### Documentation & Reports

* **`Task1_DataPreparation_Report.md`**: A comprehensive Markdown report detailing the findings, statistical analysis, and recommendations
* **`Task1_Verification_Checklist.md`**: A checklist outlining the completion status of various project components
* **`README.md`**: This file, providing an overview and instructions for the project

## Project Structure

After running the analysis, your project directory should contain:

```
/Your_Project_Directory/
├── data.xlsx
├── quick_analysis.py
├── requirements.txt
├── README.md
├── Task1_DataPreparation_Report.md
├── Task1_Verification_Checklist.md
├── cyclone_data_processed.csv
├── shutdown_periods.csv
├── anomalous_periods.csv
├── clusters_summary.csv
├── forecasts.csv
└── plots/
    ├── cyclone_distributions.png
    ├── cyclone_boxplots.png
    ├── cyclone_correlation.png
    ├── cyclone_timeseries.png
    ├── cyclone_pair_plot.png
    ├── Cyclone_Inlet_Gas_Temp_shutdown_timeseries.png
    ├── Cyclone_Inlet_Gas_Temp_anomaly_timeseries.png
    ├── shutdown_duration_distribution.png
    ├── anomaly_counts_per_variable.png
    └── Cyclone_Inlet_Gas_Temp_rolling_mean_timeseries.png
```

## Key Features

* **Data Cleaning**: Automated handling of missing values and data quality issues
* **Shutdown Detection**: Identifies operational shutdown periods based on temperature thresholds
* **Anomaly Detection**: Uses statistical methods (IQR and Z-score) to detect unusual patterns
* **Clustering Analysis**: Groups similar operational states using K-Means clustering
* **Time Series Forecasting**: Generates short-term predictions for key sensor variables
* **Comprehensive Visualization**: Produces multiple plots for different aspects of the analysis

## Troubleshooting

If you encounter any issues:

1. Ensure all dependencies are installed: `pip install -r requirements.txt`
2. Verify that `data.xlsx` exists in the project directory
3. Check that you have write permissions in the project directory
4. Ensure sufficient disk space for generating plots and CSV files

## Contact & Support

For questions or issues related to this analysis, please refer to the detailed report in `Task1_DataPreparation_Report.md`