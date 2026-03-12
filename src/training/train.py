"""
Training orchestration
"""

import numpy as np
import yaml
from pathlib import Path
from typing import Dict, Optional
import logging

from ..models.convlstm_model import ConvLSTMModel
from .callbacks import get_callbacks

logger = logging.getLogger(__name__)


def load_config(config_path: str) -> Dict:
    """Load training configuration from YAML."""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config


def load_dataset(data_dir: str, split: str = 'train'):
    """
    Load preprocessed dataset split.

    Args:
        data_dir: Directory containing .npy files
        split: 'train', 'val', or 'test'

    Returns:
        Tuple of (X, y)
    """
    data_path = Path(data_dir)
    X = np.load(data_path / f"X_{split}.npy")
    y = np.load(data_path / f"y_{split}.npy")

    logger.info(f"Loaded {split} data: X={X.shape}, y={y.shape}")

    return X, y


def train_model(
    model_config_path: str,
    training_config_path: str,
    data_dir: str,
    output_dir: str,
    experiment_name: Optional[str] = None
):
    """
    Complete training pipeline.

    Args:
        model_config_path: Path to model_config.yaml
        training_config_path: Path to training_config.yaml
        data_dir: Directory with preprocessed data
        output_dir: Directory to save outputs
        experiment_name: Optional experiment identifier
    """
    # Load configs
    model_cfg = load_config(model_config_path)
    train_cfg = load_config(training_config_path)

    # Create output directory
    output_path = Path(output_dir)
    if experiment_name:
        output_path = output_path / experiment_name
    output_path.mkdir(parents=True, exist_ok=True)

    # Load data
    X_train, y_train = load_dataset(data_dir, 'train')
    X_val, y_val = load_dataset(data_dir, 'val')

    # Get input shape and number of crews
    input_shape = X_train.shape[1:]  # (timesteps, H, W, channels)
    num_crews = y_train.shape[1]

    logger.info(f"Input shape: {input_shape}, Number of crews: {num_crews}")

    # Initialize model
    model = ConvLSTMModel(
        input_shape=input_shape,
        num_crews=num_crews,
        convlstm_filters=model_cfg.get('convlstm_filters', [64, 32, 16]),
        kernel_size=tuple(model_cfg.get('kernel_size', [3, 3])),
        dense_units=model_cfg.get('dense_units', [128, 64]),
        dropout_rate=model_cfg.get('dropout_rate', 0.3),
        learning_rate=train_cfg.get('learning_rate', 1e-4)
    )

    model.summary()

    # Setup callbacks
    callbacks = get_callbacks(
        checkpoint_dir=str(output_path / 'checkpoints'),
        log_dir=str(output_path / 'logs'),
        early_stopping_patience=train_cfg.get('early_stopping_patience', 10),
        reduce_lr_patience=train_cfg.get('reduce_lr_patience', 5)
    )

    # Train
    history = model.train(
        X_train, y_train,
        X_val, y_val,
        epochs=train_cfg.get('epochs', 50),
        batch_size=train_cfg.get('batch_size', 16),
        callbacks=callbacks
    )

    # Save final model
    final_model_path = output_path / 'final_model.h5'
    model.save(str(final_model_path))

    logger.info(f"Training complete. Model saved to {final_model_path}")

    return model, history
