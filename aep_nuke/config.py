"""Configuration management for AEP Nuke"""

import os
import yaml
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class AEPConfig:
    """AEP Configuration"""
    api_key: str
    org_id: str
    access_token: str
    sandbox_name: str
    base_url: str = "https://platform.adobe.io"

    @classmethod
    def from_dict(cls, config: Dict[str, Any]) -> "AEPConfig":
        """Create config from dictionary"""
        return cls(
            api_key=config.get("api_key", os.getenv("AEP_API_KEY", "")),
            org_id=config.get("org_id", os.getenv("AEP_ORG_ID", "")),
            access_token=config.get("access_token", os.getenv("AEP_ACCESS_TOKEN", "")),
            sandbox_name=config.get("sandbox_name", os.getenv("AEP_SANDBOX_NAME", "prod")),
            base_url=config.get("base_url", "https://platform.adobe.io")
        )

    @classmethod
    def from_yaml(cls, file_path: str) -> "AEPConfig":
        """Load config from YAML file"""
        with open(file_path, 'r') as f:
            config = yaml.safe_load(f)
        return cls.from_dict(config)

    def validate(self) -> None:
        """Validate required configuration"""
        if not self.api_key:
            raise ValueError("api_key is required")
        if not self.org_id:
            raise ValueError("org_id is required")
        if not self.access_token:
            raise ValueError("access_token is required")
        if not self.sandbox_name:
            raise ValueError("sandbox_name is required")


@dataclass
class DeletionConfig:
    """Deletion configuration"""
    dataflows: list[str] = None
    datasets: list[str] = None
    queries: list[str] = None
    query_templates: list[str] = None
    dry_run: bool = True
    mode: str = "inclusive"  # "inclusive" or "exclusive"

    # Exclusion lists (used when mode="exclusive")
    exclude_dataflows: list[str] = None
    exclude_datasets: list[str] = None
    exclude_queries: list[str] = None
    exclude_query_templates: list[str] = None

    def __post_init__(self):
        self.dataflows = self.dataflows or []
        self.datasets = self.datasets or []
        self.queries = self.queries or []
        self.query_templates = self.query_templates or []
        self.exclude_dataflows = self.exclude_dataflows or []
        self.exclude_datasets = self.exclude_datasets or []
        self.exclude_queries = self.exclude_queries or []
        self.exclude_query_templates = self.exclude_query_templates or []

    @classmethod
    def from_dict(cls, config: Dict[str, Any]) -> "DeletionConfig":
        """Create deletion config from dictionary"""
        return cls(
            dataflows=config.get("dataflows", []),
            datasets=config.get("datasets", []),
            queries=config.get("queries", []),
            query_templates=config.get("query_templates", []),
            dry_run=config.get("dry_run", True),
            mode=config.get("mode", "inclusive"),
            exclude_dataflows=config.get("exclude_dataflows", []),
            exclude_datasets=config.get("exclude_datasets", []),
            exclude_queries=config.get("exclude_queries", []),
            exclude_query_templates=config.get("exclude_query_templates", [])
        )

    @classmethod
    def from_yaml(cls, file_path: str) -> "DeletionConfig":
        """Load deletion config from YAML file"""
        with open(file_path, 'r') as f:
            config = yaml.safe_load(f)
        return cls.from_dict(config.get("deletion", {}))

    def validate(self) -> None:
        """Validate configuration"""
        if self.mode not in ["inclusive", "exclusive"]:
            raise ValueError("mode must be 'inclusive' or 'exclusive'")

        if self.mode == "exclusive":
            # In exclusive mode, we need exclusion lists, not inclusion lists
            if any([self.dataflows, self.datasets, self.queries, self.query_templates]):
                raise ValueError(
                    "In exclusive mode, use exclude_* fields instead of regular fields"
                )
