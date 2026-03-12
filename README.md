# 🔥 Wildfire Crew Extraction Warning System

**Deep Learning Decision Support System for Wildfire Safety**

[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.13+-orange.svg)](https://www.tensorflow.org/)
[![License](https://img.shields.io/badge/license-Academic-green.svg)]()

## 📋 Overview

This project implements an intelligent decision support system that predicts wildfire danger to firefighting crews using Convolutional Long Short-Term Memory (ConvLSTM) neural networks. By analyzing FARSITE wildfire simulation outputs, the system provides early warnings (5-20 minutes advance) for crew extraction, potentially saving lives.

**Bachelor's Thesis Project - Due April 5, 2025**

## ✨ Key Features

- 🧠 **Spatiotemporal Deep Learning**: ConvLSTM architecture captures fire spread dynamics
- ⏰ **Multi-Horizon Prediction**: 5, 10, and 20-minute advance warnings
- 🎯 **Safety-Focused**: Optimized to minimize false negatives (missed dangers)
- 🗺️ **Geospatial Analysis**: Processes 8km × 8km domains at 5m resolution
- 📊 **Interactive Dashboard**: Streamlit web interface for real-time monitoring
- 🐳 **Docker Ready**: Containerized deployment for easy setup

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone <repo-url>
cd wildfire_dss

# Option 1: Conda (recommended)
conda env create -f environment.yml
conda activate wildfire_dss

# Option 2: pip
pip install -r requirements.txt

# Install package
pip install -e .
```

### Validate Dataset

**Important: Run this first to verify your FARSITE data!**

```bash
# Audit all 48 simulations (8 patches × 6 scenarios)
python src/preprocessing/audit_simulations.py

# With custom paths
python src/preprocessing/audit_simulations.py \
    --data_root C:/path/to/DSS \
    --output_dir data/raw \
    --verbose

# View results
cat data/raw/simulation_audit.csv
cat data/raw/audit_summary.json
```

This will:
- ✅ Verify all required files exist
- 📊 Extract metadata (CRS, dimensions, timesteps)
- 🔍 Detect issues (missing files, wrong dimensions, corrupted data)
- 📄 Generate detailed CSV and JSON reports

See [AUDIT_USAGE.md](AUDIT_USAGE.md) for complete documentation.

### Generate Training Data

```bash
python scripts/generate_dataset.py \
    --data-config configs/data_config.yaml \
    --crew-config configs/crew_positions.yaml \
    --output-dir data/processed
```

### Train Model

```bash
python scripts/train_model.py \
    --model-config configs/model_config.yaml \
    --training-config configs/training_config.yaml \
    --data-dir data/processed \
    --output-dir models/trained
```

### Launch Web Interface

```bash
streamlit run app/streamlit_app.py
```

Access at: http://localhost:8501

## 📁 Project Structure

```
wildfire_dss/
├── data/                   # Data storage
│   ├── raw/               # FARSITE outputs
│   ├── processed/         # Training tensors
│   ├── landscapes/        # LCP files
│   └── crew_positions/    # Position configs
├── models/                # Trained models & checkpoints
├── src/                   # Source code
│   ├── preprocessing/     # Data pipeline
│   ├── models/           # ConvLSTM architecture
│   ├── training/         # Training utilities
│   ├── inference/        # Prediction engine
│   ├── evaluation/       # Metrics & analysis
│   └── utils/            # Helper functions
├── app/                   # Streamlit web app
├── notebooks/            # Jupyter notebooks
├── tests/                # Unit tests
├── configs/              # YAML configurations
├── scripts/              # CLI scripts
└── docs/                 # Documentation
```

## 🎯 Research Objectives

1. Develop ConvLSTM model for spatiotemporal wildfire danger prediction
2. Achieve >95% recall to minimize missed warnings
3. Evaluate performance across diverse fuel types and weather conditions
4. Demonstrate operational feasibility for real-world deployment

## 📊 Dataset

- **Patches**: 8 fuel types (forest, shrub, grass, mixed)
- **Scenarios**: 6 weather conditions (wind speed/direction, fuel moisture)
- **Simulations**: 48 total (8 patches × 6 scenarios)
- **Domain**: 8km × 8km at 5m resolution (1600 × 1600 cells)
- **Features**: Flame length, spread rate, fire arrival time

## 🏗️ Model Architecture

```
Input: (10 timesteps, 1600×1600 grid, 2 channels)
    ↓
ConvLSTM Layer (64 filters, 3×3 kernel)
    ↓
ConvLSTM Layer (32 filters, 3×3 kernel)
    ↓
ConvLSTM Layer (16 filters, 3×3 kernel)
    ↓
Global Average Pooling
    ↓
Dense Layer (128 units)
    ↓
Dense Layer (64 units)
    ↓
Output: (N crews, sigmoid)
```

## 📈 Performance Targets

| Metric | Target | Rationale |
|--------|--------|-----------|
| Recall | >0.95 | Must catch actual dangers |
| Precision | >0.80 | Manageable false alarms |
| F1 Score | >0.85 | Balanced performance |
| False Negative Rate | <0.05 | Safety critical |
| Inference Time | <1s | Real-time capable |

## 🔧 Configuration

Edit YAML files in `configs/`:

- **data_config.yaml**: Data sources, patches, scenarios
- **model_config.yaml**: Architecture parameters
- **training_config.yaml**: Training hyperparameters
- **crew_positions.yaml**: Crew locations

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest --cov=src tests/

# Run specific test
pytest tests/test_model.py
```

## 🐳 Docker Deployment

```bash
# Build and run
docker-compose up -d

# Access services
# - Streamlit: http://localhost:8501
# - TensorBoard: http://localhost:6007
# - Jupyter: http://localhost:8888
```

## 📚 Documentation

- [User Guide](docs/USER_GUIDE.md): Detailed usage instructions
- [Development Guide](docs/DEVELOPMENT.md): Contributing and development setup
- [API Documentation](docs/README.md): Full project documentation
- [FARSITE Parser Usage](FARSITE_PARSER_USAGE.md): Working with FARSITE outputs
- [Dataset Audit Tool](AUDIT_USAGE.md): Validating simulation completeness

## 🛣️ Roadmap

- [x] Project structure setup
- [x] Data preprocessing pipeline
- [x] ConvLSTM model implementation
- [x] Training infrastructure
- [x] Evaluation metrics
- [x] Streamlit dashboard
- [x] FARSITE parser implementation
- [x] Dataset audit tool
- [ ] FARSITE data validation (run audit)
- [ ] Dataset exploration and visualization
- [ ] Model training and tuning
- [ ] Comprehensive evaluation
- [ ] Thesis writing

## 📝 Citation

If you use this work, please cite:

```
@thesis{wildfire_dss_2025,
  title={Wildfire Crew Extraction Warning System using ConvLSTM},
  author={[Your Name]},
  year={2025},
  school={[Your University]}
}
```

## 📄 License

Academic use only. All rights reserved.

## 🙏 Acknowledgments

- FARSITE wildfire simulation system
- TensorFlow/Keras team
- Open-source geospatial community

## 📧 Contact

For questions or collaboration:
- Email: [your.email@university.edu]
- GitHub: [your-github-username]

---

**⚠️ Important**: This is a research prototype for academic purposes. Not intended for operational wildfire management without further validation and testing.
