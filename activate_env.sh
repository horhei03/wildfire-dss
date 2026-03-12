#!/bin/bash
# Helper script to activate conda environment in VS Code terminal
# Usage: source activate_env.sh

source "C:/Users/horhe/miniconda3/etc/profile.d/conda.sh"
conda activate wildfire_dss

echo "✓ Activated conda environment: wildfire_dss"
python --version
