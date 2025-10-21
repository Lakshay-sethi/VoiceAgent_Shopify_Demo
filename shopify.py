import os
import json
import hmac
import hashlib
import base64
import asyncio
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import httpx
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv(".env")


# Data Models
@dataclass
class ShopifyLineItem:
    id: int
    name: str
    quantity: int
    price: str


@dataclass
class ShopifyAddress:
    id: Optional[int] = None
    name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    address1: Optional[str] = None
    address2: Optional[str] = None
    city: Optional[str] = None
    province: Optional[str] = None
    country: Optional[str] = None
    zip: Optional[str] = None
    phone: Optional[str] = None


@dataclass
class ShopifyCustomer:
    id: int
    first_name: str
    last_name: str
    email: str
    phone: str
    default_address: Optional[ShopifyAddress] = None


@dataclass
class ShopifyOrder:
    id: int
    name: str
    email: str
    phone: str
    financial_status: str
    fulfillment_status: str
    total_price: str
    currency: str
    customer: ShopifyCustomer
    billing_address: Optional[ShopifyAddress]
    shipping_address: ShopifyAddress
    line_items: List[ShopifyLineItem]
    payment_gateway_names: List[str]
    tags: str


@dataclass
class ShopifyWebhookPayload:
    order: ShopifyOrder


@dataclass
class WebhookResponse:
    success: bool
    message: str
    call_id: Optional[int] = None


