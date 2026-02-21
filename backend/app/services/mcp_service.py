"""
Swiggy MCP Client Service.

Abstracted client that communicates with the Swiggy MCP proxy (server.js)
running on localhost:3000. Wraps MCP tool calls behind clean Python functions.

The proxy handles OAuth/PKCE authentication and forwards requests to
https://mcp.swiggy.com/food with Bearer token auth.

Usage:
    from app.services.mcp_service import MCPClient

    client = MCPClient()
    restaurants = client.fetch_restaurants("biryani", address_id="12345")
    menu = client.fetch_menu("restaurant_id", address_id="12345")
"""

import json
import logging
import os
import uuid

import requests

logger = logging.getLogger(__name__)


class MCPError(Exception):
    """Raised when an MCP call fails."""
    pass


class MCPClient:
    """Abstracted client for the Swiggy MCP proxy.

    All communication goes through the local proxy server (server.js)
    which handles authentication and forwards to Swiggy's MCP API.
    """

    def __init__(self, proxy_url: str = None, timeout: int = None):
        """Initialise the MCP client.

        Args:
            proxy_url: Base URL of the MCP proxy. Defaults to MCP_PROXY_URL env.
            timeout:   Request timeout in seconds. Defaults to MCP_TIMEOUT env.
        """
        self.proxy_url = proxy_url or os.getenv("MCP_PROXY_URL", "http://localhost:3000")
        self.timeout = timeout or int(os.getenv("MCP_TIMEOUT", "30"))

    # ─── Low-level MCP call ───────────────────────────────────────

    def _call_tool(self, tool_name: str, arguments: dict) -> dict:
        """Send an MCP tool invocation to the proxy.

        Args:
            tool_name:  Name of the MCP tool (e.g. 'search_restaurants').
            arguments:  Tool arguments dict.

        Returns:
            Parsed JSON response from the MCP server.

        Raises:
            MCPError: On network errors, timeouts, or non-200 responses.
        """
        payload = {
            "jsonrpc": "2.0",
            "id": str(uuid.uuid4()),
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments,
            },
        }

        url = f"{self.proxy_url}/mcp/food"
        logger.info(f"MCP call: {tool_name} → {url}")
        logger.debug(f"MCP payload: {json.dumps(arguments, indent=2)}")

        try:
            response = requests.post(
                url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=self.timeout,
            )
        except requests.exceptions.Timeout:
            logger.error(f"MCP timeout after {self.timeout}s: {tool_name}")
            raise MCPError(f"MCP request timed out after {self.timeout}s")
        except requests.exceptions.ConnectionError as e:
            logger.error(f"MCP connection failed: {e}")
            raise MCPError(
                "Cannot connect to MCP proxy. Is server.js running on "
                f"{self.proxy_url}? Start it with: node server.js"
            )
        except requests.exceptions.RequestException as e:
            logger.error(f"MCP request error: {e}")
            raise MCPError(f"MCP request failed: {e}")

        if response.status_code == 401:
            logger.error("MCP proxy: not authenticated")
            raise MCPError(
                "MCP proxy is not authenticated. Visit "
                f"{self.proxy_url}/auth/start to authenticate with Swiggy."
            )

        if response.status_code != 200:
            logger.error(f"MCP HTTP {response.status_code}: {response.text[:300]}")
            raise MCPError(f"MCP returned HTTP {response.status_code}")

        try:
            data = response.json()
        except ValueError:
            logger.error(f"MCP non-JSON response: {response.text[:300]}")
            raise MCPError("MCP returned non-JSON response")

        # Handle MCP-level errors
        if "error" in data:
            error_msg = data["error"].get("message", str(data["error"]))
            logger.error(f"MCP error: {error_msg}")
            raise MCPError(f"MCP error: {error_msg}")

        logger.info(f"MCP call {tool_name} succeeded")
        return data

    # ─── Helper: extract text content from MCP response ──────────

    @staticmethod
    def _extract_content(data: dict) -> str:
        """Extract text content from an MCP tool response.

        MCP responses wrap results in a 'result.content' array of
        {type: "text", text: "..."} objects.
        """
        try:
            result = data.get("result", data)
            content = result.get("content", [])
            texts = [c["text"] for c in content if c.get("type") == "text"]
            return "\n".join(texts)
        except (KeyError, TypeError, AttributeError):
            return json.dumps(data)

    @staticmethod
    def _parse_content_json(data: dict) -> dict | list:
        """Extract text content and parse it as JSON."""
        text = MCPClient._extract_content(data)
        try:
            return json.loads(text)
        except (json.JSONDecodeError, TypeError):
            # Return raw text wrapped in a dict if not valid JSON
            return {"raw_response": text}

    # ─── High-level API ───────────────────────────────────────────

    def check_proxy_status(self) -> dict:
        """Check if the MCP proxy is running and authenticated.

        Returns:
            Dict with 'authenticated' and 'has_token' booleans.
        """
        try:
            r = requests.get(
                f"{self.proxy_url}/auth/status",
                timeout=5,
            )
            return r.json()
        except Exception as e:
            raise MCPError(f"Cannot reach MCP proxy: {e}")

    def get_addresses(self) -> dict:
        """Fetch the user's saved delivery addresses.

        Returns:
            Parsed address data from Swiggy.
        """
        logger.info("Fetching saved addresses")
        data = self._call_tool("get_addresses", {})
        return self._parse_content_json(data)

    def fetch_restaurants(self, query: str, address_id: str) -> dict:
        """Search for restaurants available for delivery.

        Args:
            query:      Search query (cuisine, restaurant name, etc.).
            address_id: Delivery address ID from get_addresses.

        Returns:
            Parsed restaurant search results.
        """
        logger.info(f"Searching restaurants: query='{query}', address={address_id}")
        data = self._call_tool("search_restaurants", {
            "query": query,
            "addressId": address_id,
        })
        return self._parse_content_json(data)

    def fetch_menu(self, restaurant_id: str, address_id: str) -> dict:
        """Get the full menu of a restaurant.

        Args:
            restaurant_id: Restaurant ID from search results.
            address_id:    Delivery address ID.

        Returns:
            Parsed menu data with categories and items.
        """
        logger.info(f"Fetching menu: restaurant={restaurant_id}")
        data = self._call_tool("get_restaurant_menu", {
            "restaurantId": restaurant_id,
            "addressId": address_id,
        })
        return self._parse_content_json(data)

    def search_menu_items(
        self, query: str, address_id: str, restaurant_id: str = None
    ) -> dict:
        """Search for specific dishes across restaurants or within one.

        Args:
            query:         Dish name or keyword.
            address_id:    Delivery address ID.
            restaurant_id: Optional — scope search to one restaurant.

        Returns:
            Parsed menu search results with item details.
        """
        logger.info(f"Searching menu items: query='{query}'")
        args = {"query": query, "addressId": address_id}
        if restaurant_id:
            args["restaurantIdOfAddedItem"] = restaurant_id
        data = self._call_tool("search_menu", args)
        return self._parse_content_json(data)

    def place_order(self, address_id: str) -> dict:
        """Place a food delivery order.

        Requires items to be in the cart already (via update_food_cart).

        Args:
            address_id: Delivery address ID.

        Returns:
            Order confirmation data.
        """
        logger.info(f"Placing order to address={address_id}")
        data = self._call_tool("place_food_order", {
            "addressId": address_id,
        })
        return self._parse_content_json(data)
