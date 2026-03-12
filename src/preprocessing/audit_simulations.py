#!/usr/bin/env python
"""
Comprehensive dataset validation tool for FARSITE simulation outputs.

Scans all 48 expected simulations (8 patches × 6 scenarios), verifies completeness,
and extracts metadata. Generates CSV report and JSON summary.

Usage:
    python src/preprocessing/audit_simulations.py
    python src/preprocessing/audit_simulations.py --data_root /path/to/DSS --verbose
"""

import os
import re
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from multiprocessing import Pool
from functools import partial
import warnings

import numpy as np
import pandas as pd
import rasterio
from rasterio.errors import RasterioIOError
from tqdm import tqdm

# Configuration
DATA_ROOT = "C:/Users/horhe/OneDrive/Documents/DSS"
OUTPUT_DIR = "C:/Users/horhe/OneDrive/Documents/DSS/wildfire_dss/data/raw"

EXPECTED_PATCHES = [
    "P1_darkforest",
    "P2_shrub",
    "P3_drygrass",
    "P4_forestshrub",
    "P5_mixedshrub",
    "P6_forestedslope",
    "P7_grassgrey",
    "P8_shrubgrass"
]

EXPECTED_SCENARIOS = [
    "ws12_wd90_dry",
    "ws12_wd270_dry",
    "ws12_wd270_extreme",
    "ws25_wd90_dry",
    "ws25_wd270_dry",
    "ws25_wd270_extreme"
]

REQUIRED_FILES = ["ArrivalTime", "FlameLength", "RateOfSpread", "SpreadDirection", "Perimeters.shp"]

logger = logging.getLogger(__name__)


def parse_scenario_name(scenario_name: str) -> Dict[str, any]:
    """
    Parse scenario name to extract wind speed, direction, and moisture condition.

    Args:
        scenario_name: Scenario folder name (e.g., "ws12_wd270_extreme")

    Returns:
        Dictionary with keys: wind_speed, wind_direction, moisture_condition

    Examples:
        >>> parse_scenario_name("ws12_wd90_dry")
        {'wind_speed': 12, 'wind_direction': 90, 'moisture_condition': 'dry'}

        >>> parse_scenario_name("ws25_wd270_extreme")
        {'wind_speed': 25, 'wind_direction': 270, 'moisture_condition': 'extreme'}
    """
    # Pattern: ws{speed}_wd{direction}_{moisture}
    # Also handles ws_25 format (with extra underscore)
    pattern = r'ws_?(\d+)_wd(\d+)_(dry|extreme)'
    match = re.search(pattern, scenario_name.lower())

    if not match:
        logger.warning(f"Could not parse scenario name: {scenario_name}")
        return {
            'wind_speed': None,
            'wind_direction': None,
            'moisture_condition': None
        }

    return {
        'wind_speed': int(match.group(1)),
        'wind_direction': int(match.group(2)),
        'moisture_condition': match.group(3)
    }


def find_file_with_pattern(directory: Path, pattern: str) -> Optional[Path]:
    """
    Robustly find files that may or may not have extensions.

    Tries multiple strategies:
    1. Exact match
    2. Match with .tif extension
    3. Glob with wildcard

    Args:
        directory: Directory to search in
        pattern: File pattern to search for (e.g., "ArrivalTime")

    Returns:
        Path to found file, or None if not found

    Examples:
        >>> find_file_with_pattern(Path("scenario_dir"), "ArrivalTime")
        Path("scenario_dir/ArrivalTime")

        >>> find_file_with_pattern(Path("scenario_dir"), "ArrivalTime")
        Path("scenario_dir/ArrivalTime.tif")
    """
    # Strategy 1: Exact match
    exact_path = directory / pattern
    if exact_path.exists():
        logger.debug(f"Found exact match: {exact_path}")
        return exact_path

    # Strategy 2: Try with .tif extension
    tif_path = directory / f"{pattern}.tif"
    if tif_path.exists():
        logger.debug(f"Found with .tif: {tif_path}")
        return tif_path

    # Strategy 3: Try with .tiff extension
    tiff_path = directory / f"{pattern}.tiff"
    if tiff_path.exists():
        logger.debug(f"Found with .tiff: {tiff_path}")
        return tiff_path

    # Strategy 4: Glob search (case-insensitive)
    try:
        matches = list(directory.glob(f"{pattern}*"))
        if matches:
            logger.debug(f"Found via glob: {matches[0]}")
            return matches[0]
    except Exception as e:
        logger.debug(f"Glob search failed: {e}")

    logger.debug(f"File not found: {pattern} in {directory}")
    return None


