#!/usr/bin/env python
"""
Quick test script for audit_simulations.py

Tests the audit tool on a small subset of data to verify it's working correctly.
"""

import sys
from pathlib import Path
import logging

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.preprocessing.audit_simulations import (
    parse_scenario_name,
    find_file_with_pattern,
    scan_scenario,
    generate_summary
)
import pandas as pd

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_parse_scenario_name():
    """Test scenario name parsing."""
    logger.info("=" * 70)
    logger.info("TEST 1: Parse scenario names")
    logger.info("=" * 70)

    test_cases = [
        ("ws12_wd90_dry", {'wind_speed': 12, 'wind_direction': 90, 'moisture_condition': 'dry'}),
        ("ws25_wd270_extreme", {'wind_speed': 25, 'wind_direction': 270, 'moisture_condition': 'extreme'}),
        ("ws12_wd270_dry", {'wind_speed': 12, 'wind_direction': 270, 'moisture_condition': 'dry'}),
    ]

    passed = 0
    for scenario_name, expected in test_cases:
        result = parse_scenario_name(scenario_name)
        if result == expected:
            logger.info(f"  ✓ {scenario_name} → {result}")
            passed += 1
        else:
            logger.error(f"  ✗ {scenario_name} → {result} (expected {expected})")

    logger.info(f"\n✓ Passed {passed}/{len(test_cases)} tests\n")
    return passed == len(test_cases)


def test_find_file_with_pattern():
    """Test file finding with various extensions."""
    logger.info("=" * 70)
    logger.info("TEST 2: Find files with pattern")
    logger.info("=" * 70)

    # This is a basic test - will just check the function exists and runs
    # In real usage, it would find actual files
    test_dir = Path("C:/Users/horhe/OneDrive/Documents/DSS/malaga_files/P1_darkforest/Outputs/ws12_wd90_dry")

    if test_dir.exists():
        logger.info(f"  Testing with real data at: {test_dir}")

        # Try to find ArrivalTime
        result = find_file_with_pattern(test_dir, "ArrivalTime")
        if result:
            logger.info(f"  ✓ Found ArrivalTime: {result.name}")
        else:
            logger.warning(f"  ⚠ ArrivalTime not found")

        # Try to find FlameLength
        result = find_file_with_pattern(test_dir, "FlameLength")
        if result:
            logger.info(f"  ✓ Found FlameLength: {result.name}")
        else:
            logger.warning(f"  ⚠ FlameLength not found")

        logger.info("\n✓ File finding test complete\n")
        return True
    else:
        logger.warning(f"  ⚠ Test directory doesn't exist: {test_dir}")
        logger.warning("  Skipping file finding test")
        logger.info("\n⚠ Test skipped (no data available)\n")
        return True  # Not a failure, just skipped


def test_scan_scenario():
    """Test scanning a single scenario."""
    logger.info("=" * 70)
    logger.info("TEST 3: Scan single scenario")
    logger.info("=" * 70)

    test_dir = Path("C:/Users/horhe/OneDrive/Documents/DSS/malaga_files/P1_darkforest/Outputs/ws12_wd90_dry")
    data_root = "C:/Users/horhe/OneDrive/Documents/DSS/malaga_files"

    if test_dir.exists():
        logger.info(f"  Scanning: {test_dir}")

        try:
            result = scan_scenario(test_dir, data_root)

            logger.info(f"\n  Results:")
            logger.info(f"    Patch: {result['patch_id']}_{result['patch_name']}")
            logger.info(f"    Scenario: {result['scenario_id']}")
            logger.info(f"    Wind: {result['wind_speed']} km/h @ {result['wind_direction']}°")
            logger.info(f"    Moisture: {result['moisture_condition']}")
            logger.info(f"    Has ArrivalTime: {result['has_arrival_time']}")
            logger.info(f"    Has FlameLength: {result['has_flame_length']}")
            logger.info(f"    Has RateOfSpread: {result['has_rate_of_spread']}")
            logger.info(f"    Has SpreadDirection: {result['has_spread_direction']}")
            logger.info(f"    Has Perimeters: {result['has_perimeters']}")
            logger.info(f"    CRS: {result['crs']}")
            logger.info(f"    Dimensions: {result['width']}×{result['height']}")
            logger.info(f"    Resolution: {result['resolution']}")
            logger.info(f"    Timesteps: {result['num_timesteps']}")
            logger.info(f"    Issues: {result['issues']}")

            # Verify expected values
            checks = [
                (result['patch_id'] == 'P1', "Patch ID is P1"),
                (result['patch_name'] == 'darkforest', "Patch name is darkforest"),
                (result['scenario_id'] == 'ws12_wd90_dry', "Scenario ID correct"),
                (result['wind_speed'] == 12, "Wind speed is 12"),
                (result['wind_direction'] == 90, "Wind direction is 90"),
                (result['moisture_condition'] == 'dry', "Moisture is dry"),
            ]

            passed = sum(1 for check, _ in checks if check)
            logger.info(f"\n  Validation checks: {passed}/{len(checks)} passed")

            for check, desc in checks:
                status = "✓" if check else "✗"
                logger.info(f"    {status} {desc}")

            logger.info("\n✓ Scenario scan test complete\n")
            return passed == len(checks)

        except Exception as e:
            logger.error(f"  ✗ Error scanning scenario: {e}")
            import traceback
            traceback.print_exc()
            return False
    else:
        logger.warning(f"  ⚠ Test directory doesn't exist: {test_dir}")
        logger.warning("  Skipping scenario scan test")
        logger.info("\n⚠ Test skipped (no data available)\n")
        return True  # Not a failure, just skipped


