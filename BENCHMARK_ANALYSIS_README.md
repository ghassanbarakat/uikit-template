# Cryptographic Benchmark Analysis Tool

A comprehensive Python tool for analyzing and visualizing cryptographic algorithm performance benchmarks across multiple algorithms (AES, RSA, ECDSA, Kyber768, Dilithium3, SPHINCS+) and dataset sizes.

## Features

This tool generates 6 key performance visualization plots:

### 1. Runtime Comparison (Grouped Bar Chart)
- **X-axis**: Algorithm
- **Groups**: Dataset size (small, medium, large, mixed, big)
- **Y-axis**: Mean runtime (elapsed_s) for encryption
- **Insight**: Identifies slowest/fastest algorithms across different dataset sizes

### 2. Throughput Comparison (Line Plot)
- **X-axis**: Dataset size
- **Y-axis**: Throughput in MB/s (throughput_mb_s)
- **Hue**: Algorithm
- **Insight**: Industry-standard normalization of performance showing data processing efficiency

### 3. KeyGen vs Encrypt vs Decrypt Breakdown (Stacked Bar Chart)
- **X-axis**: Algorithm
- **Stacks**: Time for keygen, encrypt, and decrypt operations
- **Insight**: Identifies whether encryption or key generation dominates total time

### 4. Memory Consumption (Bar Chart)
- **X-axis**: Algorithm
- **Y-axis**: Mean RSS memory usage (MB) for encryption
- **Hue**: Dataset size
- **Insight**: Shows memory scalability and suitability for mobile/embedded systems

### 5. CPU Usage vs Runtime (Scatter Plot)
- **X-axis**: Mean CPU time (cpu_time_s)
- **Y-axis**: Mean elapsed time (elapsed_s)
- **Hue**: Algorithm
- **Size/Shape**: Operation type (encrypt, decrypt, keygen)
- **Insight**: Reveals efficiency trade-offs between CPU utilization and wall-clock time

### 6. Energy Consumption (Bar Chart)
- **X-axis**: Algorithm
- **Y-axis**: Mean energy consumption (energy_j) for encryption
- **Groups**: Dataset size
- **Insight**: Highlights energy efficiency critical for battery-powered and green computing

## Requirements

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Dependencies:
- pandas >= 2.0.0
- matplotlib >= 3.7.0
- numpy >= 1.24.0

## Benchmark Data Format

The tool expects JSON files with the following structure:

### Option 1: Array of benchmark records
```json
[
  {
    "algorithm": "aes_256",
    "operation": "encrypt",
    "dataset_size": "small",
    "elapsed_s": 0.125,
    "cpu_time_s": 0.123,
    "throughput_mb_s": 80.5,
    "rss_mb": 45.2,
    "energy_j": 1.25
  },
  ...
]
```

### Option 2: Object with results key
```json
{
  "results": [
    {
      "algorithm": "rsa_2048",
      "operation": "keygen",
      "dataset_size": "medium",
      "elapsed_s": 2.5,
      "cpu_time_s": 2.48,
      "throughput_mb_s": 10.2,
      "rss_mb": 128.5,
      "energy_j": 5.75
    },
    ...
  ]
}
```

### Required Fields
Each benchmark record must contain:
- `algorithm` or `algo`: Algorithm name (e.g., "aes_256", "rsa_2048", "ecdsa_p256")
- `operation`: Operation type ("encrypt", "decrypt", "keygen")
- `dataset_size`: Size category ("small", "medium", "large", "mixed", "big")
- `elapsed_s`: Wall-clock elapsed time in seconds
- `cpu_time_s`: CPU time in seconds
- `throughput_mb_s`: Throughput in megabytes per second
- `rss_mb`: Resident Set Size (memory) in megabytes
- `energy_j`: Energy consumption in joules

## Usage

### Step 1: Place your benchmark JSON files in the project directory

Ensure the following files are present:
- `bench-20251120-131340.json`
- `bench-20251120-131356.json`
- `bench-20251120-131405.json`
- `bench-20251120-131417.json`
- `bench-20251120-131427.json`