def scan_scenario(scenario_path: Path, data_root: str) -> Dict:
    """
    Scan a single scenario folder and extract metadata.

    Args:
        scenario_path: Path to scenario folder
        data_root: Root directory (for relative path calculation)

    Returns:
        Dictionary with scenario metadata and file status

    Examples:
        >>> scan_scenario(Path("DSS/P1_darkforest/Outputs/ws12_wd90_dry"), "DSS")
        {
            'patch_id': 'P1',
            'patch_name': 'darkforest',
            'scenario_id': 'ws12_wd90_dry',
            'wind_speed': 12,
            'wind_direction': 90,
            'moisture_condition': 'dry',
            'has_arrival_time': True,
            'has_flame_length': True,
            'has_rate_of_spread': True,
            'has_spread_direction': True,
            'has_perimeters': True,
            'arrival_time_size_mb': 10.2,
            'flame_length_size_mb': 10.2,
            'spatial_extent': 'POLYGON((...))',
            'num_timesteps': 120,
            'issues': 'None'
        }
    """
    issues = []
    result = {
        'patch_id': None,
        'patch_name': None,
        'scenario_id': None,
        'wind_speed': None,
        'wind_direction': None,
        'moisture_condition': None,
        'has_arrival_time': False,
        'has_flame_length': False,
        'has_rate_of_spread': False,
        'has_spread_direction': False,
        'has_perimeters': False,
        'arrival_time_size_mb': None,
        'flame_length_size_mb': None,
        'rate_of_spread_size_mb': None,
        'spread_direction_size_mb': None,
        'spatial_extent': None,
        'num_timesteps': None,
        'crs': None,
        'width': None,
        'height': None,
        'resolution': None,
        'issues': 'None'
    }

    try:
        # Parse patch info from path
        # Expected: .../P1_darkforest/Outputs/ws12_wd90_dry
        parts = scenario_path.parts

        # Find patch folder (contains underscore like "P1_darkforest")
        patch_folder = None
        for part in parts:
            if part.startswith('P') and '_' in part:
                patch_folder = part
                break

        if patch_folder:
            patch_split = patch_folder.split('_', 1)
            result['patch_id'] = patch_split[0]
            result['patch_name'] = patch_split[1] if len(patch_split) > 1 else ''
        else:
            issues.append("Could not parse patch from path")

        # Get scenario name from folder name
        result['scenario_id'] = scenario_path.name

        # Parse scenario parameters
        scenario_params = parse_scenario_name(result['scenario_id'])
        result['wind_speed'] = scenario_params['wind_speed']
        result['wind_direction'] = scenario_params['wind_direction']
        result['moisture_condition'] = scenario_params['moisture_condition']

        # Check for required files
        arrival_time_path = find_file_with_pattern(scenario_path, "ArrivalTime")
        flame_length_path = find_file_with_pattern(scenario_path, "FlameLength")
        rate_of_spread_path = find_file_with_pattern(scenario_path, "RateOfSpread")
        spread_direction_path = find_file_with_pattern(scenario_path, "SpreadDirection")
        perimeters_path = find_file_with_pattern(scenario_path, "Perimeters.shp")

        result['has_arrival_time'] = arrival_time_path is not None
        result['has_flame_length'] = flame_length_path is not None
        result['has_rate_of_spread'] = rate_of_spread_path is not None
        result['has_spread_direction'] = spread_direction_path is not None
        result['has_perimeters'] = perimeters_path is not None

        # Calculate file sizes
        if arrival_time_path and arrival_time_path.exists():
            result['arrival_time_size_mb'] = arrival_time_path.stat().st_size / (1024 * 1024)
        else:
            issues.append("Missing ArrivalTime")

        if flame_length_path and flame_length_path.exists():
            result['flame_length_size_mb'] = flame_length_path.stat().st_size / (1024 * 1024)
        else:
            issues.append("Missing FlameLength")

        if rate_of_spread_path and rate_of_spread_path.exists():
            result['rate_of_spread_size_mb'] = rate_of_spread_path.stat().st_size / (1024 * 1024)
        else:
            issues.append("Missing RateOfSpread")

        if spread_direction_path and spread_direction_path.exists():
            result['spread_direction_size_mb'] = spread_direction_path.stat().st_size / (1024 * 1024)
        else:
            issues.append("Missing SpreadDirection")

        if not perimeters_path:
            issues.append("Missing Perimeters.shp")

        # Read raster metadata (use ArrivalTime as reference)
        raster_path = arrival_time_path or flame_length_path or rate_of_spread_path

        if raster_path:
            try:
                with rasterio.open(raster_path) as src:
                    result['crs'] = str(src.crs) if src.crs else None
                    result['width'] = src.width
                    result['height'] = src.height
                    result['resolution'] = f"{src.res[0]:.2f}m"

                    # Get spatial extent as WKT
                    bounds = src.bounds
                    result['spatial_extent'] = (
                        f"POLYGON(({bounds.left} {bounds.bottom}, "
                        f"{bounds.right} {bounds.bottom}, "
                        f"{bounds.right} {bounds.top}, "
                        f"{bounds.left} {bounds.top}, "
                        f"{bounds.left} {bounds.bottom}))"
                    )

                    # Count unique timesteps from arrival time
                    if arrival_time_path == raster_path:
                        try:
                            data = src.read(1, masked=True)
                            valid_data = data.compressed()
                            if len(valid_data) > 0:
                                unique_times = np.unique(valid_data)
                                result['num_timesteps'] = len(unique_times)
                            else:
                                issues.append("No valid data in ArrivalTime")
                        except Exception as e:
                            logger.debug(f"Could not count timesteps: {e}")
                            issues.append("Failed to count timesteps")

                    # Verify expected CRS
                    if result['crs'] and result['crs'] != 'EPSG:25830':
                        issues.append(f"Unexpected CRS: {result['crs']}")

                    # Verify expected dimensions
                    if result['width'] != 1600 or result['height'] != 1600:
                        issues.append(f"Unexpected dimensions: {result['width']}×{result['height']}")

            except RasterioIOError as e:
                issues.append(f"Cannot read raster: {str(e)[:50]}")
            except Exception as e:
                logger.debug(f"Error reading raster metadata: {e}")
                issues.append(f"Raster error: {str(e)[:50]}")
        else:
            issues.append("No raster files found")

    except Exception as e:
        logger.error(f"Error scanning {scenario_path}: {e}")
        issues.append(f"Scan error: {str(e)[:100]}")

    # Set issues field
    result['issues'] = ', '.join(issues) if issues else 'None'

    return result