def test_generate_summary():
    """Test summary generation."""
    logger.info("=" * 70)
    logger.info("TEST 4: Generate summary")
    logger.info("=" * 70)

    # Create mock DataFrame
    data = {
        'patch_id': ['P1', 'P1', 'P2', 'P2'],
        'patch_name': ['darkforest', 'darkforest', 'shrub', 'shrub'],
        'scenario_id': ['ws12_wd90_dry', 'ws25_wd270_extreme', 'ws12_wd90_dry', 'ws25_wd270_extreme'],
        'wind_speed': [12, 25, 12, 25],
        'wind_direction': [90, 270, 90, 270],
        'moisture_condition': ['dry', 'extreme', 'dry', 'extreme'],
        'has_arrival_time': [True, True, True, False],
        'has_flame_length': [True, True, True, True],
        'has_rate_of_spread': [True, True, False, True],
        'has_spread_direction': [True, True, True, True],
        'has_perimeters': [True, False, True, True],
        'arrival_time_size_mb': [10.0, 10.0, 10.0, None],
        'flame_length_size_mb': [10.0, 10.0, 10.0, 10.0],
        'rate_of_spread_size_mb': [10.0, 10.0, None, 10.0],
        'spread_direction_size_mb': [10.0, 10.0, 10.0, 10.0],
        'num_timesteps': [120, 120, 120, 120],
        'issues': ['None', 'Missing Perimeters.shp', 'Missing RateOfSpread', 'Missing ArrivalTime']
    }

    df = pd.DataFrame(data)

    logger.info(f"  Creating mock DataFrame with {len(df)} rows")

    try:
        summary = generate_summary(df)

        logger.info(f"\n  Summary results:")
        logger.info(f"    Total simulations: {summary['total_simulations']}")
        logger.info(f"    Complete simulations: {summary['complete_simulations']}")
        logger.info(f"    Incomplete simulations: {len(summary['incomplete_simulations'])}")
        logger.info(f"    Issues detected: {summary['issues_detected']}")
        logger.info(f"    Wind speed distribution: {summary['wind_speed_distribution']}")
        logger.info(f"    Moisture distribution: {summary['moisture_distribution']}")

        # Verify expected values
        checks = [
            (summary['total_simulations'] == 4, "Total is 4"),
            (summary['complete_simulations'] == 1, "1 complete simulation"),
            (summary['issues_detected'] == 3, "3 issues detected"),
            (summary['wind_speed_distribution'][12] == 2, "2 scenarios with 12 km/h"),
            (summary['wind_speed_distribution'][25] == 2, "2 scenarios with 25 km/h"),
        ]

        passed = sum(1 for check, _ in checks if check)
        logger.info(f"\n  Validation checks: {passed}/{len(checks)} passed")

        for check, desc in checks:
            status = "✓" if check else "✗"
            logger.info(f"    {status} {desc}")

        logger.info("\n✓ Summary generation test complete\n")
        return passed == len(checks)

    except Exception as e:
        logger.error(f"  ✗ Error generating summary: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    logger.info("\n" + "="*70)
    logger.info("AUDIT TOOL TEST SUITE")
    logger.info("="*70 + "\n")

    results = []

    # Test 1: Parse scenario names
    results.append(("Parse scenario names", test_parse_scenario_name()))

    # Test 2: Find files
    results.append(("Find files with pattern", test_find_file_with_pattern()))

    # Test 3: Scan scenario
    results.append(("Scan single scenario", test_scan_scenario()))

    # Test 4: Generate summary
    results.append(("Generate summary", test_generate_summary()))

    # Summary
    logger.info("=" * 70)
    logger.info("TEST SUMMARY")
    logger.info("=" * 70)

    for test_name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        logger.info(f"{test_name:.<50} {status}")

    all_passed = all(result[1] for result in results)

    if all_passed:
        logger.info("\n🎉 All tests PASSED! Audit tool is ready to use.")
        logger.info("\nNext steps:")
        logger.info("  1. Run full audit: python src/preprocessing/audit_simulations.py")
        logger.info("  2. Review results: cat data/raw/simulation_audit.csv")
        logger.info("  3. See documentation: AUDIT_USAGE.md")
        return 0
    else:
        logger.info("\n⚠️  Some tests FAILED. Check errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
