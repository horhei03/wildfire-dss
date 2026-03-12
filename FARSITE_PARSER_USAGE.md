# FARSITE Parser Usage Guide

## Quick Start

### 1. Parse a Single Scenario

```python
from src.preprocessing.farsite_parser import FARSITEParser

# Initialize parser for a specific scenario
parser = FARSITEParser(
    "C:/Users/horhe/OneDrive/Documents/DSS/malaga_files/P1_darkforest/Outputs/ws12_wd90_dry"
)

# View parser info
print(parser)
# Output: FARSITEParser(P1_darkforest, ws12_wd90_dry: WS=12km/h, WD=90°, dry)

# Get metadata
metadata = parser.get_metadata()
print(f"Wind: {metadata['wind_speed']} km/h @ {metadata['wind_direction']}°")
print(f"Resolution: {metadata['resolution']}")
print(f"Dimensions: {metadata['width']} x {metadata['height']}")
```

### 2. Load Individual Data Layers

```python
# Load arrival time
arrival_time, arrival_meta = parser.load_arrival_time()
print(f"Arrival time shape: {arrival_time.shape}")
print(f"Min arrival: {np.nanmin(arrival_time):.1f} minutes")
print(f"Max arrival: {np.nanmax(arrival_time):.1f} minutes")

# Load flame length
flame_length, flame_meta = parser.load_flame_length()
print(f"Flame length shape: {flame_length.shape}")
print(f"Max flame length: {np.nanmax(flame_length):.2f} m")

# Load rate of spread
spread_rate, spread_meta = parser.load_rate_of_spread()
print(f"Rate of spread shape: {spread_rate.shape}")
print(f"Max spread rate: {np.nanmax(spread_rate):.2f} m/min")

# Load spread direction
spread_dir, dir_meta = parser.load_spread_direction()
print(f"Spread direction shape: {spread_dir.shape}")

# Load perimeters (shapefile)
perimeters = parser.load_perimeters()
if perimeters is not None:
    print(f"Number of perimeters: {len(perimeters)}")
    print(perimeters.head())
```

### 3. Load All Data at Once

```python
# Get everything
data = parser.get_all_data()

# Access data
if data['flame_length'] is not None:
    flame_length, flame_meta = data['flame_length']
    print(f"Flame length loaded: {flame_length.shape}")

if data['arrival_time'] is not None:
    arrival, arrival_meta = data['arrival_time']
    print(f"Arrival time loaded: {arrival.shape}")

metadata = data['metadata']
print(f"Scenario: {metadata['scenario_id']}")
```

### 4. Load All Scenarios

```python
from src.preprocessing.farsite_parser import load_all_scenarios

# Load all patches and scenarios
parsers = load_all_scenarios(
    "C:/Users/horhe/OneDrive/Documents/DSS/malaga_files"
)

print(f"Loaded {len(parsers)} scenarios total")

# Iterate through parsers
for scenario_id, parser in parsers.items():
    print(f"{scenario_id}: {parser}")
    metadata = parser.get_metadata()
    print(f"  Wind: {metadata['wind_speed']} km/h @ {metadata['wind_direction']}°")
```

### 5. Load Specific Patches/Scenarios

```python
# Load only P1 and P2 patches
parsers = load_all_scenarios(
    "C:/Users/horhe/OneDrive/Documents/DSS/malaga_files",
    patches=["P1", "P2"]
)

# Load only dry conditions
dry_scenarios = ["ws12_wd90_dry", "ws12_wd270_dry", "ws25_wd90_dry", "ws25_wd270_dry"]
parsers = load_all_scenarios(
    "C:/Users/horhe/OneDrive/Documents/DSS/malaga_files",
    scenarios=dry_scenarios
)

# Combine filters
parsers = load_all_scenarios(
    "C:/Users/horhe/OneDrive/Documents/DSS/malaga_files",
    patches=["P1", "P2", "P3"],
    scenarios=["ws12_wd90_dry", "ws25_wd270_extreme"]
)
```

## Data Structure

Your data is organized as:

