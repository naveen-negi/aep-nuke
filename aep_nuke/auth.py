"""OAuth authentication module for Adobe IMS"""

import requests
import logging
import time
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class AdobeOAuthToken:
    """Represents an Adobe OAuth access token with expiration tracking"""

    def __init__(self, access_token: str, expires_in: int):
        self.access_token = access_token
        self.expires_at = datetime.now() + timedelta(seconds=expires_in)
        # Refresh 5 minutes before actual expiration for safety
        self.refresh_at = self.expires_at - timedelta(minutes=5)

    def is_expired(self) -> bool:
        """Check if token is expired or needs refresh"""
        return datetime.now() >= self.refresh_at

    def __str__(self) -> str:
        return self.access_token


class AdobeOAuth:
    """Adobe IMS OAuth Server-to-Server authentication"""

    TOKEN_ENDPOINT = "https://ims-na1.adobelogin.com/ims/token/v3"
    DEFAULT_SCOPES = [
        "openid",
        "AdobeID",
        "read_organizations",
        "additional_info.projectedProductContext",
        "additional_info.roles"
    ]

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        scopes: Optional[list[str]] = None,
        technical_account_id: Optional[str] = None
    ):
        self.client_id = client_id
        self.client_secret = client_secret
        self.scopes = scopes or self.DEFAULT_SCOPES
        self.technical_account_id = technical_account_id
        self._token: Optional[AdobeOAuthToken] = None

    def _request_token(self) -> Dict[str, Any]:
        """Request a new access token from Adobe IMS"""
        logger.info("Requesting new access token from Adobe IMS...")

        # Build scopes string
        scopes_str = ",".join(self.scopes)

        # Prepare request data
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "grant_type": "client_credentials",
            "scope": scopes_str
        }

        try:
            response = requests.post(
                self.TOKEN_ENDPOINT,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                data=data,
                timeout=30
            )

            if response.status_code != 200:
                logger.error(f"Token request failed: {response.status_code} {response.text}")
                raise Exception(f"Failed to get access token: {response.status_code} {response.text}")

            token_data = response.json()

            if "access_token" not in token_data:
                raise Exception(f"No access_token in response: {token_data}")

            logger.info(f"Successfully obtained access token (expires in {token_data.get('expires_in', 0)} seconds)")
            return token_data

        except requests.RequestException as e:
            logger.error(f"Network error requesting token: {str(e)}")
            raise Exception(f"Network error requesting token: {str(e)}")

    def get_access_token(self, force_refresh: bool = False) -> str:
        """Get a valid access token, refreshing if necessary"""

        # If we have a token and it's not expired, return it
        if not force_refresh and self._token and not self._token.is_expired():
            logger.debug("Using cached access token")
            return str(self._token)

        # Otherwise, get a new token
        token_data = self._request_token()

        self._token = AdobeOAuthToken(
            access_token=token_data["access_token"],
            expires_in=token_data.get("expires_in", 86400)  # Default 24 hours
        )

        return str(self._token)

    def refresh_token(self) -> str:
        """Force refresh the access token"""
        return self.get_access_token(force_refresh=True)


def create_oauth_from_config(config: Dict[str, Any]) -> Optional[AdobeOAuth]:
    """Create AdobeOAuth instance from config dictionary"""

    client_id = config.get("client_id")
    client_secret = config.get("client_secret")

    if not client_id or not client_secret:
        return None

    scopes = config.get("scopes")
    technical_account_id = config.get("technical_account_id")

    return AdobeOAuth(
        client_id=client_id,
        client_secret=client_secret,
        scopes=scopes,
        technical_account_id=technical_account_id
    )
