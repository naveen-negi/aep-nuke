"""Main orchestration for AEP resource deletion"""

import logging
from typing import Dict, Any, List
from .client import AEPClient
from .config import AEPConfig, DeletionConfig
from .discovery import ResourceDiscovery
from .deleters import (
    DataflowDeleter,
    QueryDeleter,
    QueryTemplateDeleter,
    DatasetDeleter
)

logger = logging.getLogger(__name__)


class AEPNuke:
    """Orchestrates deletion of AEP resources in correct sequence"""

    def __init__(self, aep_config: AEPConfig, deletion_config: DeletionConfig):
        self.aep_config = aep_config
        self.deletion_config = deletion_config
        self.deletion_config.validate()
        self.client = AEPClient(aep_config)

        # Initialize discovery
        self.discovery = ResourceDiscovery(self.client)

        # Initialize deleters
        self.dataflow_deleter = DataflowDeleter(self.client, deletion_config.dry_run)
        self.query_deleter = QueryDeleter(self.client, deletion_config.dry_run)
        self.query_template_deleter = QueryTemplateDeleter(self.client, deletion_config.dry_run)
        self.dataset_deleter = DatasetDeleter(self.client, deletion_config.dry_run)

    def _resolve_targets(self) -> Dict[str, List[str]]:
        """Resolve deletion targets based on mode (inclusive or exclusive)"""
        targets = {
            "dataflows": [],
            "queries": [],
            "query_templates": [],
            "datasets": []
        }

        if self.deletion_config.mode == "inclusive":
            # Inclusive mode: delete only specified resources
            targets["dataflows"] = self.deletion_config.dataflows
            targets["queries"] = self.deletion_config.queries
            targets["query_templates"] = self.deletion_config.query_templates
            targets["datasets"] = self.deletion_config.datasets

        elif self.deletion_config.mode == "exclusive":
            # Exclusive mode: delete everything EXCEPT specified resources
            logger.info("Exclusive mode: discovering all resources...")

            all_resources = self.discovery.discover_all()

            # Filter out excluded resources
            targets["dataflows"] = [
                id for id in all_resources["dataflows"]
                if id not in self.deletion_config.exclude_dataflows
            ]
            targets["queries"] = [
                id for id in all_resources["queries"]
                if id not in self.deletion_config.exclude_queries
            ]
            targets["query_templates"] = [
                id for id in all_resources["query_templates"]
                if id not in self.deletion_config.exclude_query_templates
            ]
            targets["datasets"] = [
                id for id in all_resources["datasets"]
                if id not in self.deletion_config.exclude_datasets
            ]

            logger.info(f"Will delete: {len(targets['dataflows'])} dataflows, "
                       f"{len(targets['queries'])} queries, "
                       f"{len(targets['query_templates'])} query templates, "
                       f"{len(targets['datasets'])} datasets")

        return targets

    def execute(self) -> Dict[str, Any]:
        """Execute deletion in proper sequence"""
        results = {
            "dataflows": [],
            "queries": [],
            "query_templates": [],
            "datasets": [],
            "summary": {}
        }

        mode = "DRY RUN" if self.deletion_config.dry_run else "LIVE MODE"
        deletion_mode = self.deletion_config.mode.upper()
        logger.info(f"Starting AEP Nuke in {mode} - {deletion_mode} MODE")

        # Resolve what to delete based on mode
        targets = self._resolve_targets()

        # Step 1: Delete dataflows (first, as they may depend on datasets)
        if targets["dataflows"]:
            logger.info(f"Deleting {len(targets['dataflows'])} dataflows...")
            results["dataflows"] = self.dataflow_deleter.delete_multiple(
                targets["dataflows"]
            )

        # Step 2: Delete queries
        if targets["queries"]:
            logger.info(f"Deleting {len(targets['queries'])} queries...")
            results["queries"] = self.query_deleter.delete_multiple(
                targets["queries"]
            )

        # Step 3: Delete query templates
        if targets["query_templates"]:
            logger.info(f"Deleting {len(targets['query_templates'])} query templates...")
            results["query_templates"] = self.query_template_deleter.delete_multiple(
                targets["query_templates"]
            )

        # Step 4: Delete datasets (last, as other resources may depend on them)
        if targets["datasets"]:
            logger.info(f"Deleting {len(targets['datasets'])} datasets...")
            results["datasets"] = self.dataset_deleter.delete_multiple(
                targets["datasets"]
            )

        # Generate summary
        results["summary"] = self._generate_summary(results)

        logger.info(f"AEP Nuke completed: {results['summary']}")
        return results

    def _generate_summary(self, results: Dict[str, Any]) -> Dict[str, int]:
        """Generate summary statistics"""
        summary = {}

        for resource_type in ["dataflows", "queries", "query_templates", "datasets"]:
            resource_results = results[resource_type]
            summary[resource_type] = {
                "total": len(resource_results),
                "success": len([r for r in resource_results if r.get("status") == "success"]),
                "error": len([r for r in resource_results if r.get("status") == "error"]),
                "dry_run": len([r for r in resource_results if r.get("status") == "dry_run"])
            }

        return summary
