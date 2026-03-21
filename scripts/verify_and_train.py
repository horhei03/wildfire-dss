"""Verify dataset labels and launch training."""
import sys
sys.path.insert(0, '.')

import numpy as np
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Step 1: Verify labels
logger.info("=== Verifying dataset labels ===")
y_train = np.load('data/processed/y_train.npy')
y_val = np.load('data/processed/y_val.npy')
y_test = np.load('data/processed/y_test.npy')

logger.info(f"Train: {y_train.shape}, mean danger per crew: {y_train.mean(axis=0)}, overall: {y_train.mean():.2%}")
logger.info(f"Val:   {y_val.shape}, mean danger per crew: {y_val.mean(axis=0)}, overall: {y_val.mean():.2%}")
logger.info(f"Test:  {y_test.shape}, mean danger per crew: {y_test.mean(axis=0)}, overall: {y_test.mean():.2%}")

del y_train, y_val, y_test

# Step 2: Train
logger.info("=== Starting training ===")
from src.training.train import train_model

model, history = train_model(
    model_config_path='configs/model_config.yaml',
    training_config_path='configs/training_config.yaml',
    data_dir='data/processed',
    output_dir='outputs',
    experiment_name='convlstm_v2_fixed_labels'
)

logger.info("=== Training complete! ===")
