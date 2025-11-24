#!/usr/bin/env python3
"""
Benchmark Data Validation Tool
Validates JSON benchmark files before running analysis
"""

import json
import sys
from typing import List, Dict, Any, Tuple

REQUIRED_FIELDS = [
    'elapsed_s',
    'cpu_time_s',
    'throughput_mb_s',
    'rss_mb',
    'energy_j',
    'operation',
    'dataset_size'
]

ALGORITHM_FIELDS = ['algorithm', 'algo']  # At least one must exist

VALID_OPERATIONS = ['encrypt', 'decrypt', 'keygen']
VALID_DATASET_SIZES = ['small', 'medium', 'large', 'mixed', 'big']

def validate_file(file_path: str) -> Tuple[bool, List[str]]:
    """
    Validate a single JSON benchmark file.

    Args:
        file_path: Path to JSON file

    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = []

    # Check if file exists
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        return False, [f"File not found: {file_path}"]
    except json.JSONDecodeError as e:
        return False, [f"Invalid JSON format: {e}"]

    # Extract records
    records = []
    if isinstance(data, list):
        records = data
    elif isinstance(data, dict):
        if 'results' in data:
            records = data['results']
        elif 'benchmarks' in data:
            records = data['benchmarks']
        else:
            records = [data]

    if not records:
        return False, ["No benchmark records found"]

    # Validate each record
    for i, record in enumerate(records):
        record_errors = []

        # Check for algorithm field
        has_algo = any(field in record for field in ALGORITHM_FIELDS)
        if not has_algo:
            record_errors.append(f"Missing algorithm field (expected 'algorithm' or 'algo')")

        # Check required fields
        for field in REQUIRED_FIELDS:
            if field not in record:
                record_errors.append(f"Missing required field: {field}")
            else:
                # Validate data types
                if field in ['elapsed_s', 'cpu_time_s', 'throughput_mb_s', 'rss_mb', 'energy_j']:
                    if not isinstance(record[field], (int, float)):
                        record_errors.append(f"Field {field} must be numeric")
                    elif record[field] < 0:
                        record_errors.append(f"Field {field} cannot be negative")

                # Validate operation
                if field == 'operation':
                    if record[field] not in VALID_OPERATIONS:
                        record_errors.append(
                            f"Invalid operation '{record[field]}'. Must be one of: {', '.join(VALID_OPERATIONS)}"
                        )

                # Validate dataset size
                if field == 'dataset_size':
                    if record[field] not in VALID_DATASET_SIZES:
                        record_errors.append(
                            f"Invalid dataset_size '{record[field]}'. Expected: {', '.join(VALID_DATASET_SIZES)}"
                        )

        if record_errors:
            errors.append(f"Record {i + 1}: {', '.join(record_errors)}")

    is_valid = len(errors) == 0
    return is_valid, errors

def main():
    """Main validation function."""
    if len(sys.argv) < 2:
        print("Usage: python validate_benchmark_data.py <file1.json> [file2.json ...]")
        print("\nExample:")
        print("  python validate_benchmark_data.py bench-20251120-131340.json bench-20251120-131356.json")
        sys.exit(1)

    files = sys.argv[1:]
    all_valid = True

    print("=" * 80)
    print("BENCHMARK DATA VALIDATION")
    print("=" * 80)
    print()

    for file_path in files:
        print(f"Validating: {file_path}")
        is_valid, errors = validate_file(file_path)

        if is_valid:
            print(f"  ✓ Valid")
        else:
            print(f"  ✗ Invalid - {len(errors)} error(s):")
            for error in errors:
                print(f"    • {error}")
            all_valid = False
        print()

    print("=" * 80)
    if all_valid:
        print("✓ All files are valid!")
        print("You can now run: python crypto_benchmark_analysis.py")
    else:
        print("✗ Some files have validation errors. Please fix them before running analysis.")
        sys.exit(1)

if __name__ == "__main__":
    main()
