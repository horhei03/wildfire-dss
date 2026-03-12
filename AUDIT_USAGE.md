# Dataset Audit Tool Usage Guide

## Overview

The `audit_simulations.py` tool performs comprehensive validation of all FARSITE simulation outputs. It scans all 48 expected simulations (8 patches × 6 scenarios), verifies file completeness, extracts metadata, and generates detailed reports.

## Quick Start

### Basic Usage

```bash
# From project root
cd C:/Users/horhe/OneDrive/Documents/DSS/wildfire_dss

# Run audit with default settings
python src/preprocessing/audit_simulations.py
```

This will:
1. Scan all simulations in `C:/Users/horhe/OneDrive/Documents/DSS/`
2. Generate `data/raw/simulation_audit.csv`
3. Generate `data/raw/audit_summary.json`
4. Create `audit.log`
5. Print formatted report to console

### Custom Paths

```bash
# Specify custom data location
python src/preprocessing/audit_simulations.py \
    --data_root "D:/MyData/DSS" \
    --output_dir "C:/AuditResults"
```

### Verbose Mode

```bash
# Enable detailed debug logging
python src/preprocessing/audit_simulations.py --verbose
```

### Single-threaded Mode

```bash
# Disable multiprocessing (useful for debugging)
python src/preprocessing/audit_simulations.py --workers 1
```

## Expected Dataset Structure

The tool expects the following structure:

```
DSS/
├── P1_darkforest/
│   └── Outputs/
│       ├── ws12_wd90_dry/
│       │   ├── ArrivalTime (or ArrivalTime.tif)
│       │   ├── FlameLength
│       │   ├── RateOfSpread
│       │   ├── SpreadDirection
│       │   └── Perimeters.shp (.dbf, .prj, .shx)
│       ├── ws12_wd270_dry/
│       ├── ws12_wd270_extreme/
│       ├── ws25_wd90_dry/
│       ├── ws25_wd270_dry/
│       └── ws25_wd270_extreme/
├── P2_shrub/
│   └── Outputs/
│       └── ... (6 scenarios)
├── P3_drygrass/
├── P4_forestshrub/
├── P5_mixedshrub/
├── P6_forestedslope/
├── P7_grassgrey/
└── P8_shrubgrass/
```

**Total expected:** 8 patches × 6 scenarios = 48 simulations

## Output Files

### 1. simulation_audit.csv

Comprehensive CSV with one row per scenario found.

**Columns:**
- `patch_id` - Patch identifier (P1-P8)
- `patch_name` - Patch name (e.g., "darkforest")
- `scenario_id` - Scenario name (e.g., "ws12_wd90_dry")
- `wind_speed` - Wind speed in km/h (12 or 25)
- `wind_direction` - Wind direction in degrees (90 or 270)
- `moisture_condition` - "dry" or "extreme"
- `has_arrival_time` - Boolean
- `has_flame_length` - Boolean
- `has_rate_of_spread` - Boolean
- `has_spread_direction` - Boolean
- `has_perimeters` - Boolean
- `arrival_time_size_mb` - File size in MB
- `flame_length_size_mb` - File size in MB
- `rate_of_spread_size_mb` - File size in MB
- `spread_direction_size_mb` - File size in MB
- `spatial_extent` - WKT polygon of raster bounds
- `num_timesteps` - Number of unique arrival times
- `crs` - Coordinate reference system (expected: EPSG:25830)
- `width` - Raster width in pixels (expected: 1600)
- `height` - Raster height in pixels (expected: 1600)
- `resolution` - Spatial resolution (expected: 5.00m)
- `issues` - Comma-separated list of issues, or "None"

**Example rows:**

| patch_id | scenario_id | wind_speed | has_arrival_time | issues |
|----------|-------------|------------|------------------|---------|
| P1 | ws12_wd90_dry | 12 | True | None |
| P2 | ws25_wd270_extreme | 25 | True | Missing Perimeters.shp |

### 2. audit_summary.json

High-level statistics in JSON format.

