"""Resource deletion modules"""

import logging
from typing import List, Dict, Any
from .client import AEPClient

logger = logging.getLogger(__name__)


class BaseDeleter:
    """Base class for resource deleters"""

    def __init__(self, client: AEPClient, dry_run: bool = True):
        self.client = client
        self.dry_run = dry_run

    def _log_action(self, action: str, resource_id: str, resource_type: str) -> None:
        """Log deletion action"""
        mode = "[DRY RUN]" if self.dry_run else "[LIVE]"
        logger.info(f"{mode} {action} {resource_type}: {resource_id}")


class DataflowDeleter(BaseDeleter):
    """Delete dataflows (source and destination)"""

    def delete(self, flow_id: str) -> Dict[str, Any]:
        """Delete a dataflow by ID"""
        self._log_action("Deleting", flow_id, "dataflow")

        if self.dry_run:
            return {"status": "dry_run", "flow_id": flow_id}

        try:
            response = self.client.delete(f"/data/foundation/flowservice/flows/{flow_id}")

            if response.status_code == 204:
                logger.info(f"Successfully deleted dataflow: {flow_id}")
                return {"status": "success", "flow_id": flow_id}
            else:
                logger.error(f"Failed to delete dataflow {flow_id}: {response.status_code} {response.text}")
                return {"status": "error", "flow_id": flow_id, "error": response.text}

        except Exception as e:
            logger.error(f"Exception deleting dataflow {flow_id}: {str(e)}")
            return {"status": "error", "flow_id": flow_id, "error": str(e)}

    def delete_multiple(self, flow_ids: List[str]) -> List[Dict[str, Any]]:
        """Delete multiple dataflows"""
        results = []
        for flow_id in flow_ids:
            results.append(self.delete(flow_id))
        return results


class QueryDeleter(BaseDeleter):
    """Delete queries"""

    def delete(self, query_id: str, operation: str = "soft_delete") -> Dict[str, Any]:
        """Soft delete or cancel a query"""
        self._log_action(f"{operation}", query_id, "query")

        if self.dry_run:
            return {"status": "dry_run", "query_id": query_id, "operation": operation}

        try:
            payload = {"op": operation}
            response = self.client.patch(
                f"/data/foundation/query/queries/{query_id}",
                json=payload
            )

            if response.status_code in [200, 202]:
                logger.info(f"Successfully {operation} query: {query_id}")
                return {"status": "success", "query_id": query_id, "operation": operation}
            else:
                logger.error(f"Failed to {operation} query {query_id}: {response.status_code} {response.text}")
                return {"status": "error", "query_id": query_id, "error": response.text}

        except Exception as e:
            logger.error(f"Exception {operation} query {query_id}: {str(e)}")
            return {"status": "error", "query_id": query_id, "error": str(e)}

    def delete_multiple(self, query_ids: List[str]) -> List[Dict[str, Any]]:
        """Delete multiple queries"""
        results = []
        for query_id in query_ids:
            results.append(self.delete(query_id))
        return results


class QueryTemplateDeleter(BaseDeleter):
    """Delete query templates"""

    def delete(self, template_id: str) -> Dict[str, Any]:
        """Delete a query template by ID"""
        self._log_action("Deleting", template_id, "query_template")

        if self.dry_run:
            return {"status": "dry_run", "template_id": template_id}

        try:
            response = self.client.delete(
                f"/data/foundation/query/query-templates/{template_id}"
            )

            if response.status_code == 202:
                logger.info(f"Successfully deleted query template: {template_id}")
                return {"status": "success", "template_id": template_id}
            else:
                logger.error(f"Failed to delete query template {template_id}: {response.status_code} {response.text}")
                return {"status": "error", "template_id": template_id, "error": response.text}

        except Exception as e:
            logger.error(f"Exception deleting query template {template_id}: {str(e)}")
            return {"status": "error", "template_id": template_id, "error": str(e)}

    def delete_multiple(self, template_ids: List[str]) -> List[Dict[str, Any]]:
        """Delete multiple query templates"""
        results = []
        for template_id in template_ids:
            results.append(self.delete(template_id))
        return results


class DatasetDeleter(BaseDeleter):
    """Delete datasets"""

    def delete(self, dataset_id: str) -> Dict[str, Any]:
        """Delete a dataset by ID"""
        self._log_action("Deleting", dataset_id, "dataset")

        if self.dry_run:
            return {"status": "dry_run", "dataset_id": dataset_id}

        try:
            response = self.client.delete(
                f"/data/foundation/catalog/dataSets/{dataset_id}"
            )

            if response.status_code == 200:
                logger.info(f"Successfully deleted dataset: {dataset_id}")
                return {"status": "success", "dataset_id": dataset_id}
            else:
                logger.error(f"Failed to delete dataset {dataset_id}: {response.status_code} {response.text}")
                return {"status": "error", "dataset_id": dataset_id, "error": response.text}

        except Exception as e:
            logger.error(f"Exception deleting dataset {dataset_id}: {str(e)}")
            return {"status": "error", "dataset_id": dataset_id, "error": str(e)}

    def delete_multiple(self, dataset_ids: List[str]) -> List[Dict[str, Any]]:
        """Delete multiple datasets"""
        results = []
        for dataset_id in dataset_ids:
            results.append(self.delete(dataset_id))
        return results
