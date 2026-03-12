# Development Guide

## Development Setup

### Prerequisites

- Python 3.9+
- CUDA 11.8+ (for GPU acceleration)
- Git

### Development Installation

```bash
# Clone repository
git clone <repo-url>
cd wildfire_dss

# Create development environment
conda env create -f environment.yml
conda activate wildfire_dss

# Install in editable mode with dev dependencies
pip install -e ".[dev]"

# Install pre-commit hooks (optional)
pre-commit install
```

---

## Project Structure

```
wildfire_dss/
├── src/                        # Source code
│   ├── preprocessing/          # Data processing modules
│   │   ├── farsite_parser.py   # Parse FARSITE outputs
│   │   ├── label_generator.py  # Generate training labels
│   │   ├── tensor_builder.py   # Build training tensors
│   │   └── dataset_pipeline.py # End-to-end pipeline
│   ├── models/                 # Model architectures
│   │   └── convlstm_model.py   # ConvLSTM implementation
│   ├── training/               # Training utilities
│   │   ├── train.py            # Training orchestration
│   │   └── callbacks.py        # Keras callbacks
│   ├── inference/              # Inference utilities
│   │   └── predictor.py        # Real-time prediction
│   ├── evaluation/             # Evaluation metrics
│   │   ├── metrics.py          # Metric calculations
│   │   └── evaluate.py         # Evaluation pipeline
│   └── utils/                  # Utility functions
│       ├── geo_utils.py        # Geospatial utilities
│       └── viz_utils.py        # Visualization tools
├── tests/                      # Unit tests
├── scripts/                    # Command-line scripts
├── app/                        # Streamlit application
├── notebooks/                  # Jupyter notebooks
├── configs/                    # Configuration files
└── docs/                       # Documentation
```

---

## Development Workflow

### 1. Feature Development

```bash
# Create feature branch
git checkout -b feature/your-feature-name

# Make changes
# ... edit code ...

# Run tests
pytest tests/

# Format code
black src/ tests/
isort src/ tests/

# Commit changes
git add .
git commit -m "Add: description of changes"

# Push to remote
git push origin feature/your-feature-name
```

### 2. Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_model.py -v

# Run with coverage
pytest --cov=src tests/

# Generate HTML coverage report
pytest --cov=src --cov-report=html tests/
```

### 3. Code Quality

```bash
# Format code with Black
black src/ tests/ scripts/

# Sort imports with isort
isort src/ tests/ scripts/

# Lint with flake8
flake8 src/ tests/ scripts/

# Type checking with mypy
mypy src/
```

---

## Module Guidelines

### Adding New Preprocessing Module

1. Create module in `src/preprocessing/`
2. Add class with clear docstrings
3. Update `src/preprocessing/__init__.py`
4. Write unit tests in `tests/`
5. Update documentation

Example:

```python
# src/preprocessing/new_module.py
"""
Description of module
"""

import logging

logger = logging.getLogger(__name__)


class NewProcessor:
    """
    Detailed class description.
    """

    def __init__(self, param1: str):
        """
        Initialize processor.

        Args:
            param1: Description of param1
        """
        self.param1 = param1
        logger.info(f"Initialized NewProcessor with {param1}")

    def process(self, data):
        """
        Process data.

        Args:
            data: Input data

        Returns:
            Processed data
        """
        # Implementation
        pass
```

### Adding New Model Architecture

1. Create model class in `src/models/`
2. Inherit from base structure
3. Implement `_build_model()`, `train()`, `predict()`
4. Add tests for architecture and forward pass
5. Update model config YAML

### Adding New Evaluation Metric

1. Add function to `src/evaluation/metrics.py`
2. Update `evaluate_model()` to include metric
3. Add tests for metric calculation
4. Document metric in user guide

---

## Configuration Management

### Adding New Config Parameter

1. Add to appropriate YAML file
2. Update config schema validation
3. Document in comments
4. Update user guide

Example:

```yaml
# configs/training_config.yaml