```
malaga_files/
├── P1_darkforest/
│   └── Outputs/
│       ├── ws12_wd90_dry/
│       │   ├── ArrivalTime      (or ArrivalTime.tif)
│       │   ├── FlameLength
│       │   ├── RateOfSpread
│       │   ├── SpreadDirection
│       │   └── Perimeters.shp (.dbf, .prj, .shx)
│       ├── ws12_wd270_dry/
│       └── ... (6 scenarios per patch)
├── P2_shrub/
├── P3_drygrass/
└── ... (8 patches total)
```

## Key Features

### Robust File Discovery

The parser handles files with or without `.tif` extensions:

```python
# Works with all these:
# - ArrivalTime.tif
# - ArrivalTime
# - ArrivalTime.tiff
```

### Automatic NoData Masking

NoData values are automatically detected and masked as `np.nan`:

```python
arrival, _ = parser.load_arrival_time()
# NoData values are now NaN
valid_data = arrival[~np.isnan(arrival)]
```

### Scenario Name Parsing

Automatically extracts wind speed, direction, and moisture:

```python
from src.preprocessing.farsite_parser import parse_scenario_name

params = parse_scenario_name("ws25_wd270_extreme")
print(params)
# {'wind_speed': 25, 'wind_direction': 270, 'moisture_condition': 'extreme'}
```

### Caching

Data is cached after first load:

```python
parser = FARSITEParser("path/to/scenario")

# First call - loads from disk
flame1, _ = parser.load_flame_length()

# Second call - uses cached data (fast)
flame2, _ = parser.load_flame_length()

# Clear cache if needed
parser.clear_cache()
```

## Testing

Run the test script to verify everything works:

```bash
python scripts/test_farsite_parser.py
```

This will:
1. Test loading a single scenario
2. Test loading all scenarios
3. Test loading specific patches/scenarios
4. Show comprehensive output for debugging

## Error Handling

The parser provides clear error messages:

```python
try:
    parser = FARSITEParser("wrong/path")
except FileNotFoundError as e:
    print(e)
    # Clear message with suggestions

try:
    data, meta = parser.load_flame_length()
except FileNotFoundError as e:
    print(e)
    # Lists expected filenames and available files
```

## Integration with Pipeline

Use with the dataset pipeline:

```python
from src.preprocessing.farsite_parser import load_all_scenarios

# Load all scenarios
parsers = load_all_scenarios(
    "C:/Users/horhe/OneDrive/Documents/DSS/malaga_files"
)

# Process each scenario
for scenario_id, parser in parsers.items():
    # Get data
    flame_length, _ = parser.load_flame_length()
    spread_rate, _ = parser.load_rate_of_spread()

    # Generate labels (see label_generator.py)
    # Build tensors (see tensor_builder.py)
    # ...

    # Clear cache to save memory
    parser.clear_cache()
```

## Available Metadata

```python
metadata = parser.get_metadata()

# Returns dictionary with:
{
    'patch_id': 'P1',
    'patch_name': 'darkforest',
    'scenario_name': 'ws12_wd90_dry',
    'scenario_id': 'P1_ws12_wd90_dry',
    'wind_speed': 12,
    'wind_direction': 90,
    'moisture_condition': 'dry',
    'crs': 'EPSG:25830',
    'bounds': (west, south, east, north),
    'resolution': (5.0, 5.0),  # meters
    'width': 1600,
    'height': 1600,
    'num_timesteps': 120,
    'scenario_dir': 'full/path/to/scenario'
}
```

## Tips

1. **Use caching wisely**: Data is cached automatically, but clear it if processing many scenarios to avoid memory issues

2. **Check for None**: Perimeters may not exist for all scenarios, always check:
   ```python
   perimeters = parser.load_perimeters()
   if perimeters is not None:
       # Use perimeters
   ```

3. **Handle NaN values**: All rasters have NoData masked as NaN:
   ```python
   data, _ = parser.load_flame_length()
   max_flame = np.nanmax(data)  # Use np.nanmax, not np.max
   ```

4. **Batch processing**: Use `load_all_scenarios()` for efficient batch processing

5. **CRS warnings**: Parser expects EPSG:25830. If you get CRS warnings, check your data projection

## Next Steps

1. Test the parser with your data:
   ```bash
   python scripts/test_farsite_parser.py
   ```

2. Create visualizations (see `notebooks/01_explore_farsite_outputs.ipynb`)

3. Generate labels (see `src/preprocessing/label_generator.py`)

4. Build training tensors (see `src/preprocessing/tensor_builder.py`)
