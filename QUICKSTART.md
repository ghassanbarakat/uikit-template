# Quick Start Guide - Cryptographic Benchmark Analysis

Get started analyzing your cryptographic benchmark data in 3 simple steps!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- pandas (data processing)
- matplotlib (plotting)
- numpy (numerical operations)

## Step 2: Prepare Your Data

Place your benchmark JSON files in the project directory:
- `bench-20251120-131340.json`
- `bench-20251120-131356.json`
- `bench-20251120-131405.json`
- `bench-20251120-131417.json`
- `bench-20251120-131427.json`

**Don't have the files yet?** Check `sample_benchmark_format.json` to see the expected format.

### Validate Your Data (Optional but Recommended)

Before running the analysis, verify your JSON files are correctly formatted:

```bash
python validate_benchmark_data.py bench-*.json
```

This will check:
- ✓ All required fields are present
- ✓ Data types are correct
- ✓ Values are valid
- ✓ JSON structure is proper

## Step 3: Run the Analysis

```bash
python crypto_benchmark_analysis.py
```

### What You'll Get

The script will generate a `plots/` directory containing:

1. **01_runtime_comparison.png** - Which algorithm is fastest?
2. **02_throughput_comparison.png** - How does performance scale?
3. **03_operation_breakdown.png** - KeyGen vs Encrypt vs Decrypt time
4. **04_memory_consumption.png** - Memory usage analysis
5. **05_cpu_vs_runtime.png** - CPU efficiency visualization
6. **06_energy_consumption.png** - Energy consumption comparison
7. **summary_statistics.txt** - Detailed numerical analysis

### Sample Output

```
================================================================================
CRYPTOGRAPHIC BENCHMARK ANALYSIS TOOL
================================================================================

Loading benchmark data...
✓ Loaded 450 benchmark records
✓ Columns found: algorithm, operation, dataset_size, elapsed_s, ...

Generating Plot 1: Runtime Comparison...
✓ Saved: plots/01_runtime_comparison.png

Generating Plot 2: Throughput Comparison...
✓ Saved: plots/02_throughput_comparison.png

Generating Plot 3: Operation Breakdown...
✓ Saved: plots/03_operation_breakdown.png

Generating Plot 4: Memory Consumption...
✓ Saved: plots/04_memory_consumption.png

Generating Plot 5: CPU Usage vs Runtime...
✓ Saved: plots/05_cpu_vs_runtime.png

Generating Plot 6: Energy Consumption...
✓ Saved: plots/06_energy_consumption.png

Generating summary statistics...
✓ Saved: plots/summary_statistics.txt

================================================================================
✓ Analysis complete! All plots saved to plots
================================================================================
```

## Troubleshooting

### Files Not Found?
```
Warning: File bench-20251120-131340.json not found, skipping...
```
**Solution**: Make sure your JSON files are in the same directory as the script.

### Validation Errors?
```
✗ Invalid - Missing required field: elapsed_s
```
**Solution**: Check `sample_benchmark_format.json` and ensure your files have all required fields.

### Import Errors?
```
ModuleNotFoundError: No module named 'pandas'
```
**Solution**: Run `pip install -r requirements.txt`

## Next Steps

After generating the plots:

1. **Review the visualizations** - Open the PNG files in `plots/` directory
2. **Read the summary statistics** - Check `plots/summary_statistics.txt` for detailed metrics
3. **Interpret the results** - See `BENCHMARK_ANALYSIS_README.md` for guidance on what each plot reveals

## Key Questions Answered by the Analysis

- **Which algorithm is fastest?** → Plot 1: Runtime Comparison
- **Which has best throughput?** → Plot 2: Throughput Comparison
- **What's the bottleneck?** → Plot 3: Operation Breakdown
- **Memory requirements?** → Plot 4: Memory Consumption
- **CPU efficiency?** → Plot 5: CPU vs Runtime
- **Energy consumption?** → Plot 6: Energy Analysis

## Customization

Need to analyze different files? Edit `crypto_benchmark_analysis.py`:

```python
BENCHMARK_FILES = [
    "your_file_1.json",
    "your_file_2.json",
    # Add more files here
]
```

## Support

For detailed documentation, see:
- `BENCHMARK_ANALYSIS_README.md` - Full documentation
- `sample_benchmark_format.json` - Example data format
- `validate_benchmark_data.py` - Data validation tool

## File Structure

```
.
├── crypto_benchmark_analysis.py    # Main analysis script
├── validate_benchmark_data.py      # Data validation tool
├── requirements.txt                # Python dependencies
├── BENCHMARK_ANALYSIS_README.md    # Full documentation
├── QUICKSTART.md                   # This file
├── sample_benchmark_format.json    # Example data format
├── bench-*.json                    # Your benchmark data files
└── plots/                          # Generated plots (created automatically)
    ├── 01_runtime_comparison.png
    ├── 02_throughput_comparison.png
    ├── 03_operation_breakdown.png
    ├── 04_memory_consumption.png
    ├── 05_cpu_vs_runtime.png
    ├── 06_energy_consumption.png
    └── summary_statistics.txt
```

Happy analyzing! 📊
