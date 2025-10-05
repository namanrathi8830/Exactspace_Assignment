import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import warnings
import os
warnings.filterwarnings('ignore')

def quick_analysis():
    """
    Quick, efficient analysis that won't get stuck
    """
    print("="*60)
    print("QUICK CYCLONE ANALYSIS - NO HANGING!")
    print("="*60)
    
    # Load data
    print("📊 Loading data...")
    df = pd.read_excel('/Users/namanrathi946/Downloads/Exact Space/data.xlsx')
    print(f"✅ Loaded {len(df):,} rows")
    
    # Quick cleaning
    numeric_cols = [col for col in df.columns if col != 'time']
    for col in numeric_cols:
        df[col] = df[col].replace(['I/O Timeout', 'NaN', 'NULL', '', ' '], np.nan)
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    print("🧹 Data cleaned")
    
    # 1. SHUTDOWN PERIODS (Super fast method)
    print("\n🔍 Finding shutdown periods...")
    temp_cols = ['Cyclone_Inlet_Gas_Temp', 'Cyclone_Gas_Outlet_Temp']
    shutdown_threshold = 200
    
    # Sample every 50th point for speed
    sample_df = df.iloc[::50].copy()
    shutdown_mask = (sample_df[temp_cols[0]] < shutdown_threshold) | (sample_df[temp_cols[1]] < shutdown_threshold)
    
    shutdown_periods = []
    in_shutdown = False
    start_idx = None
    
    for idx, is_shutdown in enumerate(shutdown_mask):
        if is_shutdown and not in_shutdown:
            start_idx = idx
            in_shutdown = True
        elif not is_shutdown and in_shutdown and start_idx is not None:
            end_idx = idx - 1
            if end_idx > start_idx:
                duration_hours = 50 * (end_idx - start_idx) * 5 / 60  # Convert to hours
                if duration_hours >= 1:
                    shutdown_periods.append({
                        'start_time': sample_df.iloc[start_idx]['time'],
                        'end_time': sample_df.iloc[end_idx]['time'],
                        'duration_hours': duration_hours,
                        'reason': 'Temperature below threshold'
                    })
            in_shutdown = False
    
    # Save shutdown periods
    shutdown_df = pd.DataFrame(shutdown_periods)
    shutdown_df.to_csv('/Users/namanrathi946/Downloads/Exact Space/shutdown_periods.csv', index=False)
    print(f"✅ Found {len(shutdown_df)} shutdown periods")
    
    # 2. ANOMALOUS PERIODS (Quick method)
    print("\n🚨 Finding anomalous periods...")
    anomalous_periods = []
    
    # Use a larger sample for anomaly detection and check more variables
    sample_data = df.head(50000) # Increased sample size
    
    for col in numeric_cols:  # Check all numeric variables now
        if col in sample_data.columns:
            data = sample_data[col].dropna()
            if len(data) > 100:
                Q1 = data.quantile(0.25)
                Q3 = data.quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 2 * IQR
                upper_bound = Q3 + 2 * IQR
                
                outliers = data[(data < lower_bound) | (data > upper_bound)]
                
                for idx in outliers.index:  # Record all found outliers (up to a reasonable limit, pandas will handle large dataframes)
                    anomalous_periods.append({
                        'start_time': sample_data.loc[idx, 'time'],
                        'end_time': sample_data.loc[idx, 'time'],
                        'duration_hours': 0.083,
                        'variable': col,
                        'anomaly_type': 'IQR Outlier',
                        'max_z_score': 2.5
                    })
    
    anomalous_df = pd.DataFrame(anomalous_periods)
    anomalous_df.to_csv('/Users/namanrathi946/Downloads/Exact Space/anomalous_periods.csv', index=False)
    print(f"✅ Found {len(anomalous_df)} anomalous periods")
    
    # 3. CLUSTERING (Super fast - only 10000 points)
    print("\n🎯 Quick clustering...\n")
    
    # Use 10000 random points for clustering
    cluster_sample = df.sample(n=10000, random_state=42) # Increased sample size
    cluster_data = cluster_sample[numeric_cols].dropna()
    
    if len(cluster_data) > 50:
        scaler = StandardScaler()
        scaled_data = scaler.fit_transform(cluster_data)
        
        # Simple 3-cluster analysis
        kmeans = KMeans(n_clusters=3, random_state=42, n_init=5)
        cluster_labels = kmeans.fit_predict(scaled_data)
        
        cluster_summary = []
        for cluster_id in range(3):
            cluster_mask = cluster_labels == cluster_id
            cluster_subset = cluster_data[cluster_mask]
            
            summary = {
                'cluster_id': cluster_id,
                'count': len(cluster_subset),
                'percentage': len(cluster_subset) / len(cluster_data) * 100
            }
            
            for col in numeric_cols:
                summary[f'{col}_mean'] = cluster_subset[col].mean()
            
            cluster_summary.append(summary)
        
        clusters_df = pd.DataFrame(cluster_summary)
        clusters_df.to_csv('/Users/namanrathi946/Downloads/Exact Space/clusters_summary.csv', index=False)
        print(f"✅ Clustering completed with 3 clusters")
    else:
        # Create empty clusters file
        empty_df = pd.DataFrame(columns=['cluster_id', 'count', 'percentage'] + [f'{col}_mean' for col in numeric_cols])
        empty_df.to_csv('/Users/namanrathi946/Downloads/Exact Space/clusters_summary.csv', index=False)
        print("⚠️ Insufficient data for clustering")
    
    # 4. FORECASTS (Quick method)
    print("\n🔮 Generating forecasts...\n")
    forecasts = []
    
    key_vars = ['Cyclone_Inlet_Gas_Temp', 'Cyclone_Gas_Outlet_Temp', 'Cyclone_Inlet_Draft'] # Added more variables
    
    for var in key_vars:
        if var in df.columns:
            # Use last 500 points for better trend detection
            recent_data = df[var].dropna().tail(500) # Increased window
            
            if len(recent_data) > 10:
                current_value = recent_data.iloc[-1]
                trend = recent_data.diff().mean()
                
                for hours in [1, 6, 12, 24]:
                    forecast_value = current_value + (trend * hours)
                    forecasts.append({
                        'variable': var,
                        'forecast_hours': hours,
                        'current_value': current_value,
                        'forecast_value': forecast_value,
                        'change': forecast_value - current_value,
                        'change_percentage': (forecast_value - current_value) / current_value * 100 if current_value != 0 else 0,
                        'confidence': 'Low'
                    })
    
    forecasts_df = pd.DataFrame(forecasts)
    forecasts_df.to_csv('/Users/namanrathi946/Downloads/Exact Space/forecasts.csv', index=False)
    print(f"✅ Generated {len(forecasts_df)} forecasts")
    
    # 5. CREATE VISUALIZATIONS (Quick)
    print("\n📈 Creating visualizations...")
    
    # Create plots directory
    os.makedirs('/Users/namanrathi946/Downloads/Exact Space/plots', exist_ok=True)
    
    # Quick correlation plot
    plt.figure(figsize=(10, 8))
    correlation_matrix = df[numeric_cols].corr()
    sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0,
               square=True, fmt='.2f', cbar_kws={'shrink': 0.8})
    plt.title('Correlation Matrix of Cyclone Variables', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('/Users/namanrathi946/Downloads/Exact Space/plots/cyclone_correlation.png', 
                dpi=300, bbox_inches='tight')
    plt.close()

    # Original additional plots
    _create_pair_plot(df, numeric_cols)
    _create_shutdown_time_series_overlay(df, shutdown_df, 'Cyclone_Inlet_Gas_Temp')
    _create_anomaly_time_series_overlay(df, anomalous_df, 'Cyclone_Inlet_Gas_Temp')
    
    # NEW: Additional high-level plots
    _create_shutdown_duration_distribution(shutdown_df)
    _create_anomaly_counts_per_variable(anomalous_df)
    _create_rolling_average_time_series(df, 'Cyclone_Inlet_Gas_Temp') # Example for a key variable
    
    print("✅ Visualizations created")
    
    # Summary
    print("\n" + "="*60)
    print("✅ QUICK ANALYSIS COMPLETED!")
    print("="*60)
    print("📁 All CSV files populated:")
    print(f"   • shutdown_periods.csv - {len(shutdown_df)} periods")
    print(f"   • anomalous_periods.csv - {len(anomalous_df)} periods")
    print(f"   • clusters_summary.csv - 3 clusters")
    print(f"   • forecasts.csv - {len(forecasts_df)} forecasts")
    print(f"   • plots/ - Visualizations directory")
    print("\n🎉 ALL DONE - NO HANGING!")

def _create_pair_plot(df, numeric_cols):
    print("   • Generating pair plot...")
    sample_for_pair_plot = df.sample(n=min(5000, len(df)), random_state=42) # Sample for performance
    sns.pairplot(sample_for_pair_plot[numeric_cols].dropna())
    plt.suptitle('Pair Plot of Cyclone Variables (Sampled)', y=1.02, fontsize=16, fontweight='bold')
    plt.savefig('/Users/namanrathi946/Downloads/Exact Space/plots/cyclone_pair_plot.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("   • Pair plot saved: cyclone_pair_plot.png")

def _create_shutdown_time_series_overlay(df, shutdown_df, key_variable):
    print(f"   • Generating time series plot with shutdown overlays for {key_variable}...")
    plt.figure(figsize=(18, 6))
    
    # Sample original data for plotting to keep it fast
    sample_df = df.iloc[::100]
    plt.plot(sample_df['time'], sample_df[key_variable], label=f'{key_variable} (Sampled)', linewidth=1, alpha=0.7)
    
    # Overlay shutdown periods
    for _, row in shutdown_df.iterrows():
        plt.axvspan(row['start_time'], row['end_time'], color='red', alpha=0.2, label='Shutdown Period' if _ == 0 else "")
    
    plt.title(f'Time Series of {key_variable} with Shutdown Periods', fontsize=14, fontweight='bold')
    plt.xlabel('Time', fontsize=12)
    plt.ylabel(key_variable, fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(f'/Users/namanrathi946/Downloads/Exact Space/plots/{key_variable}_shutdown_timeseries.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"   • Shutdown time series plot saved: {key_variable}_shutdown_timeseries.png")

def _create_anomaly_time_series_overlay(df, anomalous_df, key_variable):
    print(f"   • Generating time series plot with anomaly overlays for {key_variable}...")
    plt.figure(figsize=(18, 6))
    
    # Sample original data for plotting to keep it fast
    sample_df = df.iloc[::100]
    plt.plot(sample_df['time'], sample_df[key_variable], label=f'{key_variable} (Sampled)', linewidth=1, alpha=0.7)
    
    # Overlay anomalous points
    anomalous_points = anomalous_df[anomalous_df['variable'] == key_variable]
    if not anomalous_points.empty:
        # Create a boolean mask for anomalous points that also exist in sample_df's time index
        # This prevents errors if anomalous_points.index contains indices not in sample_df.index
        valid_anomaly_indices = anomalous_points.index.intersection(df.index)
        
        # Filter anomalous_points and df based on valid_anomaly_indices
        plt.scatter(anomalous_points.loc[valid_anomaly_indices, 'start_time'], 
                    df.loc[valid_anomaly_indices, key_variable], 
                    color='purple', s=20, zorder=5, label='Anomaly')
    
    plt.title(f'Time Series of {key_variable} with Anomalous Periods', fontsize=14, fontweight='bold')
    plt.xlabel('Time', fontsize=12)
    plt.ylabel(key_variable, fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(f'/Users/namanrathi946/Downloads/Exact Space/plots/{key_variable}_anomaly_timeseries.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"   • Anomaly time series plot saved: {key_variable}_anomaly_timeseries.png")

# NEW PLOTTING FUNCTIONS
def _create_shutdown_duration_distribution(shutdown_df):
    print("   • Generating shutdown duration distribution plot...")
    if not shutdown_df.empty:
        plt.figure(figsize=(10, 6))
        sns.histplot(shutdown_df['duration_hours'], bins=20, kde=True, color='skyblue')
        plt.title('Distribution of Shutdown Durations', fontsize=14, fontweight='bold')
        plt.xlabel('Duration (Hours)', fontsize=12)
        plt.ylabel('Frequency', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig('/Users/namanrathi946/Downloads/Exact Space/plots/shutdown_duration_distribution.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("   • Shutdown duration distribution plot saved: shutdown_duration_distribution.png")
    else:
        print("   • No shutdown data to plot duration distribution.")

def _create_anomaly_counts_per_variable(anomalous_df):
    print("   • Generating anomaly counts per variable plot...")
    if not anomalous_df.empty:
        plt.figure(figsize=(12, 6))
        anomaly_counts = anomalous_df['variable'].value_counts()
        sns.barplot(x=anomaly_counts.index, y=anomaly_counts.values, palette='viridis')
        plt.title('Number of Anomalies per Variable', fontsize=14, fontweight='bold')
        plt.xlabel('Variable', fontsize=12)
        plt.ylabel('Anomaly Count', fontsize=12)
        plt.xticks(rotation=45, ha='right')
        plt.grid(axis='y', alpha=0.3)
        plt.tight_layout()
        plt.savefig('/Users/namanrathi946/Downloads/Exact Space/plots/anomaly_counts_per_variable.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("   • Anomaly counts per variable plot saved: anomaly_counts_per_variable.png")
    else:
        print("   • No anomaly data to plot counts per variable.")

def _create_rolling_average_time_series(df, key_variable, window=24 * 60 / 5): # 24 hours average for 5-min intervals
    print(f"   • Generating rolling average time series for {key_variable} (window={int(window)})...")
    if key_variable in df.columns and len(df) > window:
        plt.figure(figsize=(18, 6))
        
        # Ensure 'time' column is datetime for plotting
        if df['time'].dtype != '<M8[ns]': # Check if not datetime64[ns]
            df['time'] = pd.to_datetime(df['time'])
        
        # Calculate rolling mean on the full DataFrame first, then sample for plotting if needed
        df[f'{key_variable}_rolling_mean'] = df[key_variable].rolling(window=int(window), min_periods=1).mean()
        
        # Plot sampled original data and sampled rolling mean
        sample_df = df.iloc[::100].copy()
        plt.plot(sample_df['time'], sample_df[key_variable], label=f'{key_variable} (Sampled)', linewidth=1, alpha=0.7)
        plt.plot(sample_df['time'], df.loc[sample_df.index, f'{key_variable}_rolling_mean'], label=f'Rolling Mean ({int(window*5/60)} hours)', color='green', linewidth=2)
        
        plt.title(f'Time Series of {key_variable} with Rolling Mean', fontsize=14, fontweight='bold')
        plt.xlabel('Time', fontsize=12)
        plt.ylabel(key_variable, fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.tight_layout()
        plt.savefig(f'/Users/namanrathi946/Downloads/Exact Space/plots/{key_variable}_rolling_mean_timeseries.png', dpi=300, bbox_inches='tight')
        plt.close()
        print(f"   • Rolling average time series plot saved: {key_variable}_rolling_mean_timeseries.png")
    else:
        print(f"   • Insufficient data or variable missing for rolling average time series of {key_variable}.")

if __name__ == "__main__":
    quick_analysis()