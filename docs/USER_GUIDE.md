# User Guide: Wildfire Crew Extraction Warning System

## Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Data Preparation](#data-preparation)
4. [Training a Model](#training-a-model)
5. [Evaluating Performance](#evaluating-performance)
6. [Using the Web Interface](#using-the-web-interface)
7. [Troubleshooting](#troubleshooting)

---

## Introduction

The Wildfire Crew Extraction Warning System uses deep learning to predict when wildfire crews are in danger and need to evacuate. The system analyzes fire simulation data to provide advance warnings.

### Key Concepts

- **Prediction Horizon**: How far ahead the system predicts (5, 10, or 20 minutes)
- **Danger Criteria**: Fire within 200m buffer with flame length > 4m
- **Crew Positions**: Fixed locations where firefighting crews are operating
- **FARSITE Data**: Input fire simulation rasters (flame length, spread rate)

---

## Installation

### Option 1: Conda (Recommended)

```bash
# Create environment
conda env create -f environment.yml

# Activate environment
conda activate wildfire_dss

# Install package
pip install -e .
```

### Option 2: pip

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install package
pip install -e .
```

### Option 3: Docker

```bash
# Build and run
docker-compose up -d

# Access services
# Streamlit: http://localhost:8501
# TensorBoard: http://localhost:6007
# Jupyter: http://localhost:8888
```

---

## Data Preparation

### Step 1: Organize FARSITE Outputs

Place your FARSITE simulation outputs in the data directory:

```
data/raw/
├── P1_ws12_wd90_dry/
│   ├── flame_length_0001.tif
│   ├── flame_length_0002.tif
│   ├── spread_rate_0001.tif
│   └── spread_rate_0002.tif
├── P2_ws25_wd270_extreme/
│   └── ...
└── ...
```

### Step 2: Configure Crew Positions

Edit `configs/crew_positions.yaml` to define crew locations:

```yaml
positions:
  - id: 0
    name: "Crew Alpha"
    row: 400
    col: 400
    description: "Northwest sector"
```

### Step 3: Generate Training Dataset

```bash
python scripts/generate_dataset.py \
    --data-config configs/data_config.yaml \
    --crew-config configs/crew_positions.yaml \
    --output-dir data/processed \
    --prediction-horizon 10
```

**Output**: Processed tensors saved in `data/processed/`:
- `X_train.npy`: Training features
- `y_train.npy`: Training labels
- `X_val.npy`: Validation features
- `y_val.npy`: Validation labels
- `X_test.npy`: Test features
- `y_test.npy`: Test labels

---

## Training a Model

### Basic Training

```bash
python scripts/train_model.py \
    --model-config configs/model_config.yaml \
    --training-config configs/training_config.yaml \
    --data-dir data/processed \
    --output-dir models/trained \
    --experiment-name my_first_model
```

### Monitoring Training

#### TensorBoard

```bash
tensorboard --logdir models/trained/my_first_model/logs
```

Open http://localhost:6006 to view training progress.

#### Training Logs

Check console output for epoch-by-epoch metrics:

```
Epoch 1/50
loss: 0.4523 - accuracy: 0.7834 - precision: 0.8012 - recall: 0.7456
val_loss: 0.5123 - val_accuracy: 0.7523 - val_precision: 0.7845 - val_recall: 0.7123
```

### Customizing Training

Edit `configs/training_config.yaml`:

```yaml
epochs: 100                    # Number of training epochs
batch_size: 32                 # Batch size
learning_rate: 0.0001         # Initial learning rate

early_stopping:
  patience: 15                 # Stop if no improvement for 15 epochs

reduce_lr:
  patience: 7                  # Reduce LR if no improvement for 7 epochs
  factor: 0.5                  # Multiply LR by 0.5
```

---

## Evaluating Performance

### Run Evaluation

```bash
python scripts/evaluate_model.py \
    --model-path models/trained/my_first_model/best_model.h5 \
    --model-config configs/model_config.yaml \
    --data-dir data/processed \
    --output-dir results/metrics \
    --split test
```

### Understanding Results

Evaluation generates:

1. **JSON Metrics** (`results/metrics/evaluation_metrics_test.json`):
   ```json
   {
     "overall": {
       "accuracy": 0.8234,
       "precision": 0.8456,
       "recall": 0.7890,
       "f1_score": 0.8162,
       "auc_roc": 0.8745
     },
     "safety": {
       "false_negative_rate": 0.2110,
       "recall_safety_critical": 0.7890
     }
   }
   ```

2. **Predictions** (`results/metrics/predictions_test.npz`):
   - True labels, predicted labels, and probabilities

### Key Metrics Explained

- **Accuracy**: Overall correctness (target: > 0.80)
- **Precision**: When model says danger, how often is it correct?
- **Recall**: Of all actual dangers, how many did we catch? (target: > 0.95)
- **F1 Score**: Balance between precision and recall
- **False Negative Rate**: Missed dangers (target: < 0.05)

**For safety, prioritize Recall and minimize False Negatives!**

---

## Using the Web Interface

### Launch Streamlit App

```bash
streamlit run app/streamlit_app.py
```

Open http://localhost:8501

### Features

#### 1. Main Dashboard
- Load and visualize FARSITE simulations
- View real-time danger predictions
- Monitor crew status

#### 2. Model Comparison
Navigate to "Comparison" page to:
- Compare multiple trained models
- View performance metrics
- Identify best model for deployment

### Making Predictions

1. Select trained model from sidebar
2. Choose patch and scenario
3. Click "Load Simulation"
4. View danger predictions for each crew
5. Adjust danger threshold if needed

---

## Troubleshooting

### Common Issues

#### 1. Import Errors

**Problem**: `ModuleNotFoundError: No module named 'src'`

**Solution**:
```bash
pip install -e .
```

#### 2. CUDA/GPU Errors

**Problem**: TensorFlow can't find GPU

**Solution**:
```bash
# Check GPU availability
python -c "import tensorflow as tf; print(tf.config.list_physical_devices('GPU'))"

# If empty, install CUDA-compatible TensorFlow
pip install tensorflow[and-cuda]
```

#### 3. Memory Errors

**Problem**: `OOM when allocating tensor`

**Solution**: Reduce batch size in `configs/training_config.yaml`:
```yaml
batch_size: 8  # Instead of 16 or 32
```

#### 4. Data Loading Errors

**Problem**: `FileNotFoundError: [file path]`

**Solution**: Check paths in `configs/data_config.yaml`:
```yaml
data_root: "C:/Users/horhe/OneDrive/Documents/DSS"  # Use forward slashes
```

#### 5. Model Performance Issues

**Problem**: Low recall (< 0.80)

**Solutions**:
- Increase `class_weights` for danger class in training config
- Use more training data
- Try different model architectures
- Adjust danger threshold (lower = more sensitive)

### Getting Help

1. Check console output for error messages
2. Review log files in `models/trained/<experiment>/logs/`
3. Ensure all paths in configs use forward slashes
4. Verify FARSITE data format matches expected structure

---

## Best Practices

### 1. Data Management
- Keep raw FARSITE outputs separate from processed data
- Use descriptive experiment names
- Back up trained models regularly

### 2. Model Development
- Start with small model (fewer filters) for quick iteration
- Monitor validation loss - stop if it plateaus
- Save checkpoints during long training runs

### 3. Evaluation
- Always evaluate on test set (never used in training)
- Focus on recall and false negative rate for safety
- Test across different fuel types and scenarios

### 4. Deployment
- Use model with best recall, not just best accuracy
- Set conservative danger threshold (0.3-0.4)
- Monitor false alarm rate in production

---

## Next Steps

1. **Explore Notebooks**: Use Jupyter notebooks in `notebooks/` for data exploration
2. **Tune Hyperparameters**: Experiment with model architecture and training settings
3. **Visualize Results**: Use visualization utilities in `src/utils/viz_utils.py`
4. **Write Thesis**: Document methodology, results, and conclusions

## Additional Resources

- [TensorFlow Documentation](https://www.tensorflow.org/)
- [ConvLSTM Paper](https://arxiv.org/abs/1506.04214)
- [FARSITE Documentation](https://www.firemodels.org/index.php/farsite)