# New parameter
new_parameter: 42  # Description of what this controls
```

### Config Best Practices

- Use snake_case for keys
- Include comments explaining purpose
- Provide sensible defaults
- Validate config on load

---

## Testing Guidelines

### Writing Unit Tests

```python
import pytest
import numpy as np


class TestYourClass:
    """Test cases for YourClass."""

    @pytest.fixture
    def instance(self):
        """Create instance for testing."""
        return YourClass(param=value)

    def test_initialization(self, instance):
        """Test initialization."""
        assert instance.param == value

    def test_method_output_shape(self, instance):
        """Test output shape of method."""
        result = instance.method(input_data)
        assert result.shape == expected_shape

    def test_method_with_invalid_input(self, instance):
        """Test error handling."""
        with pytest.raises(ValueError):
            instance.method(invalid_input)
```

### Test Coverage Goals

- Aim for > 80% code coverage
- Test edge cases and error conditions
- Test input validation
- Test output shapes and ranges

---

## Documentation Standards

### Docstring Format

Use Google-style docstrings:

```python
def function_name(param1: type, param2: type) -> return_type:
    """
    Short description.

    Longer description with more details about what the function does.

    Args:
        param1: Description of param1
        param2: Description of param2

    Returns:
        Description of return value

    Raises:
        ValueError: When and why this error is raised
    """
    pass
```

### Code Comments

```python
# Good comments explain WHY, not WHAT
# Bad: Calculate distance
# Good: Use Euclidean distance for spatial proximity measure

distance = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
```

---

## Performance Optimization

### Profiling

```python
import cProfile
import pstats

# Profile function
profiler = cProfile.Profile()
profiler.enable()

# Run code
your_function()

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)  # Top 10 functions
```

### Memory Profiling

```bash
# Install memory profiler
pip install memory-profiler

# Run with memory profiling
python -m memory_profiler scripts/train_model.py
```

### GPU Optimization

```python
import tensorflow as tf

# Enable memory growth
gpus = tf.config.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)

# Use mixed precision
from tensorflow.keras import mixed_precision
mixed_precision.set_global_policy('mixed_float16')
```

---

## Debugging Tips

### TensorFlow Debugging

```python
# Enable eager execution for debugging
tf.config.run_functions_eagerly(True)

# Check tensor shapes
print(f"Tensor shape: {tensor.shape}")

# Verify GPU usage
tf.debugging.set_log_device_placement(True)
```

### Data Pipeline Debugging

```python
# Add verbose logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Check data shapes at each step
print(f"After preprocessing: {data.shape}")
print(f"After augmentation: {data.shape}")
```

---

## Release Process

### Version Numbering

Use semantic versioning: MAJOR.MINOR.PATCH

- MAJOR: Breaking changes
- MINOR: New features (backward compatible)
- PATCH: Bug fixes

### Creating a Release

1. Update version in `setup.py`
2. Update `CHANGELOG.md`
3. Run full test suite
4. Build documentation
5. Create git tag
6. Push to repository

```bash
# Tag release
git tag -a v0.2.0 -m "Release v0.2.0"
git push origin v0.2.0
```

---

## Contributing

### Pull Request Process

1. Fork the repository
2. Create feature branch
3. Make changes with tests
4. Ensure all tests pass
5. Submit pull request with description

### Code Review Checklist

- [ ] Tests pass
- [ ] Code is formatted (Black, isort)
- [ ] Docstrings added/updated
- [ ] Type hints included
- [ ] No commented-out code
- [ ] No debugging print statements
- [ ] Config changes documented

---

## Useful Commands

```bash
# Run specific test with verbose output
pytest tests/test_model.py::TestConvLSTMModel::test_output_shape -v

# Watch for changes and re-run tests
pytest-watch

# Generate documentation
cd docs/
sphinx-build -b html . _build/html

# Check dependency tree
pipdeptree

# Profile imports
python -X importtime scripts/train_model.py 2>&1 | tee import_profile.txt
```

---

## Additional Resources

- [TensorFlow Best Practices](https://www.tensorflow.org/guide/effective_tf2)
- [pytest Documentation](https://docs.pytest.org/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
