"""AEP API Client"""

import requests
from typing import Dict, Any, Optional
import logging
from .config import AEPConfig
from .auth import AdobeOAuth

logger = logging.getLogger(__name__)


class AEPClient:
    """Adobe Experience Platform API Client"""

    def __init__(self, config: AEPConfig):
        self.config = config
        self.config.validate()
        self.session = requests.Session()
        self.oauth: Optional[AdobeOAuth] = None

        # Initialize OAuth if configured
        if self.config.oauth and self.config.oauth.is_configured():
            logger.info("Initializing OAuth authentication...")
            self.oauth = AdobeOAuth(
                client_id=self.config.oauth.client_id,
                client_secret=self.config.oauth.client_secret,
                scopes=self.config.oauth.scopes,
                technical_account_id=self.config.oauth.technical_account_id
            )
            # Get initial token
            self.config.access_token = self.oauth.get_access_token()
            logger.info("OAuth token obtained successfully")

        self._setup_headers()

    def _get_current_token(self) -> str:
        """Get current access token, refreshing via OAuth if needed"""
        if self.oauth:
            return self.oauth.get_access_token()
        return self.config.access_token

    def _setup_headers(self) -> None:
        """Setup default headers for all requests"""
        self.session.headers.update({
            "Authorization": f"Bearer {self._get_current_token()}",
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

        # Update Authorization header with current token (handles OAuth refresh)
        if self.oauth:
            self.session.headers["Authorization"] = f"Bearer {self._get_current_token()}"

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