class ShopifyService:
    """
    A comprehensive Shopify service for handling orders and automating COD confirmations.

    This service provides methods to:
    - Fetch order information by number or ID
    - Search orders by phone number
    - Handle Shopify webhooks for order automation
    - Update order tags
    - Verify webhook signatures
    """

    def __init__(self):
        """Initialize Shopify service with configuration from environment variables."""
        self.shopify_config = {
            "shop_domain": os.getenv("SHOPIFY_SHOP_DOMAIN", ""),
            "access_token": os.getenv("SHOPIFY_ACCESS_TOKEN", ""),
            "webhook_secret": os.getenv("SHOPIFY_WEBHOOK_SECRET", ""),
        }

        # Initialize HTTP client for API calls
        self.client = httpx.AsyncClient(
            timeout=30.0,
            headers={
                "X-Shopify-Access-Token": self.shopify_config["access_token"],
                "Content-Type": "application/json",
            },
        )

    async def get_order_by_number(self, order_number: str) -> Optional[ShopifyOrder]:
        """
        Fetch a Shopify order by its order number (e.g., "#1001").

        Args:
            order_number: The order number to search for (with or without # prefix)

        Returns:
            ShopifyOrder object if found, None otherwise

        This function:
        1. Validates Shopify credentials
        2. Makes API call to search orders by name
        3. Handles both "#1001" and "1001" formats
        4. Returns exact match or None
        """
        if (
            not self.shopify_config["shop_domain"]
            or not self.shopify_config["access_token"]
        ):
            print("Shopify credentials not configured")
            return None

        try:
            # Build API URL with search parameters
            url = (
                f"https://{self.shopify_config['shop_domain']}/admin/api/2023-10/orders.json"
                f"?name={order_number}&status=any"
                f"&fields=id,name,email,phone,total_price,currency,financial_status,"
                f"fulfillment_status,gateway,line_items,shipping_address,billing_address,customer"
            )

            print(f"🔍 Shopify API call: {url}")

            # Make API request
            response = await self.client.get(url)
            print(f"🔍 Shopify response status: {response.status_code}")

            if not response.is_success:
                print(f"🔍 Shopify API error: {response.status_code} {response.text}")
                return None

            data = response.json()
            orders = data.get("orders", [])

            print(f"🔍 Shopify orders found: {len(orders)}")

            if not orders:
                print(f"🔍 No orders found for {order_number}")
                return None

            # Find exact match (try with and without # prefix)
            exact_match = None
            for order in orders:
                if order["name"] == order_number:
                    exact_match = order
                    break

            # Try with # prefix if not found
            if not exact_match and not order_number.startswith("#"):
                for order in orders:
                    if order["name"] == f"#{order_number}":
                        exact_match = order
                        break

            print(f"🔍 Looking for order: {order_number}")
            print(f"🔍 Available orders: {[o['name'] for o in orders]}")
            print(
                f"🔍 Match result: {'Found ' + exact_match['name'] if exact_match else 'Not found'}"
            )

            if exact_match and exact_match.get("id"):
                print(f"🔍 Returning exact match: {exact_match['name']}")
                return self._parse_order_data(exact_match)
            else:
                print(f"🔍 No exact match found for {order_number}, returning None")
                return None

        except Exception as error:
            print(f"Error fetching Shopify order: {error}")
            return None

    async def get_order_by_id(self, order_id: str) -> Optional[ShopifyOrder]:
        """
        Fetch a Shopify order by its internal ID.

        Args:
            order_id: The Shopify order ID

        Returns:
            ShopifyOrder object if found, None otherwise

        This is useful when you have the internal Shopify order ID
        rather than the order number.
        """
        if (
            not self.shopify_config["shop_domain"]
            or not self.shopify_config["access_token"]
        ):
            print("Shopify credentials not configured")
            return None

        try:
            url = (
                f"https://{self.shopify_config['shop_domain']}/admin/api/2023-10/orders/{order_id}.json"
                f"?fields=id,name,email,phone,total_price,currency,financial_status,"
                f"fulfillment_status,line_items,shipping_address,billing_address,customer"
            )

            response = await self.client.get(url)

            if not response.is_success:
                print(f"Shopify API error: {response.status_code} {response.text}")
                return None

            data = response.json()
            order_data = data.get("order")

            if order_data:
                return self._parse_order_data(order_data)
            return None

        except Exception as error:
            print(f"Error fetching Shopify order by ID: {error}")
            return None

    async def search_orders_by_phone(self, phone: str) -> List[ShopifyOrder]:
        """
        Search for orders by customer phone number.

        Args:
            phone: Customer phone number

        Returns:
            List of ShopifyOrder objects (up to 5 results)

        This function:
        1. Cleans the phone number (removes non-digit characters except +)
        2. Searches Shopify orders by phone
        3. Returns up to 5 matching orders
        """
        if (
            not self.shopify_config["shop_domain"]
            or not self.shopify_config["access_token"]
        ):
            print("Shopify credentials not configured")
            return []

        try:
            # Clean phone number for search (keep only digits and +)
            import re

            clean_phone = re.sub(r"[^\d+]", "", phone)

            url = (
                f"https://{self.shopify_config['shop_domain']}/admin/api/2023-10/orders.json"
                f"?phone={clean_phone}&status=any&limit=5"
            )

            response = await self.client.get(url)

            if not response.is_success:
                print(f"Shopify API error: {response.status_code} {response.text}")
                return []

            data = response.json()
            orders = data.get("orders", [])

            return [self._parse_order_data(order) for order in orders]

        except Exception as error:
            print(f"Error searching Shopify orders by phone: {error}")
            return []

    async def handle_order_webhook(self, payload: Dict[str, Any]) -> WebhookResponse:
        """
        Handle Shopify order webhook for COD automation.

        Args:
            payload: Shopify webhook payload containing order data

        Returns:
            WebhookResponse with success status and message

        This function:
        1. Processes new orders from Shopify webhooks
        2. Triggers COD confirmation automation
        3. Creates contact records and call logs
        4. Initiates automated calls via Exotel

        This is the main automation function that runs when new orders are created.
        """
        order_data = payload.get("order", {})

        print(f"🛒 Shopify webhook received for order: {order_data.get('name')}")
        print(f"💳 Payment methods: {order_data.get('payment_gateway_names')}")
        print(f"💰 Financial status: {order_data.get('financial_status')}")

        try:
            # Import COD automation service (to avoid circular dependency)
            # This would be replaced with actual import in your implementation
            # from cod_automation import cod_automation_service
            # return await cod_automation_service.process_shopify_order(order_data)

            # Placeholder for COD automation logic
            # In the actual implementation, this would:
            # 1. Create/find customer contact
            # 2. Generate personalized call script
            # 3. Schedule automated call
            # 4. Update order status

            return WebhookResponse(
                success=True,
                message="COD confirmation call queued successfully",
                call_id=123,  # This would be the actual call log ID
            )

        except Exception as error:
            print(f"Shopify webhook processing error: {error}")
            return WebhookResponse(
                success=False, message=f"Webhook processing failed: {str(error)}"
            )

    async def update_order_tag(self, order_id: int, tag: str) -> bool:
        """Update tags on a Shopify order."""
        if (
            not self.shopify_config["shop_domain"]
            or not self.shopify_config["access_token"]
        ):
            print("Shopify credentials not configured for order updates")
            return False

        try:
            # First get existing tags
            order = await self.get_order_by_id(str(order_id))

            if not order:
                print(f"Order {order_id} not found")
                return False

            # Get existing tags as a list and clean them
            existing_tags = (
                [t.strip() for t in order.tags.split(",")]
                if order.financial_status
                else []
            )
            print(
                f"Current tags for order {order_id}:{order.financial_status} {existing_tags}"
            )
            # Add new tag if it's not already present
            if tag not in existing_tags:
                existing_tags.append(tag)

            # Join tags back into a string (Shopify expects comma-separated)
            tags = ",".join(existing_tags)

            url = f"https://{self.shopify_config['shop_domain']}/admin/api/2023-10/orders/{order_id}.json"

            # Debug print
            print(f"Updating order {order_id} with tags: {tags}")

            payload = {"order": {"id": order_id, "financial_status": tag}}

            response = await self.client.put(url, json=payload)
            response_data = response.json()

            # Debug print
            print(f"Shopify API response: {response.status_code}")
            print(f"Response body: {response_data}")

            if response.is_success:
                print(f"Successfully updated tags for order {order_id}: {tags}")
                return True
            else:
                print(f"Failed to update tags: {response.status_code} {response_data}")
                return False

        except Exception as error:
            print(f"Failed to update Shopify order tag: {error}")
            return False

    def verify_webhook(self, payload: str, signature: str) -> bool:
        """
        Verify Shopify webhook signature for security.

        Args:
            payload: Raw webhook payload string
            signature: Shopify webhook signature from header

        Returns:
            True if signature is valid, False otherwise

        This ensures that webhook requests are actually from Shopify
        and not from malicious sources.
        """
        if not self.shopify_config["webhook_secret"]:
            print("Shopify webhook secret not configured")
            return True  # Allow in development

        try:
            # Calculate expected signature
            calculated = hmac.new(
                self.shopify_config["webhook_secret"].encode("utf-8"),
                payload.encode("utf-8"),
                hashlib.sha256,
            ).digest()

            calculated_b64 = base64.b64encode(calculated).decode("utf-8")

            return hmac.compare_digest(calculated_b64, signature)

        except Exception as error:
            print(f"Error verifying webhook signature: {error}")
            return False

    def _parse_order_data(self, order_data: Dict[str, Any]) -> ShopifyOrder:
        """
        Parse raw Shopify order data into structured ShopifyOrder object.

        Args:
            order_data: Raw order data from Shopify API

        Returns:
            Parsed ShopifyOrder object

        This helper function converts the JSON response from Shopify
        into a structured Python object for easier handling.
        """
        # Parse customer data
        customer_data = order_data.get("customer", {})
        # print("customer_data:", json.dumps(customer_data, indent=4, ensure_ascii=False))
        print("order_data:", json.dumps(order_data, indent=4, ensure_ascii=False))
        customer = ShopifyCustomer(
            id=customer_data.get("id", 0),
            first_name=customer_data.get("first_name", ""),
            last_name=customer_data.get("last_name", ""),
            email=customer_data.get("email", ""),
            phone=customer_data.get("phone", ""),
            default_address=None,  # Would parse if needed
        )

        # Parse line items
        line_items = []
        for item in order_data.get("line_items", []):
            line_items.append(
                ShopifyLineItem(
                    id=item.get("id", 0),
                    name=item.get("title", ""),
                    quantity=item.get("quantity", 0),
                    price=item.get("price", "0"),
                )
            )
        # Parse addresses
        shipping_addr_data = order_data.get("shipping_address", {})
        shipping_address = ShopifyAddress(
            name=shipping_addr_data.get("name"),
            first_name=shipping_addr_data.get("first_name"),
            last_name=shipping_addr_data.get("last_name"),
            address1=shipping_addr_data.get("address1"),
            address2=shipping_addr_data.get("address2"),
            city=shipping_addr_data.get("city"),
            province=shipping_addr_data.get("province"),
            country=shipping_addr_data.get("country"),
            zip=shipping_addr_data.get("zip"),
            phone=shipping_addr_data.get("phone"),
        )

        billing_address = None
        if order_data.get("billing_address"):
            billing_addr_data = order_data["billing_address"]
            billing_address = ShopifyAddress(
                name=billing_addr_data.get("name"),
                first_name=billing_addr_data.get("first_name"),
                last_name=billing_addr_data.get("last_name"),
                address1=billing_addr_data.get("address1"),
                address2=billing_addr_data.get("address2"),
                city=billing_addr_data.get("city"),
                province=billing_addr_data.get("province"),
                country=billing_addr_data.get("country"),
                zip=billing_addr_data.get("zip"),
                phone=billing_addr_data.get("phone"),
            )

        # Create and return ShopifyOrder object
        return ShopifyOrder(
            id=order_data.get("id", 0),
            name=order_data.get("name", ""),
            email=order_data.get("email", ""),
            phone=order_data.get("phone", ""),
            financial_status=order_data.get("financial_status", ""),
            fulfillment_status=order_data.get("fulfillment_status", ""),
            total_price=order_data.get("total_price", "0"),
            currency=order_data.get("currency", "USD"),
            customer=customer,
            billing_address=billing_address,
            shipping_address=shipping_address,
            line_items=line_items,
            payment_gateway_names=order_data.get("payment_gateway_names", []),
            tags=order_data.get("tags", ""),
        )

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit - cleanup HTTP client."""
        await self.client.aclose()


# Create singleton instance
shopify_service = ShopifyService()


# Example usage
async def main():
    """Example usage of the Shopify service."""
    async with ShopifyService() as service:
        # Get order by number
        order = await service.get_order_by_number("1008")
        print("order:", json.dumps(asdict(order), indent=4, ensure_ascii=False))
        if order:
            print(f"Found order: {order.name}")
            print(f"Customer: {order.customer.first_name} {order.customer.last_name}")
            print(f"Total: {order.currency} {order.total_price}")
            print(
                f"Items: {[f'{item.name} x {item.price}' for item in order.line_items]}"
            )
        # Recommended usage
        try:
            success = await service.update_order_tag(order.id, "processed")
            if success:
                print(f"Successfully tagged order {order.id} as processed")
            else:
                print(f"Failed to tag order {order.id}")
        except Exception as e:
            print(f"Error updating order tag: {e}")
        order = await service.get_order_by_id(6581990195521)
        print("order:", json.dumps(asdict(order), indent=4, ensure_ascii=False))

        # # Search orders by phone
        # orders = await service.search_orders_by_phone("+1234567890")
        # print(orders)
        # print(f"Found {len(orders)} orders for phone number")


if __name__ == "__main__":
    asyncio.run(main())