### Step 2: Run the analysis script

```bash
python crypto_benchmark_analysis.py
```

### Step 3: View the results

All plots will be saved in the `plots/` directory:
- `01_runtime_comparison.png`
- `02_throughput_comparison.png`
- `03_operation_breakdown.png`
- `04_memory_consumption.png`
- `05_cpu_vs_runtime.png`
- `06_energy_consumption.png`
- `summary_statistics.txt`

## Customization

### Modifying Input Files

Edit the `BENCHMARK_FILES` list in `crypto_benchmark_analysis.py`:

```python
BENCHMARK_FILES = [
    "your_benchmark_file_1.json",
    "your_benchmark_file_2.json",
    # Add more files as needed
]
```

### Changing Output Directory

Modify the `OUTPUT_DIR` variable:

```python
OUTPUT_DIR = "your_custom_directory"
```

### Algorithm Name Normalization

The tool automatically normalizes algorithm names for consistency. You can customize this in the `ALGORITHM_NORMALIZATION` dictionary:

```python
ALGORITHM_NORMALIZATION = {
    'rsa_2048': 'RSA',
    'aes_256': 'AES',
    # Add custom mappings here
}
```

## Output Examples

### Sample Console Output
```
================================================================================
CRYPTOGRAPHIC BENCHMARK ANALYSIS TOOL
================================================================================

Loading benchmark data...
✓ Loaded 450 benchmark records
✓ Columns found: algorithm, operation, dataset_size, elapsed_s, cpu_time_s, ...

Generating Plot 1: Runtime Comparison...
✓ Saved: plots/01_runtime_comparison.png

Generating Plot 2: Throughput Comparison...
✓ Saved: plots/02_throughput_comparison.png

...

✓ Analysis complete! All plots saved to plots
```

### Summary Statistics

The tool generates a `summary_statistics.txt` file containing:
- Total benchmark runs
- Algorithms tested
- Dataset sizes analyzed
- Mean runtime, throughput, memory, and energy consumption by algorithm
- Key insights (fastest/slowest algorithms, most efficient, etc.)

## Key Insights from Analysis

Based on the generated plots, you can answer questions such as:

1. **Which algorithm is fastest for large datasets?** (Plot 1)
2. **How does throughput scale with dataset size?** (Plot 2)
3. **Is key generation or encryption the bottleneck?** (Plot 3)
4. **Which algorithms are suitable for embedded systems?** (Plot 4 - memory analysis)
5. **Which algorithms have the best CPU efficiency?** (Plot 5)
6. **Which algorithms consume the least energy?** (Plot 6)

## Supported Algorithms

- **AES** (Advanced Encryption Standard)
- **RSA** (Rivest-Shamir-Adleman)
- **ECDSA** (Elliptic Curve Digital Signature Algorithm)
- **Kyber768** (Post-quantum key encapsulation)
- **Dilithium3** (Post-quantum digital signature)
- **SPHINCS+** (Stateless hash-based signature scheme)

## Dataset Sizes

- **small**: Small datasets (< 1 MB)
- **medium**: Medium datasets (1-10 MB)
- **large**: Large datasets (10-100 MB)
- **mixed**: Mixed workload datasets
- **big**: Very large datasets (> 100 MB)

## Troubleshooting

### Missing Files Error
```
Warning: File bench-20251120-131340.json not found, skipping...
```
**Solution**: Ensure all benchmark JSON files are in the project directory.

### Missing Columns Error
```
KeyError: 'elapsed_s'
```
**Solution**: Verify your JSON files contain all required fields listed in the "Required Fields" section.

### No Data Found
```
ValueError: No benchmark data found in the provided files
```
**Solution**: Check that your JSON files are properly formatted and contain benchmark data.

## License

This tool is provided as-is for analyzing cryptographic benchmark data.

## Contributing

To add new plot types or analysis features:
1. Add a new plotting function following the existing pattern
2. Call it from the `main()` function
3. Update this README with the new visualization details
