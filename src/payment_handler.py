import os
import hmac
import hashlib
import json
import requests
from datetime import datetime

class PaymentHandler:
    def __init__(self, user_manager):
        self.user_manager = user_manager
        
        # LemonSqueezy
        self.ls_api_key = os.environ.get('LEMONSQUEEZY_API_KEY')
        self.ls_webhook_secret = os.environ.get('LEMONSQUEEZY_WEBHOOK_SECRET')
        self.ls_monthly_variant = os.environ.get('LEMONSQUEEZY_MONTHLY_VARIANT_ID')
        
        # NOWPayments
        self.now_api_key = os.environ.get('NOWPAYMENTS_API_KEY')
        self.now_ipn_secret = os.environ.get('NOWPAYMENTS_IPN_SECRET')
        self.now_api_url = 'https://api.nowpayments.io/v1'

    # ==========================================
    # LEMONSQUEEZY (FIAT - CARDS)
    # ==========================================
    
    def verify_lemonsqueezy_webhook(self, signature, payload):
        """Verify the LemonSqueezy webhook signature."""
        if not self.ls_webhook_secret:
            return False
            
        digest = hmac.new(
            self.ls_webhook_secret.encode('utf-8'),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(digest, signature)

    def create_lemonsqueezy_checkout(self, user_id, user_email):
        """Create a LemonSqueezy checkout URL for the premium plan."""
        if not self.ls_api_key or not self.ls_monthly_variant:
            return None, "LemonSqueezy configuration missing"
            
        headers = {
            'Authorization': f'Bearer {self.ls_api_key}',
            'Accept': 'application/vnd.api+json',
            'Content-Type': 'application/vnd.api+json'
        }
        
        data = {
            "data": {
                "type": "checkouts",
                "attributes": {
                    "checkout_data": {
                        "custom": {
                            "user_id": user_id
                        },
                        "email": user_email
                    }
                },
                "relationships": {
                    "store": {
                        "data": {
                            "type": "stores",
                            "id": "1" # Replace with actual store ID if needed, or omit if using variant default
                        }
                    },
                    "variant": {
                        "data": {
                            "type": "variants",
                            "id": self.ls_monthly_variant
                        }
                    }
                }
            }
        }
        
        try:
            # Note: actual API call might differ slightly based on LemonSqueezy v1 docs
            # This is a standard structure. If it fails, fallback to standard link.
            url = 'https://api.lemonsqueezy.com/v1/checkouts'
            response = requests.post(url, headers=headers, json=data)
            
            if response.status_code in [200, 201]:
                result = response.json()
                return result['data']['attributes']['url'], None
            else:
                print(f"[LS] Checkout creation failed: {response.text}")
                return None, f"API Error: {response.status_code}"
        except Exception as e:
            return None, str(e)


    # ==========================================
    # NOWPAYMENTS (CRYPTO)
    # ==========================================
    
    def verify_nowpayments_ipn(self, signature, payload):
        """Verify the NOWPayments IPN signature."""
        if not self.now_ipn_secret:
            return False
            
        digest = hmac.new(
            self.now_ipn_secret.encode('utf-8'),
            payload,
            hashlib.sha512
        ).hexdigest()
        
        return hmac.compare_digest(digest, signature)

    def create_nowpayments_invoice(self, user_id, amount_usd=49.00):
        """Create a NOWPayments invoice for the premium plan."""
        if not self.now_api_key:
            return None, "NOWPayments configuration missing"
            
        headers = {
            'x-api-key': self.now_api_key,
            'Content-Type': 'application/json'
        }
        
        data = {
            "price_amount": amount_usd,
            "price_currency": "usd",
            "order_id": f"sub_{user_id}_{int(datetime.now().timestamp())}",
            "order_description": "Wise Profit Premium Subscription",
            "ipn_callback_url": "https://yourdomain.com/api/payments/webhook/nowpayments",
            "success_url": "https://yourdomain.com/dashboard",
            "cancel_url": "https://yourdomain.com/pricing",
            "custom_data": json.dumps({"user_id": user_id})
        }
        
        try:
            response = requests.post(f"{self.now_api_url}/invoice", headers=headers, json=data)
            
            if response.status_code in [200, 201]:
                result = response.json()
                # Returns the invoice URL to redirect the user to
                return result['invoice_url'], None
            else:
                print(f"[NOWPayments] Invoice creation failed: {response.text}")
                return None, f"API Error: {response.status_code}"
        except Exception as e:
            return None, str(e)


    # ==========================================
    # SHARED SUBSCRIPTION LOGIC
    # ==========================================
    
    def handle_subscription_created(self, user_id):
        """Upgrade the user's tier to premium."""
        print(f"[PaymentHandler] Upgrading user {user_id} to Premium")
        if self.user_manager:
            try:
                # Add update_user_tier method to UserManager if it doesn't exist
                if hasattr(self.user_manager, 'update_user_tier'):
                    self.user_manager.update_user_tier(user_id, 'premium')
                    return True
            except Exception as e:
                print(f"[PaymentHandler] Error updating user tier: {e}")
        return False

    def handle_subscription_expired(self, user_id):
        """Downgrade the user's tier to free."""
        print(f"[PaymentHandler] Downgrading user {user_id} to Free")
        if self.user_manager:
            try:
                if hasattr(self.user_manager, 'update_user_tier'):
                    self.user_manager.update_user_tier(user_id, 'free')
                    return True
            except Exception as e:
                print(f"[PaymentHandler] Error updating user tier: {e}")
        return False