def audit_all_simulations(data_root: str, n_workers: int = 4) -> pd.DataFrame:
    """
    Audit all simulations in the dataset.

    Process:
    1. Iterate through expected patches
    2. For each patch, scan all scenarios in Outputs folder
    3. Use multiprocessing for parallel scanning
    4. Return DataFrame with all results

    Args:
        data_root: Root directory containing patch folders
        n_workers: Number of parallel workers (default: 4)

    Returns:
        DataFrame with one row per scenario

    Examples:
        >>> df = audit_all_simulations("C:/Users/horhe/OneDrive/Documents/DSS")
        >>> print(df.shape)
        (48, 20)

        >>> print(df['issues'].value_counts())
        None    45
        Missing Perimeters.shp    3
    """
    logger.info("Starting dataset audit...")
    logger.info(f"Data root: {data_root}")
    logger.info(f"Expected patches: {len(EXPECTED_PATCHES)}")
    logger.info(f"Expected scenarios per patch: {len(EXPECTED_SCENARIOS)}")
    logger.info(f"Total expected simulations: {len(EXPECTED_PATCHES) * len(EXPECTED_SCENARIOS)}")

    data_root_path = Path(data_root)

    if not data_root_path.exists():
        logger.error(f"Data root does not exist: {data_root}")
        raise FileNotFoundError(f"Data root not found: {data_root}")

    # Collect all scenario paths
    scenario_paths = []

    for patch_folder in EXPECTED_PATCHES:
        patch_path = data_root_path / patch_folder

        if not patch_path.exists():
            logger.warning(f"Patch folder not found: {patch_path}")
            continue

        outputs_path = patch_path / "Outputs"

        if not outputs_path.exists():
            logger.error(f"Outputs folder missing for {patch_folder}")
            continue

        # Find all scenario folders
        for scenario_folder in outputs_path.iterdir():
            if scenario_folder.is_dir():
                scenario_paths.append(scenario_folder)

    logger.info(f"Found {len(scenario_paths)} scenario folders to scan")

    # Scan scenarios in parallel
    results = []

    if n_workers > 1:
        logger.info(f"Scanning scenarios using {n_workers} workers...")
        scan_func = partial(scan_scenario, data_root=str(data_root_path))

        with Pool(n_workers) as pool:
            results = list(tqdm(
                pool.imap(scan_func, scenario_paths),
                total=len(scenario_paths),
                desc="Scanning scenarios"
            ))
    else:
        logger.info("Scanning scenarios sequentially...")
        for scenario_path in tqdm(scenario_paths, desc="Scanning scenarios"):
            result = scan_scenario(scenario_path, str(data_root_path))
            results.append(result)

    # Convert to DataFrame
    df = pd.DataFrame(results)

    # Sort by patch_id and scenario_id
    if not df.empty:
        df = df.sort_values(['patch_id', 'scenario_id']).reset_index(drop=True)

    logger.info(f"Audit complete. Scanned {len(df)} scenarios.")

    return df