**Structure:**
```json
{
  "total_simulations": 48,
  "complete_simulations": 45,
  "incomplete_simulations": [
    {
      "patch": "P2_shrub",
      "scenario": "ws12_wd90_dry",
      "missing_files": ["Perimeters.shp"]
    }
  ],
  "scenarios_per_patch": {
    "P1": 6,
    "P2": 5,
    "P3": 6
  },
  "total_data_size_gb": 12.5,
  "issues_detected": 3,
  "missing_scenarios": [
    "P2_ws12_wd270_dry"
  ],
  "wind_speed_distribution": {
    "12": 24,
    "25": 24
  },
  "moisture_distribution": {
    "dry": 32,
    "extreme": 16
  },
  "avg_timesteps": 118.5,
  "avg_file_size_mb": 10.2
}
```

### 3. audit.log

Detailed log file with timestamps and debug information.

## Console Report

The tool prints a formatted report like this:

```
======================================================================
FARSITE SIMULATION AUDIT REPORT
======================================================================

📊 Dataset Overview:
  Total Simulations Found: 48
  Complete Simulations: 45
  Incomplete Simulations: 3
  Total Data Size: 12.50 GB
  Average Timesteps: 118.5
  Average File Size: 10.20 MB

🌬️  Wind Speed Distribution:
  12 km/h: 24 scenarios
  25 km/h: 24 scenarios

💧 Moisture Condition Distribution:
  dry: 32 scenarios
  extreme: 16 scenarios

📁 Scenarios per Patch:
  ✅ P1: 6/6 scenarios
  ⚠️  P2: 5/6 scenarios
  ✅ P3: 6/6 scenarios
  ...

⚠️  Issues Detected: 3

Problematic Scenarios:
  P2_shrub/ws12_wd90_dry: Missing Perimeters.shp
  P5_mixedshrub/ws25_wd270_extreme: Unexpected dimensions: 1500×1500
  P7_grassgrey/ws12_wd270_dry: Cannot read raster: Permission denied

❌ Missing Scenarios:
  - P2_ws12_wd270_dry

⚠️  Incomplete Simulations (missing files):
  P2_shrub/ws12_wd90_dry: Perimeters.shp

✅ Audit complete!

Results saved to:
  📄 CSV: C:/Users/horhe/.../simulation_audit.csv
  📋 Summary: C:/Users/horhe/.../audit_summary.json
  📝 Log: audit.log
======================================================================
```

## Common Issues Detected

### 1. Missing Files
- **Issue:** Required file not found
- **Example:** `Missing Perimeters.shp`
- **Action:** Check if file was generated by FARSITE

### 2. Unexpected Dimensions
- **Issue:** Raster is not 1600×1600 pixels
- **Example:** `Unexpected dimensions: 1500×1500`
- **Action:** Verify FARSITE export settings

### 3. Unexpected CRS
- **Issue:** CRS is not EPSG:25830
- **Example:** `Unexpected CRS: EPSG:4326`
- **Action:** Re-project rasters or check FARSITE projection settings

### 4. Cannot Read Raster
- **Issue:** File is corrupted or inaccessible
- **Example:** `Cannot read raster: Invalid dataset`
- **Action:** Try re-exporting from FARSITE

### 5. Missing Scenarios
- **Issue:** Expected scenario folder not found
- **Example:** Missing `P2_ws12_wd270_dry`
- **Action:** Run missing simulation in FARSITE

## Programmatic Usage

### Python Script

```python
from src.preprocessing import audit_all_simulations, generate_summary

# Run audit
df = audit_all_simulations("C:/Users/horhe/OneDrive/Documents/DSS")

# Check results
print(f"Found {len(df)} scenarios")
print(f"Complete: {df[df['issues'] == 'None'].shape[0]}")

# Get summary
summary = generate_summary(df)
print(f"Missing scenarios: {len(summary['missing_scenarios'])}")

# Filter problematic scenarios
problems = df[df['issues'] != 'None']
print(problems[['patch_id', 'scenario_id', 'issues']])

# Check specific patch
p1_scenarios = df[df['patch_id'] == 'P1']
print(f"P1 has {len(p1_scenarios)} scenarios")
```

### Jupyter Notebook

