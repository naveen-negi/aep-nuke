"""CLI interface for AEP Nuke"""

import argparse
import logging
import sys
import json
from pathlib import Path
from .config import AEPConfig, DeletionConfig
from .nuke import AEPNuke


def setup_logging(verbose: bool = False) -> None:
    """Setup logging configuration"""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="AEP Nuke - Delete Adobe Experience Platform resources"
    )

    parser.add_argument(
        "-c", "--config",
        type=str,
        required=True,
        help="Path to configuration YAML file"
    )

    parser.add_argument(
        "--live",
        action="store_true",
        help="Execute deletions (default is dry-run mode)"
    )

    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )

    parser.add_argument(
        "-o", "--output",
        type=str,
        help="Output results to JSON file"
    )

    args = parser.parse_args()

    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)

    try:
        # Load configurations
        config_path = Path(args.config)
        if not config_path.exists():
            logger.error(f"Configuration file not found: {args.config}")
            sys.exit(1)

        aep_config = AEPConfig.from_yaml(args.config)
        deletion_config = DeletionConfig.from_yaml(args.config)

        # Override dry_run if --live flag is set
        if args.live:
            deletion_config.dry_run = False
            mode_desc = "EXCLUSIVE" if deletion_config.mode == "exclusive" else "INCLUSIVE"
            logger.warning(f"LIVE MODE ENABLED - Deletions will be executed in {mode_desc} mode!")
            if deletion_config.mode == "exclusive":
                logger.warning("⚠️  EXCLUSIVE MODE: Will delete ALL resources EXCEPT those in exclude lists!")
        else:
            mode_desc = "EXCLUSIVE" if deletion_config.mode == "exclusive" else "INCLUSIVE"
            logger.info(f"DRY RUN MODE - No actual deletions will occur ({mode_desc} mode)")

        # Execute nuke
        nuke = AEPNuke(aep_config, deletion_config)
        results = nuke.execute()

        # Output results
        if args.output:
            output_path = Path(args.output)
            with open(output_path, 'w') as f:
                json.dump(results, f, indent=2)
            logger.info(f"Results written to: {args.output}")

        # Print summary
        print("\n" + "="*60)
        print("DELETION SUMMARY")
        print("="*60)

        for resource_type, stats in results["summary"].items():
            print(f"\n{resource_type.upper()}:")
            print(f"  Total: {stats['total']}")
            if stats['dry_run'] > 0:
                print(f"  Dry Run: {stats['dry_run']}")
            if stats['success'] > 0:
                print(f"  Success: {stats['success']}")
            if stats['error'] > 0:
                print(f"  Errors: {stats['error']}")

        print("\n" + "="*60)

        # Exit with error if any deletions failed
        total_errors = sum(stats['error'] for stats in results["summary"].values())
        if total_errors > 0:
            sys.exit(1)

    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
