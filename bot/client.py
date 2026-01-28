"""
Binance Futures Testnet API client.

Handles authentication and communication with the Binance Futures API.
"""

import os
import time
import hmac
import hashlib
from typing import Dict, Optional, Any
from urllib.parse import urlencode

import requests

from .logging_config import logger


class BinanceClientError(Exception):
    """Custom exception for Binance API errors."""
    pass


class BinanceFuturesClient:
    """
    Client for interacting with Binance Futures Testnet API.

    Attributes:
        base_url: Base URL for the Binance Futures Testnet
        api_key: API key for authentication
        api_secret: API secret for signing requests
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        testnet: bool = True
    ):
        """
        Initialize the Binance Futures client.

        Args:
            api_key: Binance API key (reads from BINANCE_API_KEY env if not provided)
            api_secret: Binance API secret (reads from BINANCE_API_SECRET env if not provided)
            testnet: Use testnet (True) or production (False)

        Raises:
            BinanceClientError: If API credentials are not provided
        """
        self.api_key = api_key or os.getenv("BINANCE_API_KEY")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise BinanceClientError(
                "API credentials not found. Please set BINANCE_API_KEY and "
                "BINANCE_API_SECRET environment variables."
            )

        if testnet:
            self.base_url = "https://testnet.binancefuture.com"
        else:
            self.base_url = "https://fapi.binance.com"

        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/json"
        })

        logger.info(f"Initialized Binance Futures client (testnet={testnet})")

    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """
        Generate HMAC SHA256 signature for request authentication.

        Args:
            params: Request parameters

        Returns:
            Hex-encoded signature
        """
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        return signature

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False
    ) -> Dict[str, Any]:
        """
        Make a request to the Binance API.

        Args:
            method: HTTP method (GET, POST, DELETE, etc.)
            endpoint: API endpoint path
            params: Request parameters
            signed: Whether the request requires signature

        Returns:
            JSON response from the API

        Raises:
            BinanceClientError: If the request fails
        """
        url = f"{self.base_url}{endpoint}"
        params = params or {}

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["signature"] = self._generate_signature(params)

        logger.debug(f"Request: {method} {url}")
        logger.debug(f"Parameters: {params}")

        try:
            if method.upper() == "GET":
                response = self.session.get(url, params=params, timeout=10)
            elif method.upper() == "POST":
                response = self.session.post(url, params=params, timeout=10)
            elif method.upper() == "DELETE":
                response = self.session.delete(url, params=params, timeout=10)
            else:
                raise BinanceClientError(f"Unsupported HTTP method: {method}")

            logger.debug(f"Response status: {response.status_code}")
            logger.debug(f"Response body: {response.text}")

            # Parse response
            try:
                data = response.json()
            except ValueError:
                raise BinanceClientError(f"Invalid JSON response: {response.text}")

            # Check for errors
            if response.status_code != 200:
                error_msg = data.get("msg", "Unknown error")
                error_code = data.get("code", "N/A")
                raise BinanceClientError(
                    f"API Error (code {error_code}): {error_msg}"
                )

            return data

        except requests.exceptions.Timeout:
            logger.error("Request timeout")
            raise BinanceClientError("Request timeout - please try again")
        except requests.exceptions.ConnectionError:
            logger.error("Connection error")
            raise BinanceClientError("Connection error - please check your network")
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            raise BinanceClientError(f"Request failed: {str(e)}")

    def ping(self) -> bool:
        """
        Test connectivity to the API.

        Returns:
            True if connection is successful

        Raises:
            BinanceClientError: If connection fails
        """
        try:
            self._request("GET", "/fapi/v1/ping")
            logger.info("API connection successful")
            return True
        except BinanceClientError as e:
            logger.error(f"API connection failed: {e}")
            raise

    def get_server_time(self) -> int:
        """
        Get current server time.

        Returns:
            Server time in milliseconds

        Raises:
            BinanceClientError: If request fails
        """
        response = self._request("GET", "/fapi/v1/time")
        return response["serverTime"]

    def get_exchange_info(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Get exchange trading rules and symbol information.

        Args:
            symbol: Specific symbol to query (optional)

        Returns:
            Exchange information

        Raises:
            BinanceClientError: If request fails
        """
        params = {}
        if symbol:
            params["symbol"] = symbol

        return self._request("GET", "/fapi/v1/exchangeInfo", params=params)

    def get_account_info(self) -> Dict[str, Any]:
        """
        Get current account information.

        Returns:
            Account information including balances

        Raises:
            BinanceClientError: If request fails
        """
        return self._request("GET", "/fapi/v2/account", signed=True)

    def create_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC",
        **kwargs
    ) -> Dict[str, Any]:
        """
        Create a new order.

        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)
            side: Order side (BUY or SELL)
            order_type: Order type (MARKET, LIMIT, STOP_MARKET, STOP_LIMIT, etc.)
            quantity: Order quantity
            price: Order price (required for LIMIT and STOP_LIMIT orders)
            stop_price: Stop price (required for STOP orders)
            time_in_force: Time in force (GTC, IOC, FOK)
            **kwargs: Additional order parameters

        Returns:
            Order response with order details

        Raises:
            BinanceClientError: If order creation fails
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            **kwargs
        }

        # Add price for LIMIT and STOP_LIMIT orders
        if order_type in ["LIMIT", "STOP_LIMIT", "TAKE_PROFIT_LIMIT"]:
            if price is None:
                raise BinanceClientError(f"Price is required for {order_type} orders")
            params["price"] = price
            params["timeInForce"] = time_in_force

        # Add stop price for STOP orders
        if order_type in ["STOP_MARKET", "STOP_LIMIT", "TAKE_PROFIT_MARKET", "TAKE_PROFIT_LIMIT"]:
            if stop_price is None:
                raise BinanceClientError(f"Stop price is required for {order_type} orders")
            params["stopPrice"] = stop_price

        logger.info(f"Creating {order_type} {side} order for {symbol}")
        logger.info(f"Quantity: {quantity}" + (f", Price: {price}" if price else "") + (f", Stop Price: {stop_price}" if stop_price else ""))

        return self._request("POST", "/fapi/v1/order", params=params, signed=True)

    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Query order status.

        Args:
            symbol: Trading pair symbol
            order_id: Order ID

        Returns:
            Order details

        Raises:
            BinanceClientError: If request fails
        """
        params = {
            "symbol": symbol,
            "orderId": order_id
        }
        return self._request("GET", "/fapi/v1/order", params=params, signed=True)

    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel an active order.

        Args:
            symbol: Trading pair symbol
            order_id: Order ID

        Returns:
            Cancellation confirmation

        Raises:
            BinanceClientError: If cancellation fails
        """
        params = {
            "symbol": symbol,
            "orderId": order_id
        }
        logger.info(f"Cancelling order {order_id} for {symbol}")
        return self._request("DELETE", "/fapi/v1/order", params=params, signed=True)

    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        """
        Get all open orders.

        Args:
            symbol: Specific symbol to query (optional)

        Returns:
            List of open orders

        Raises:
            BinanceClientError: If request fails
        """
        params = {}
        if symbol:
            params["symbol"] = symbol

        return self._request("GET", "/fapi/v1/openOrders", params=params, signed=True)

    def close(self):
        """Close the HTTP session."""
        self.session.close()
        logger.info("Closed Binance Futures client session")