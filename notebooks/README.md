# Jupyter Notebooks

This directory contains Jupyter notebooks for exploratory data analysis and model development.

## Notebooks

1. **01_explore_farsite_outputs.ipynb**: Explore FARSITE simulation outputs
   - Load and visualize flame length and spread rate data
   - Analyze spatial and temporal patterns
   - Summary statistics across patches and scenarios

2. **02_label_generation.ipynb**: Generate training labels
   - Define danger criteria
   - Compute distance to fire front
   - Generate binary danger labels for crew positions
   - Visualize danger zones

3. **03_model_training.ipynb**: Interactive model training
   - Build and compile ConvLSTM model
   - Train on prepared dataset
   - Monitor training progress
   - Visualize learning curves

4. **04_model_evaluation.ipynb**: Model evaluation and analysis
   - Load trained model
   - Compute performance metrics
   - Analyze errors and failure cases
   - Generate visualizations for thesis

## Running Notebooks

### Launch Jupyter Lab

```bash
jupyter lab
```

### Launch from Docker

```bash
docker-compose up jupyter
```

Access at: http://localhost:8888

## Best Practices

- Save outputs and figures to `results/` directory
- Use relative paths from notebook location
- Document experiments with markdown cells
- Clear outputs before committing to git

## Notebook Dependencies

Make sure the environment is activated:

```bash
conda activate wildfire_dss
```

Or in the notebook:

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd().parent))
```
