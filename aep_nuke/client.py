"""AEP API Client"""

import requests
from typing import Dict, Any, Optional
import logging
from .config import AEPConfig

logger = logging.getLogger(__name__)


class AEPClient:
    """Adobe Experience Platform API Client"""

    def __init__(self, config: AEPConfig):
        self.config = config
        self.config.validate()
        self.session = requests.Session()
        self._setup_headers()

    def _setup_headers(self) -> None:
        """Setup default headers for all requests"""
        self.session.headers.update({
            "Authorization": f"Bearer {self.config.access_token}",
            "x-api-key": self.config.api_key,
            "x-gw-ims-org-id": self.config.org_id,
            "x-sandbox-name": self.config.sandbox_name,
            "Content-Type": "application/json",
            "Accept": "application/json"
        })

    def _make_request(
        self,
        method: str,
        endpoint: str,
        **kwargs
    ) -> requests.Response:
        """Make HTTP request to AEP API"""
        url = f"{self.config.base_url}{endpoint}"
        logger.debug(f"{method} {url}")

        response = self.session.request(method, url, **kwargs)

        logger.debug(f"Response: {response.status_code}")
        return response

    def get(self, endpoint: str, **kwargs) -> requests.Response:
        """GET request"""
        return self._make_request("GET", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        """DELETE request"""
        return self._make_request("DELETE", endpoint, **kwargs)

    def patch(self, endpoint: str, **kwargs) -> requests.Response:
        """PATCH request"""
        return self._make_request("PATCH", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs) -> requests.Response:
        """POST request"""
        return self._make_request("POST", endpoint, **kwargs)