```python
import pandas as pd
import json

# Load results
df = pd.read_csv("data/raw/simulation_audit.csv")

with open("data/raw/audit_summary.json") as f:
    summary = json.load(f)

# Analyze
print(f"Total data size: {summary['total_data_size_gb']:.2f} GB")
print(f"\nWind speed distribution:")
print(summary['wind_speed_distribution'])

# Visualize
import matplotlib.pyplot as plt

df.groupby('patch_id')['has_arrival_time'].sum().plot(kind='bar')
plt.title("Scenarios with ArrivalTime by Patch")
plt.ylabel("Count")
plt.show()
```

## Validation Checks

The audit performs these validations:

1. ✅ **File Existence** - All 5 required files present
2. ✅ **File Readability** - Rasters can be opened with rasterio
3. ✅ **CRS Verification** - CRS is EPSG:25830
4. ✅ **Dimension Check** - Rasters are 1600×1600
5. ✅ **Resolution Check** - Spatial resolution is 5m
6. ✅ **Data Validity** - Rasters contain valid data
7. ✅ **Metadata Parsing** - Scenario names parse correctly

## Performance

- **Sequential (1 worker):** ~3-5 minutes for 48 scenarios
- **Parallel (4 workers):** ~1-2 minutes for 48 scenarios
- **Memory usage:** ~500MB peak

## Troubleshooting

### Issue: "Data root does not exist"

**Cause:** Incorrect path to DSS folder

**Solution:**
```bash
# Check your actual path
ls "C:/Users/horhe/OneDrive/Documents/DSS"

# Use correct path
python src/preprocessing/audit_simulations.py \
    --data_root "C:/Users/horhe/OneDrive/Documents/DSS"
```

### Issue: "Outputs folder missing for P1_darkforest"

**Cause:** Missing or misnamed Outputs subfolder

**Solution:** Check folder structure:
```bash
# Should exist:
ls "C:/Users/horhe/OneDrive/Documents/DSS/P1_darkforest/Outputs"
```

### Issue: Multiprocessing errors on Windows

**Cause:** Windows multiprocessing limitations

**Solution:** Use single worker mode:
```bash
python src/preprocessing/audit_simulations.py --workers 1
```

### Issue: Permission denied reading files

**Cause:** Files are open in another program or locked

**Solution:**
1. Close FARSITE and any file viewers
2. Check file permissions
3. Try running as administrator (if necessary)

## Integration with Pipeline

After running the audit:

1. **Review Results**
   ```bash
   # Check for issues
   grep -v "None" data/raw/simulation_audit.csv
   ```

2. **Fix Issues**
   - Re-run missing simulations in FARSITE
   - Re-export corrupted files
   - Fix file naming/structure

3. **Proceed with Pipeline**
   ```bash
   # Once audit is clean, proceed to data processing
   python scripts/test_farsite_parser.py
   jupyter lab notebooks/01_explore_farsite_outputs.ipynb
   ```

## Command-Line Arguments

```
usage: audit_simulations.py [-h] [--data_root DATA_ROOT]
                            [--output_dir OUTPUT_DIR]
                            [--workers WORKERS]
                            [--verbose]

Audit FARSITE simulation dataset

optional arguments:
  -h, --help            show this help message and exit
  --data_root DATA_ROOT
                        Root directory containing patch folders
  --output_dir OUTPUT_DIR
                        Directory to save audit results
  --workers WORKERS     Number of parallel workers (default: 4)
  --verbose            Enable verbose logging
```

## Exit Codes

- `0` - Audit successful, no issues found
- `1` - Audit completed but issues detected

Use in scripts:
```bash
if python src/preprocessing/audit_simulations.py; then
    echo "Dataset is clean!"
    python scripts/run_pipeline.py
else
    echo "Issues detected, fix before proceeding"
    exit 1
fi
```

## Best Practices

1. **Run Early** - Audit dataset before starting any processing
2. **Re-run After Changes** - Audit again if you re-export from FARSITE
3. **Version Control Results** - Commit audit CSVs for reproducibility
4. **Monitor Over Time** - Compare audits to track dataset changes
5. **Use in CI/CD** - Add audit as data validation step

## Next Steps

After a successful audit:

1. Explore data with [`01_explore_farsite_outputs.ipynb`](notebooks/01_explore_farsite_outputs.ipynb)
2. Test parser with [`test_farsite_parser.py`](scripts/test_farsite_parser.py)
3. Generate labels with `label_generator.py`
4. Build training tensors with `tensor_builder.py`
5. Train model with `train.py`