def generate_summary(df: pd.DataFrame) -> Dict:
    """
    Generate summary statistics from audit results.

    Args:
        df: DataFrame with audit results

    Returns:
        Dictionary with summary statistics

    Examples:
        >>> summary = generate_summary(df)
        >>> print(summary['total_simulations'])
        48

        >>> print(summary['complete_simulations'])
        45
    """
    summary = {}

    # Basic counts
    summary['total_simulations'] = len(df)

    # Complete simulations (all 5 files present)
    complete_mask = (
        df['has_arrival_time'] &
        df['has_flame_length'] &
        df['has_rate_of_spread'] &
        df['has_spread_direction'] &
        df['has_perimeters']
    )
    summary['complete_simulations'] = int(complete_mask.sum())

    # Incomplete simulations
    incomplete_df = df[~complete_mask]
    incomplete_list = []

    for _, row in incomplete_df.iterrows():
        missing_files = []
        if not row['has_arrival_time']:
            missing_files.append('ArrivalTime')
        if not row['has_flame_length']:
            missing_files.append('FlameLength')
        if not row['has_rate_of_spread']:
            missing_files.append('RateOfSpread')
        if not row['has_spread_direction']:
            missing_files.append('SpreadDirection')
        if not row['has_perimeters']:
            missing_files.append('Perimeters.shp')

        incomplete_list.append({
            'patch': f"{row['patch_id']}_{row['patch_name']}",
            'scenario': row['scenario_id'],
            'missing_files': missing_files
        })

    summary['incomplete_simulations'] = incomplete_list

    # Scenarios per patch
    if 'patch_id' in df.columns:
        patch_counts = df['patch_id'].value_counts().to_dict()
        summary['scenarios_per_patch'] = {str(k): int(v) for k, v in patch_counts.items()}
    else:
        summary['scenarios_per_patch'] = {}

    # Total data size
    size_columns = [
        'arrival_time_size_mb',
        'flame_length_size_mb',
        'rate_of_spread_size_mb',
        'spread_direction_size_mb'
    ]

    total_size_mb = 0
    for col in size_columns:
        if col in df.columns:
            total_size_mb += df[col].sum(skipna=True)

    summary['total_data_size_gb'] = float(total_size_mb / 1024)

    # Issues detected
    summary['issues_detected'] = int((df['issues'] != 'None').sum())

    # Missing scenarios
    expected_combinations = set()
    for patch in EXPECTED_PATCHES:
        patch_id = patch.split('_')[0]
        for scenario in EXPECTED_SCENARIOS:
            expected_combinations.add(f"{patch_id}_{scenario}")

    found_combinations = set()
    for _, row in df.iterrows():
        found_combinations.add(f"{row['patch_id']}_{row['scenario_id']}")

    missing = expected_combinations - found_combinations
    summary['missing_scenarios'] = sorted(list(missing))

    # Wind speed distribution
    if 'wind_speed' in df.columns:
        wind_dist = df['wind_speed'].value_counts().to_dict()
        # Convert numpy int64 to regular int for JSON serialization
        summary['wind_speed_distribution'] = {int(k): int(v) for k, v in wind_dist.items() if pd.notna(k)}
    else:
        summary['wind_speed_distribution'] = {}

    # Moisture distribution
    if 'moisture_condition' in df.columns:
        moisture_dist = df['moisture_condition'].value_counts().to_dict()
        summary['moisture_distribution'] = {str(k): int(v) for k, v in moisture_dist.items() if pd.notna(k)}
    else:
        summary['moisture_distribution'] = {}

    # Average timesteps
    if 'num_timesteps' in df.columns:
        summary['avg_timesteps'] = float(df['num_timesteps'].mean(skipna=True))
    else:
        summary['avg_timesteps'] = None

    # Average file size
    if size_columns[0] in df.columns:
        avg_sizes = []
        for col in size_columns:
            avg_sizes.append(df[col].mean(skipna=True))
        summary['avg_file_size_mb'] = float(np.mean(avg_sizes))
    else:
        summary['avg_file_size_mb'] = None

    return summary


