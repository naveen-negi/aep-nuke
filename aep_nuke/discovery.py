"""Resource discovery modules to list all AEP resources"""

import logging
from typing import List, Dict, Any, Optional
from .client import AEPClient

logger = logging.getLogger(__name__)


class ResourceDiscovery:
    """Discover and list AEP resources"""

    def __init__(self, client: AEPClient):
        self.client = client

    def _paginate(self, endpoint: str, limit: int = 100) -> List[str]:
        """Generic pagination helper - returns list of IDs"""
        all_ids = []
        offset = 0

        while True:
            url = f"{endpoint}?limit={limit}&start={offset}"
            response = self.client.get(url)

            if response.status_code != 200:
                logger.error(f"Failed to fetch {endpoint}: {response.status_code}")
                break

            data = response.json()

            # Handle different response formats
            if isinstance(data, dict):
                # Catalog API returns dict of {id: object}
                ids = list(data.keys())
                if not ids:
                    break
                all_ids.extend(ids)

                # Check if more results exist
                if len(ids) < limit:
                    break
            elif isinstance(data, list):
                # Some APIs return list
                ids = [item.get('id') for item in data if 'id' in item]
                if not ids:
                    break
                all_ids.extend(ids)

                if len(data) < limit:
                    break
            else:
                break

            offset += limit

        return all_ids

    def list_datasets(self) -> List[str]:
        """List all dataset IDs"""
        logger.info("Discovering all datasets...")
        try:
            response = self.client.get("/data/foundation/catalog/dataSets?limit=100")

            if response.status_code != 200:
                logger.error(f"Failed to list datasets: {response.status_code}")
                return []

            data = response.json()
            dataset_ids = []

            # Catalog API returns dict with IDs as keys
            if isinstance(data, dict):
                dataset_ids = list(data.keys())

            logger.info(f"Found {len(dataset_ids)} datasets")
            return dataset_ids

        except Exception as e:
            logger.error(f"Error listing datasets: {str(e)}")
            return []

    def list_dataflows(self) -> List[str]:
        """List all dataflow IDs"""
        logger.info("Discovering all dataflows...")
        try:
            # Flow Service API endpoint for listing flows
            response = self.client.get("/data/foundation/flowservice/flows?limit=100")

            if response.status_code != 200:
                logger.error(f"Failed to list dataflows: {response.status_code}")
                return []

            data = response.json()
            flow_ids = []

            # Extract flow IDs from response
            if isinstance(data, dict) and 'items' in data:
                flow_ids = [item.get('id') for item in data['items'] if 'id' in item]
            elif isinstance(data, list):
                flow_ids = [item.get('id') for item in data if 'id' in item]

            logger.info(f"Found {len(flow_ids)} dataflows")
            return flow_ids

        except Exception as e:
            logger.error(f"Error listing dataflows: {str(e)}")
            return []

    def list_queries(self) -> List[str]:
        """List all query IDs"""
        logger.info("Discovering all queries...")
        try:
            response = self.client.get("/data/foundation/query/queries?limit=100")

            if response.status_code != 200:
                logger.error(f"Failed to list queries: {response.status_code}")
                return []

            data = response.json()
            query_ids = []

            # Extract query IDs from response
            if isinstance(data, dict) and 'queries' in data:
                query_ids = [q.get('id') for q in data['queries'] if 'id' in q]
            elif isinstance(data, list):
                query_ids = [q.get('id') for q in data if 'id' in q]

            logger.info(f"Found {len(query_ids)} queries")
            return query_ids

        except Exception as e:
            logger.error(f"Error listing queries: {str(e)}")
            return []

    def list_query_templates(self) -> List[str]:
        """List all query template IDs"""
        logger.info("Discovering all query templates...")
        try:
            response = self.client.get("/data/foundation/query/query-templates?limit=100")

            if response.status_code != 200:
                logger.error(f"Failed to list query templates: {response.status_code}")
                return []

            data = response.json()
            template_ids = []

            # Extract template IDs from response
            if isinstance(data, dict) and 'templates' in data:
                template_ids = [t.get('id') for t in data['templates'] if 'id' in t]
            elif isinstance(data, list):
                template_ids = [t.get('id') for t in data if 'id' in t]

            logger.info(f"Found {len(template_ids)} query templates")
            return template_ids

        except Exception as e:
            logger.error(f"Error listing query templates: {str(e)}")
            return []

    def discover_all(self) -> Dict[str, List[str]]:
        """Discover all resources"""
        logger.info("Discovering all AEP resources...")

        return {
            'dataflows': self.list_dataflows(),
            'datasets': self.list_datasets(),
            'queries': self.list_queries(),
            'query_templates': self.list_query_templates()
        }
