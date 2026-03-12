#!/usr/bin/env python
"""
Test script for FARSITE parser with actual malaga_files data
"""

import sys
from pathlib import Path
import logging
import numpy as np

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.preprocessing.farsite_parser import FARSITEParser, load_all_scenarios

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_single_scenario():
    """Test loading a single scenario."""
    logger.info("=" * 70)
    logger.info("TEST 1: Loading single scenario")
    logger.info("=" * 70)

    # Try to load P1_darkforest ws12_wd90_dry
    scenario_path = "C:/Users/horhe/OneDrive/Documents/DSS/P1_darkforest/Outputs/ws12_wd90_dry"

    try:
        parser = FARSITEParser(scenario_path)
        logger.info(f"✓ Successfully created parser: {parser}")

        # Get metadata
        metadata = parser.get_metadata()
        logger.info(f"\nMetadata:")
        logger.info(f"  Patch: {metadata['patch_id']} ({metadata['patch_name']})")
        logger.info(f"  Scenario: {metadata['scenario_name']}")
        logger.info(f"  Wind: {metadata['wind_speed']} km/h @ {metadata['wind_direction']}°")
        logger.info(f"  Moisture: {metadata['moisture_condition']}")
        logger.info(f"  Resolution: {metadata['resolution']}")
        logger.info(f"  Dimensions: {metadata['width']} x {metadata['height']}")
        logger.info(f"  CRS: {metadata['crs']}")
        logger.info(f"  Timesteps: {metadata['num_timesteps']}")

        # Try loading each data type
        logger.info(f"\nLoading data layers:")

        try:
            arrival, arrival_meta = parser.load_arrival_time()
            logger.info(f"  ✓ Arrival Time: {arrival.shape}, range=[{np.nanmin(arrival):.1f}, {np.nanmax(arrival):.1f}] min")
        except FileNotFoundError as e:
            logger.warning(f"  ✗ Arrival Time: {e}")

        try:
            flame, flame_meta = parser.load_flame_length()
            logger.info(f"  ✓ Flame Length: {flame.shape}, range=[{np.nanmin(flame):.2f}, {np.nanmax(flame):.2f}] m")
        except FileNotFoundError as e:
            logger.warning(f"  ✗ Flame Length: {e}")

        try:
            spread, spread_meta = parser.load_rate_of_spread()
            logger.info(f"  ✓ Rate of Spread: {spread.shape}, range=[{np.nanmin(spread):.2f}, {np.nanmax(spread):.2f}] m/min")
        except FileNotFoundError as e:
            logger.warning(f"  ✗ Rate of Spread: {e}")

        try:
            direction, dir_meta = parser.load_spread_direction()
            logger.info(f"  ✓ Spread Direction: {direction.shape}, range=[{np.nanmin(direction):.1f}, {np.nanmax(direction):.1f}]°")
        except FileNotFoundError as e:
            logger.warning(f"  ✗ Spread Direction: {e}")

        try:
            perimeters = parser.load_perimeters()
            if perimeters is not None:
                logger.info(f"  ✓ Perimeters: {len(perimeters)} polygons")
            else:
                logger.warning(f"  ✗ Perimeters: Not found")
        except Exception as e:
            logger.warning(f"  ✗ Perimeters: {e}")

        logger.info("\n✓ Single scenario test PASSED\n")
        return True

    except Exception as e:
        logger.error(f"✗ Single scenario test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_load_all_scenarios():
    """Test loading all scenarios from malaga_files."""
    logger.info("=" * 70)
    logger.info("TEST 2: Loading all scenarios")
    logger.info("=" * 70)

    base_dir = "C:/Users/horhe/OneDrive/Documents/DSS"

    try:
        # Load all scenarios
        parsers = load_all_scenarios(base_dir)

        logger.info(f"✓ Successfully loaded {len(parsers)} scenarios")

        # Group by patch
        by_patch = {}
        for scenario_id, parser in parsers.items():
            patch_id = parser.patch_id
            if patch_id not in by_patch:
                by_patch[patch_id] = []
            by_patch[patch_id].append(parser)

        logger.info(f"\nScenarios by patch:")
        for patch_id, patch_parsers in sorted(by_patch.items()):
            logger.info(f"\n  {patch_id}: {len(patch_parsers)} scenarios")
            for parser in patch_parsers:
                logger.info(f"    - {parser.scenario_name} (WS={parser.wind_speed}, WD={parser.wind_direction}, {parser.moisture_condition})")

        logger.info("\n✓ Load all scenarios test PASSED\n")
        return True

    except Exception as e:
        logger.error(f"✗ Load all scenarios test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_load_specific_scenarios():
    """Test loading specific patches and scenarios."""
    logger.info("=" * 70)
    logger.info("TEST 3: Loading specific patches/scenarios")
    logger.info("=" * 70)

    base_dir = "C:/Users/horhe/OneDrive/Documents/DSS"

    try:
        # Load only P1 and P2, dry conditions only
        dry_scenarios = [s for s in [
            "ws12_wd90_dry", "ws12_wd270_dry",
            "ws25_wd90_dry", "ws25_wd270_dry"
        ]]

        parsers = load_all_scenarios(
            base_dir,
            patches=["P1", "P2"],
            scenarios=dry_scenarios
        )

        logger.info(f"✓ Loaded {len(parsers)} dry scenarios from P1 and P2")

        for scenario_id, parser in sorted(parsers.items()):
            logger.info(f"  - {scenario_id}: {parser}")

        logger.info("\n✓ Specific scenarios test PASSED\n")
        return True

    except Exception as e:
        logger.error(f"✗ Specific scenarios test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    logger.info("\n" + "="*70)
    logger.info("FARSITE PARSER TEST SUITE")
    logger.info("="*70 + "\n")

    results = []

    # Test 1: Single scenario
    results.append(("Single scenario", test_single_scenario()))

    # Test 2: Load all scenarios
    results.append(("Load all scenarios", test_load_all_scenarios()))

    # Test 3: Load specific scenarios
    results.append(("Load specific scenarios", test_load_specific_scenarios()))

    # Summary
    logger.info("=" * 70)
    logger.info("TEST SUMMARY")
    logger.info("=" * 70)

    for test_name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        logger.info(f"{test_name:.<50} {status}")

    all_passed = all(result[1] for result in results)

    if all_passed:
        logger.info("\n🎉 All tests PASSED! Parser is ready to use.")
    else:
        logger.info("\n⚠️  Some tests FAILED. Check errors above.")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