def main():
    """Main execution function."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Audit FARSITE simulation dataset",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Audit with default paths
  python src/preprocessing/audit_simulations.py

  # Specify custom paths
  python src/preprocessing/audit_simulations.py \\
      --data_root C:/path/to/DSS \\
      --output_dir C:/path/to/output

  # Enable verbose logging
  python src/preprocessing/audit_simulations.py --verbose

  # Use single worker (no multiprocessing)
  python src/preprocessing/audit_simulations.py --workers 1
        """
    )

    parser.add_argument(
        "--data_root",
        type=str,
        default=DATA_ROOT,
        help="Root directory containing patch folders"
    )

    parser.add_argument(
        "--output_dir",
        type=str,
        default=OUTPUT_DIR,
        help="Directory to save audit results"
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Number of parallel workers (default: 4)"
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )

    args = parser.parse_args()

    # Setup logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("audit.log"),
            logging.StreamHandler()
        ]
    )

    logger.info("="*70)
    logger.info("FARSITE SIMULATION AUDIT")
    logger.info("="*70)
    logger.info(f"Data root: {args.data_root}")
    logger.info(f"Output directory: {args.output_dir}")
    logger.info(f"Workers: {args.workers}")
    logger.info(f"Verbose: {args.verbose}")
    logger.info("")

    # Run audit
    try:
        df = audit_all_simulations(args.data_root, n_workers=args.workers)
    except Exception as e:
        logger.error(f"Audit failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

    # Create output directory if needed
    os.makedirs(args.output_dir, exist_ok=True)

    # Save CSV
    csv_path = os.path.join(args.output_dir, "simulation_audit.csv")
    df.to_csv(csv_path, index=False)
    logger.info(f"✅ Saved audit CSV to: {csv_path}")

    # Generate and save summary
    try:
        summary = generate_summary(df)
        json_path = os.path.join(args.output_dir, "audit_summary.json")
        with open(json_path, 'w') as f:
            json.dump(summary, f, indent=2)
        logger.info(f"✅ Saved summary JSON to: {json_path}")
    except Exception as e:
        logger.error(f"Failed to generate summary: {e}")
        import traceback
        traceback.print_exc()
        return 1

    # Print formatted report
    print("\n" + "="*70)
    print("FARSITE SIMULATION AUDIT REPORT")
    print("="*70)

    print(f"\n📊 Dataset Overview:")
    print(f"  Total Simulations Found: {summary['total_simulations']}")
    print(f"  Complete Simulations: {summary['complete_simulations']}")
    print(f"  Incomplete Simulations: {len(summary['incomplete_simulations'])}")
    print(f"  Total Data Size: {summary['total_data_size_gb']:.2f} GB")

    if summary['avg_timesteps'] is not None:
        print(f"  Average Timesteps: {summary['avg_timesteps']:.1f}")

    if summary['avg_file_size_mb'] is not None:
        print(f"  Average File Size: {summary['avg_file_size_mb']:.2f} MB")

    if summary['wind_speed_distribution']:
        print(f"\n🌬️  Wind Speed Distribution:")
        for ws, count in sorted(summary['wind_speed_distribution'].items()):
            print(f"  {ws} km/h: {count} scenarios")

    if summary['moisture_distribution']:
        print(f"\n💧 Moisture Condition Distribution:")
        for mc, count in sorted(summary['moisture_distribution'].items()):
            print(f"  {mc}: {count} scenarios")

    if summary['scenarios_per_patch']:
        print(f"\n📁 Scenarios per Patch:")
        for patch, count in sorted(summary['scenarios_per_patch'].items()):
            status = "✅" if count == 6 else "⚠️"
            print(f"  {status} {patch}: {count}/6 scenarios")

    if summary['issues_detected'] > 0:
        print(f"\n⚠️  Issues Detected: {summary['issues_detected']}")
        print("\nProblematic Scenarios:")
        issues_df = df[df['issues'] != 'None']
        for _, row in issues_df.head(20).iterrows():  # Limit to first 20
            print(f"  {row['patch_id']}_{row['patch_name']}/{row['scenario_id']}: {row['issues']}")

        if len(issues_df) > 20:
            print(f"  ... and {len(issues_df) - 20} more (see CSV for full list)")

    if summary['missing_scenarios']:
        print("\n❌ Missing Scenarios:")
        for missing in summary['missing_scenarios'][:10]:  # Limit to first 10
            print(f"  - {missing}")

        if len(summary['missing_scenarios']) > 10:
            print(f"  ... and {len(summary['missing_scenarios']) - 10} more")

    if summary['incomplete_simulations']:
        print("\n⚠️  Incomplete Simulations (missing files):")
        for incomplete in summary['incomplete_simulations'][:10]:  # Limit to first 10
            files_str = ', '.join(incomplete['missing_files'])
            print(f"  {incomplete['patch']}/{incomplete['scenario']}: {files_str}")

        if len(summary['incomplete_simulations']) > 10:
            print(f"  ... and {len(summary['incomplete_simulations']) - 10} more")

    print("\n✅ Audit complete!")
    print(f"\nResults saved to:")
    print(f"  📄 CSV: {csv_path}")
    print(f"  📋 Summary: {json_path}")
    print(f"  📝 Log: audit.log")
    print("="*70 + "\n")

    # Return exit code based on issues
    if summary['issues_detected'] > 0 or summary['missing_scenarios']:
        logger.warning("Audit completed with issues detected")
        return 1
    else:
        logger.info("Audit completed successfully - all simulations valid!")
        return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
