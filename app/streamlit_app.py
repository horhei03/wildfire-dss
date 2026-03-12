"""
Streamlit app for Wildfire Crew Extraction Warning System
"""

import streamlit as st
import numpy as np
import yaml
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.inference.predictor import WildfirePredictor
from src.utils.viz_utils import VizUtils

st.set_page_config(
    page_title="Wildfire DSS",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded"
)


def load_config(config_path: str):
    """Load configuration file."""
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def main():
    st.title("🔥 Wildfire Crew Extraction Warning System")
    st.markdown("---")

    # Sidebar
    st.sidebar.header("Configuration")

    # Model selection
    model_dir = Path("models/trained")
    available_models = list(model_dir.glob("*.h5"))

    if not available_models:
        st.error("No trained models found in models/trained/")
        st.info("Please train a model first using `python scripts/train_model.py`")
        return

    selected_model = st.sidebar.selectbox(
        "Select Model",
        options=available_models,
        format_func=lambda x: x.name
    )

    # Load model config
    model_config_path = "configs/model_config.yaml"
    model_config = load_config(model_config_path)

    # Load crew positions
    crew_config_path = "configs/crew_positions.yaml"
    crew_config = load_config(crew_config_path)
    crew_positions = [(pos['row'], pos['col']) for pos in crew_config['positions']]

    st.sidebar.markdown("---")
    st.sidebar.header("Prediction Settings")

    # Threshold
    threshold = st.sidebar.slider(
        "Danger Threshold",
        min_value=0.0,
        max_value=1.0,
        value=0.5,
        step=0.05,
        help="Probability threshold for danger classification"
    )

    # Main content
    col1, col2 = st.columns([2, 1])

    with col1:
        st.header("Simulation Visualization")

        # Data loading section
        st.subheader("Load FARSITE Simulation")

        data_dir = Path("data/raw")
        patches = st.selectbox(
            "Select Patch",
            options=["P1_darkforest", "P2_shrub", "P3_drygrass", "P4_forestshrub",
                    "P5_mixedshrub", "P6_forestedslope", "P7_grassgrey", "P8_shrubgrass"]
        )

        scenarios = st.selectbox(
            "Select Scenario",
            options=["ws12_wd90_dry", "ws12_wd270_dry", "ws12_wd270_extreme",
                    "ws25_wd90_dry", "ws25_wd270_dry", "ws25_wd270_extreme"]
        )

        if st.button("Load Simulation"):
            with st.spinner("Loading simulation data..."):
                # Placeholder for actual data loading
                st.info("Simulation data loading functionality to be implemented")

                # Generate dummy data for demonstration
                H, W = 1600, 1600
                flame_length = np.random.rand(H, W) * 10

                # Visualize
                st.subheader("Current Fire State")
                fig = VizUtils.plot_flame_length(
                    flame_length,
                    crew_positions,
                    title="Flame Length Distribution"
                )
                st.pyplot(fig)

    with col2:
        st.header("Danger Predictions")

        # Crew status
        st.subheader("Crew Status")

        for i, pos in enumerate(crew_positions):
            crew_info = crew_config['positions'][i]

            with st.container():
                st.markdown(f"**{crew_info['name']}**")
                st.markdown(f"Position: ({pos[0]}, {pos[1]})")
                st.markdown(f"Sector: {crew_info['description']}")

                # Placeholder prediction
                danger_prob = np.random.rand()
                is_danger = danger_prob > threshold

                if is_danger:
                    st.error(f"⚠️ DANGER: {danger_prob:.1%}")
                else:
                    st.success(f"✓ Safe: {danger_prob:.1%}")

                st.markdown("---")

        # Summary statistics
        st.subheader("System Status")
        st.metric("Active Crews", len(crew_positions))
        st.metric("Danger Alerts", np.random.randint(0, len(crew_positions)))
        st.metric("Prediction Horizon", "10 minutes")

    # Footer
    st.markdown("---")
    st.markdown(
        "**Wildfire Crew Extraction Warning System** | "
        "Bachelor's Thesis Project | Due: April 5, 2025"
    )


if __name__ == "__main__":
    main()
