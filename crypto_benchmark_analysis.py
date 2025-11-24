#!/usr/bin/env python3
"""
Cryptographic Benchmark Analysis Tool
Analyzes performance metrics from cryptographic algorithm benchmarks
and generates comprehensive visualization plots.
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import json
import glob
import os
from typing import List, Dict, Any

# Configuration
BENCHMARK_FILES = [
    "bench-20251120-131340.json",
    "bench-20251120-131356.json",
    "bench-20251120-131405.json",
    "bench-20251120-131417.json",
    "bench-20251120-131427.json"
]

OUTPUT_DIR = "plots"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Algorithm name normalization mapping
ALGORITHM_NORMALIZATION = {
    'rsa_2048': 'RSA',
    'rsa': 'RSA',
    'aes_256': 'AES',
    'aes': 'AES',
    'ecdsa_p256': 'ECDSA',
    'ecdsa': 'ECDSA',
    'kyber768': 'Kyber768',
    'dilithium3': 'Dilithium3',
    'sphincs_plus': 'SPHINCS+',
    'sphincs': 'SPHINCS+'
}

def normalize_algorithm_name(name: str) -> str:
    """Normalize algorithm names for consistency."""
    name_lower = name.lower()
    for key, value in ALGORITHM_NORMALIZATION.items():
        if key in name_lower:
            return value
    return name

def load_benchmark_data(file_paths: List[str]) -> pd.DataFrame:
    """
    Load and merge benchmark data from multiple JSON files.

    Args:
        file_paths: List of JSON file paths to load

    Returns:
        Merged DataFrame with all benchmark data
    """
    all_data = []

    for file_path in file_paths:
        if not os.path.exists(file_path):
            print(f"Warning: File {file_path} not found, skipping...")
            continue

        with open(file_path, 'r') as f:
            data = json.load(f)

        # Handle different JSON structures
        if isinstance(data, list):
            all_data.extend(data)
        elif isinstance(data, dict):
            # If it's a dict with results key
            if 'results' in data:
                all_data.extend(data['results'])
            # If it's a dict with benchmark data
            elif 'benchmarks' in data:
                all_data.extend(data['benchmarks'])
            else:
                all_data.append(data)

    if not all_data:
        raise ValueError("No benchmark data found in the provided files")

    # Convert to DataFrame
    df = pd.DataFrame(all_data)

    # Normalize algorithm names
    if 'algorithm' in df.columns:
        df['algorithm_normalized'] = df['algorithm'].apply(normalize_algorithm_name)
    elif 'algo' in df.columns:
        df['algorithm_normalized'] = df['algo'].apply(normalize_algorithm_name)

    return df

def plot_runtime_comparison(df: pd.DataFrame):
    """
    Plot 1: Runtime Comparison (Grouped Bar Chart)
    X-axis: Algorithm, Groups: Dataset size, Y-axis: Mean runtime (elapsed_s)
    """
    print("Generating Plot 1: Runtime Comparison...")

    # Filter for encryption operations
    encrypt_df = df[df['operation'] == 'encrypt'].copy()

    # Group by algorithm and dataset size
    grouped = encrypt_df.groupby(['algorithm_normalized', 'dataset_size'])['elapsed_s'].mean().reset_index()

    # Pivot for grouped bar chart
    pivot_data = grouped.pivot(index='algorithm_normalized', columns='dataset_size', values='elapsed_s')

    # Sort by mean runtime across all dataset sizes
    pivot_data['mean'] = pivot_data.mean(axis=1)
    pivot_data = pivot_data.sort_values('mean')
    pivot_data = pivot_data.drop('mean', axis=1)

    # Create plot
    fig, ax = plt.subplots(figsize=(12, 6))
    pivot_data.plot(kind='bar', ax=ax, width=0.8)

    ax.set_xlabel('Algorithm', fontsize=12, fontweight='bold')
    ax.set_ylabel('Mean Runtime (seconds)', fontsize=12, fontweight='bold')
    ax.set_title('Runtime Comparison Across Algorithms and Dataset Sizes',
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(title='Dataset Size', bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(axis='y', alpha=0.3, linestyle='--')

    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/01_runtime_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {OUTPUT_DIR}/01_runtime_comparison.png")

def plot_throughput_comparison(df: pd.DataFrame):
    """
    Plot 2: Throughput Comparison (Line Plot)
    X-axis: Dataset size, Y-axis: Throughput (MB/s), Hue: Algorithm
    """
    print("Generating Plot 2: Throughput Comparison...")

    # Filter for encryption operations
    encrypt_df = df[df['operation'] == 'encrypt'].copy()

    # Group by algorithm and dataset size
    grouped = encrypt_df.groupby(['algorithm_normalized', 'dataset_size'])['throughput_mb_s'].mean().reset_index()

    # Define dataset size order
    size_order = ['small', 'medium', 'large', 'mixed', 'big']
    grouped['dataset_size'] = pd.Categorical(grouped['dataset_size'], categories=size_order, ordered=True)
    grouped = grouped.sort_values('dataset_size')

    # Create plot
    fig, ax = plt.subplots(figsize=(12, 6))

    for algo in grouped['algorithm_normalized'].unique():
        algo_data = grouped[grouped['algorithm_normalized'] == algo]
        ax.plot(algo_data['dataset_size'], algo_data['throughput_mb_s'],
                marker='o', linewidth=2, markersize=8, label=algo)

    ax.set_xlabel('Dataset Size', fontsize=12, fontweight='bold')
    ax.set_ylabel('Throughput (MB/s)', fontsize=12, fontweight='bold')
    ax.set_title('Throughput Comparison Across Dataset Sizes',
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(title='Algorithm', bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(True, alpha=0.3, linestyle='--')

    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/02_throughput_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {OUTPUT_DIR}/02_throughput_comparison.png")

def plot_operation_breakdown(df: pd.DataFrame):
    """
    Plot 3: KeyGen vs Encrypt vs Decrypt Breakdown (Stacked Bar Chart)
    X-axis: Algorithm, Stacks: Time for keygen, encrypt, and decrypt
    """
    print("Generating Plot 3: Operation Breakdown...")

    # Group by algorithm and operation
    grouped = df.groupby(['algorithm_normalized', 'operation'])['elapsed_s'].mean().reset_index()

    # Pivot for stacked bar chart
    pivot_data = grouped.pivot(index='algorithm_normalized', columns='operation', values='elapsed_s')

    # Ensure all operations exist
    for op in ['keygen', 'encrypt', 'decrypt']:
        if op not in pivot_data.columns:
            pivot_data[op] = 0

    # Select only the three operations
    pivot_data = pivot_data[['keygen', 'encrypt', 'decrypt']]

    # Sort by total time
    pivot_data['total'] = pivot_data.sum(axis=1)
    pivot_data = pivot_data.sort_values('total', ascending=False)
    pivot_data = pivot_data.drop('total', axis=1)

    # Create plot
    fig, ax = plt.subplots(figsize=(12, 6))
    pivot_data.plot(kind='bar', stacked=True, ax=ax, width=0.7,
                    color=['#FF6B6B', '#4ECDC4', '#45B7D1'])

    ax.set_xlabel('Algorithm', fontsize=12, fontweight='bold')
    ax.set_ylabel('Mean Time (seconds)', fontsize=12, fontweight='bold')
    ax.set_title('Operation Time Breakdown: KeyGen vs Encrypt vs Decrypt',
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(title='Operation', labels=['KeyGen', 'Encrypt', 'Decrypt'])
    ax.grid(axis='y', alpha=0.3, linestyle='--')

    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/03_operation_breakdown.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {OUTPUT_DIR}/03_operation_breakdown.png")

def plot_memory_consumption(df: pd.DataFrame):
    """
    Plot 4: Memory Consumption (Bar Chart)
    X-axis: Algorithm, Y-axis: Mean RSS (MB), Hue: Dataset size
    """
    print("Generating Plot 4: Memory Consumption...")

    # Filter for encryption operations
    encrypt_df = df[df['operation'] == 'encrypt'].copy()

    # Group by algorithm and dataset size
    grouped = encrypt_df.groupby(['algorithm_normalized', 'dataset_size'])['rss_mb'].mean().reset_index()

    # Pivot for grouped bar chart
    pivot_data = grouped.pivot(index='algorithm_normalized', columns='dataset_size', values='rss_mb')

    # Sort by mean memory usage
    pivot_data['mean'] = pivot_data.mean(axis=1)
    pivot_data = pivot_data.sort_values('mean', ascending=False)
    pivot_data = pivot_data.drop('mean', axis=1)

    # Create plot
    fig, ax = plt.subplots(figsize=(12, 6))
    pivot_data.plot(kind='bar', ax=ax, width=0.8)

    ax.set_xlabel('Algorithm', fontsize=12, fontweight='bold')
    ax.set_ylabel('Mean Memory Usage (MB)', fontsize=12, fontweight='bold')
    ax.set_title('Memory Consumption Across Algorithms and Dataset Sizes',
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(title='Dataset Size', bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(axis='y', alpha=0.3, linestyle='--')

    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/04_memory_consumption.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {OUTPUT_DIR}/04_memory_consumption.png")

def plot_cpu_vs_runtime(df: pd.DataFrame):
    """
    Plot 5: CPU Usage vs Runtime (Scatter Plot)
    X-axis: CPU time, Y-axis: Elapsed time, Hue: Algorithm, Size: Operation
    """
    print("Generating Plot 5: CPU Usage vs Runtime...")

    # Create plot
    fig, ax = plt.subplots(figsize=(12, 8))

    algorithms = df['algorithm_normalized'].unique()
    operations = df['operation'].unique()

    # Color map for algorithms
    colors = plt.cm.tab10(np.linspace(0, 1, len(algorithms)))
    algo_color_map = dict(zip(algorithms, colors))

    # Size map for operations
    operation_size_map = {'keygen': 100, 'encrypt': 200, 'decrypt': 300}

    for algo in algorithms:
        algo_data = df[df['algorithm_normalized'] == algo]

        for op in operations:
            op_data = algo_data[algo_data['operation'] == op]
            if len(op_data) > 0:
                size = operation_size_map.get(op, 150)
                ax.scatter(op_data['cpu_time_s'], op_data['elapsed_s'],
                          c=[algo_color_map[algo]], s=size, alpha=0.6,
                          edgecolors='black', linewidth=0.5,
                          label=f'{algo} - {op}')

    ax.set_xlabel('CPU Time (seconds)', fontsize=12, fontweight='bold')
    ax.set_ylabel('Elapsed Time (seconds)', fontsize=12, fontweight='bold')
    ax.set_title('CPU Usage vs Runtime Efficiency',
                 fontsize=14, fontweight='bold', pad=20)

    # Create custom legend
    handles, labels = ax.get_legend_handles_labels()
    # Only show unique algorithm labels
    unique_labels = {}
    for h, l in zip(handles, labels):
        algo = l.split(' - ')[0]
        if algo not in unique_labels:
            unique_labels[algo] = h

    ax.legend(unique_labels.values(), unique_labels.keys(),
             title='Algorithm', bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(True, alpha=0.3, linestyle='--')

    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/05_cpu_vs_runtime.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {OUTPUT_DIR}/05_cpu_vs_runtime.png")

def plot_energy_consumption(df: pd.DataFrame):
    """
    Plot 6: Energy Consumption (Bar Chart)
    X-axis: Algorithm, Y-axis: Mean energy (J), Grouped by dataset size
    """
    print("Generating Plot 6: Energy Consumption...")

    # Filter for encryption operations
    encrypt_df = df[df['operation'] == 'encrypt'].copy()

    # Group by algorithm and dataset size
    grouped = encrypt_df.groupby(['algorithm_normalized', 'dataset_size'])['energy_j'].mean().reset_index()

    # Pivot for grouped bar chart
    pivot_data = grouped.pivot(index='algorithm_normalized', columns='dataset_size', values='energy_j')

    # Sort by mean energy consumption
    pivot_data['mean'] = pivot_data.mean(axis=1)
    pivot_data = pivot_data.sort_values('mean', ascending=False)
    pivot_data = pivot_data.drop('mean', axis=1)

    # Create plot
    fig, ax = plt.subplots(figsize=(12, 6))
    pivot_data.plot(kind='bar', ax=ax, width=0.8)

    ax.set_xlabel('Algorithm', fontsize=12, fontweight='bold')
    ax.set_ylabel('Mean Energy Consumption (Joules)', fontsize=12, fontweight='bold')
    ax.set_title('Energy Consumption Across Algorithms and Dataset Sizes',
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(title='Dataset Size', bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(axis='y', alpha=0.3, linestyle='--')

    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(f'{OUTPUT_DIR}/06_energy_consumption.png', dpi=300, bbox_inches='tight')
    plt.close()
    print(f"✓ Saved: {OUTPUT_DIR}/06_energy_consumption.png")

def generate_summary_statistics(df: pd.DataFrame):
    """Generate and save summary statistics."""
    print("\nGenerating summary statistics...")

    summary_file = f'{OUTPUT_DIR}/summary_statistics.txt'

    with open(summary_file, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("CRYPTOGRAPHIC BENCHMARK ANALYSIS - SUMMARY STATISTICS\n")
        f.write("=" * 80 + "\n\n")

        # Overall statistics
        f.write("Overall Dataset Statistics:\n")
        f.write("-" * 80 + "\n")
        f.write(f"Total benchmark runs: {len(df)}\n")
        f.write(f"Algorithms tested: {', '.join(df['algorithm_normalized'].unique())}\n")
        f.write(f"Dataset sizes: {', '.join(df['dataset_size'].unique())}\n")
        f.write(f"Operations: {', '.join(df['operation'].unique())}\n\n")

        # Runtime statistics by algorithm (encryption only)
        encrypt_df = df[df['operation'] == 'encrypt']
        f.write("Mean Encryption Runtime by Algorithm (seconds):\n")
        f.write("-" * 80 + "\n")
        runtime_stats = encrypt_df.groupby('algorithm_normalized')['elapsed_s'].agg(['mean', 'std', 'min', 'max'])
        f.write(runtime_stats.to_string())
        f.write("\n\n")

        # Throughput statistics
        f.write("Mean Throughput by Algorithm (MB/s):\n")
        f.write("-" * 80 + "\n")
        throughput_stats = encrypt_df.groupby('algorithm_normalized')['throughput_mb_s'].agg(['mean', 'std', 'min', 'max'])
        f.write(throughput_stats.to_string())
        f.write("\n\n")

        # Memory statistics
        f.write("Mean Memory Consumption by Algorithm (MB):\n")
        f.write("-" * 80 + "\n")
        memory_stats = encrypt_df.groupby('algorithm_normalized')['rss_mb'].agg(['mean', 'std', 'min', 'max'])
        f.write(memory_stats.to_string())
        f.write("\n\n")

        # Energy statistics
        f.write("Mean Energy Consumption by Algorithm (Joules):\n")
        f.write("-" * 80 + "\n")
        energy_stats = encrypt_df.groupby('algorithm_normalized')['energy_j'].agg(['mean', 'std', 'min', 'max'])
        f.write(energy_stats.to_string())
        f.write("\n\n")

        # Key insights
        f.write("Key Insights:\n")
        f.write("-" * 80 + "\n")
        fastest = runtime_stats['mean'].idxmin()
        slowest = runtime_stats['mean'].idxmax()
        f.write(f"• Fastest algorithm (encryption): {fastest}\n")
        f.write(f"• Slowest algorithm (encryption): {slowest}\n")

        most_efficient = throughput_stats['mean'].idxmax()
        f.write(f"• Highest throughput: {most_efficient}\n")

        lowest_memory = memory_stats['mean'].idxmin()
        highest_memory = memory_stats['mean'].idxmax()
        f.write(f"• Lowest memory consumption: {lowest_memory}\n")
        f.write(f"• Highest memory consumption: {highest_memory}\n")

        lowest_energy = energy_stats['mean'].idxmin()
        f.write(f"• Most energy efficient: {lowest_energy}\n")

    print(f"✓ Saved: {summary_file}")

def main():
    """Main execution function."""
    print("=" * 80)
    print("CRYPTOGRAPHIC BENCHMARK ANALYSIS TOOL")
    print("=" * 80)
    print()

    # Load data
    print("Loading benchmark data...")
    try:
        df = load_benchmark_data(BENCHMARK_FILES)
        print(f"✓ Loaded {len(df)} benchmark records")
        print(f"✓ Columns found: {', '.join(df.columns)}")
        print()
    except Exception as e:
        print(f"✗ Error loading data: {e}")
        return

    # Generate plots
    try:
        plot_runtime_comparison(df)
        plot_throughput_comparison(df)
        plot_operation_breakdown(df)
        plot_memory_consumption(df)
        plot_cpu_vs_runtime(df)
        plot_energy_consumption(df)
        generate_summary_statistics(df)

        print()
        print("=" * 80)
        print("✓ Analysis complete! All plots saved to", OUTPUT_DIR)
        print("=" * 80)

    except Exception as e:
        print(f"✗ Error generating plots: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
