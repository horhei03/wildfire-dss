# Wildfire Crew Extraction Warning System

**Bachelor's Thesis Project**
**Due Date:** April 5, 2025

## Overview

This project implements a deep learning-based decision support system for predicting wildfire danger to crew positions. Using ConvLSTM (Convolutional Long Short-Term Memory) networks, the system analyzes FARSITE wildfire simulation outputs to provide early warnings for crew extraction.

## System Architecture

### Data Pipeline
1. **FARSITE Output Parsing**: Parse flame length and spread rate rasters
2. **Label Generation**: Generate binary danger labels based on fire proximity
3. **Tensor Building**: Create spatiotemporal tensors for training
4. **Dataset Pipeline**: End-to-end data processing

### Model Architecture
- **Input**: 10 timesteps of flame length and spread rate (8km × 8km domain)
- **Architecture**: ConvLSTM layers (64 → 32 → 16 filters) + Dense layers
- **Output**: Binary danger predictions for each crew position
- **Prediction Horizon**: 5, 10, or 20 minutes ahead

### Evaluation Metrics
- Standard classification metrics (accuracy, precision, recall, F1)
- Safety-critical metrics (false negative rate, warning rate)
- Lead time analysis

## Project Structure

```
wildfire_dss/
├── data/                   # Data storage
├── models/                 # Trained models
├── src/                    # Source code
│   ├── preprocessing/      # Data preprocessing
│   ├── models/            # Model architectures
│   ├── training/          # Training utilities
│   ├── inference/         # Prediction
│   ├── evaluation/        # Metrics and evaluation
│   └── utils/             # Utility functions
├── app/                    # Streamlit web application
├── notebooks/             # Jupyter notebooks
├── tests/                 # Unit tests
├── configs/               # Configuration files
├── scripts/               # Command-line scripts
└── results/               # Output results
```

## Quick Start

### Installation

```bash
# Clone repository
git clone <your-repo-url>
cd wildfire_dss

# Create conda environment
conda env create -f environment.yml
conda activate wildfire_dss

# Or use pip
pip install -r requirements.txt

# Install package in editable mode
pip install -e .
```

### Data Preparation

```bash
# Generate training dataset from FARSITE outputs
python scripts/generate_dataset.py \
    --data-config configs/data_config.yaml \
    --crew-config configs/crew_positions.yaml \
    --output-dir data/processed
```

### Training

```bash
# Train ConvLSTM model
python scripts/train_model.py \
    --model-config configs/model_config.yaml \
    --training-config configs/training_config.yaml \
    --data-dir data/processed \
    --output-dir models/trained \
    --experiment-name baseline_v1
```

### Evaluation

```bash
# Evaluate trained model
python scripts/evaluate_model.py \
    --model-path models/trained/best_model.h5 \
    --model-config configs/model_config.yaml \
    --data-dir data/processed \
    --output-dir results/metrics
```

### Web Application

```bash
# Run Streamlit app
streamlit run app/streamlit_app.py
```

## Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# Access services
# - Streamlit app: http://localhost:8501
# - TensorBoard: http://localhost:6007
# - Jupyter Lab: http://localhost:8888
```

## Configuration

### Data Configuration (`configs/data_config.yaml`)
- Patch definitions (8 fuel types)
- Scenario specifications (wind speed/direction, fuel moisture)
- Spatial parameters (resolution, domain size)
- Danger criteria (buffer distance, flame threshold)

### Model Configuration (`configs/model_config.yaml`)
- ConvLSTM architecture parameters
- Dense layer configuration
- Regularization settings

### Training Configuration (`configs/training_config.yaml`)
- Training hyperparameters
- Callbacks (early stopping, learning rate reduction)
- Data split ratios

### Crew Positions (`configs/crew_positions.yaml`)
- Crew position coordinates
- Safety parameters
- Crew capabilities

## Development

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_model.py
```

### Code Quality

```bash
# Format code
black src/ tests/ scripts/

# Sort imports
isort src/ tests/ scripts/

# Lint code
flake8 src/ tests/ scripts/

# Type checking
mypy src/
```

## Research Questions

1. Can ConvLSTM effectively predict wildfire danger to crew positions?
2. What prediction horizon provides optimal balance between lead time and accuracy?
3. How does model performance vary across different fuel types and weather conditions?
4. What is the trade-off between false alarms and missed warnings?

## Key Features

- **Spatiotemporal Learning**: ConvLSTM captures fire spread dynamics
- **Multi-horizon Prediction**: 5, 10, 20-minute advance warnings
- **Safety Focus**: Minimizes false negatives (missed dangers)
- **Real-time Inference**: Fast prediction for operational deployment
- **Visualization Tools**: Interactive Streamlit dashboard

## Data Sources

- **FARSITE Simulations**: 8 patches × 6 scenarios = 48 simulations
- **Fuel Types**: Dense forest, shrubland, grassland, mixed
- **Weather Scenarios**: Varying wind speed, direction, fuel moisture
- **Domain**: 8km × 8km at 5m resolution (1600 × 1600 cells)

## Performance Targets

- **Recall > 0.95**: Catch at least 95% of actual dangers
- **Precision > 0.80**: Keep false alarms manageable
- **Lead Time**: 10+ minutes advance warning
- **Inference Speed**: < 1 second per prediction

## Timeline

- **Phase 1** (Jan-Feb): Data preprocessing and exploration
- **Phase 2** (Feb-Mar): Model development and training
- **Phase 3** (Mar): Evaluation and optimization
- **Phase 4** (Apr 1-5): Thesis writing and submission

## License

This project is part of a bachelor's thesis. All rights reserved.

## Contact

For questions or collaboration, please contact the project author.

## References

- FARSITE: Fire Area Simulator
- Shi et al. (2015): Convolutional LSTM Network
- Wildfire behavior modeling literature
