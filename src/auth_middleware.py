"""
Firebase Auth Middleware
Verifies Firebase ID tokens and provides @login_required decorator.
"""
import os
import functools
from flask import request, jsonify, g
import json

# Try importing firebase_admin
try:
    import firebase_admin
    from firebase_admin import credentials, auth as firebase_auth
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    print("[AUTH] firebase-admin not installed. Auth will be disabled.")

_initialized = False

def init_firebase():
    """Initialize Firebase Admin SDK."""
    global _initialized
    if _initialized or not FIREBASE_AVAILABLE:
        return

    try:
        # Method 1: Service account JSON file
        cred_path = os.environ.get('FIREBASE_CREDENTIALS_PATH')
        if cred_path and os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
            _initialized = True
            print("[AUTH] ✅ Firebase initialized from credentials file")
            return

        # Method 2: Service account JSON string (for Railway env vars)
        cred_json = os.environ.get('FIREBASE_CREDENTIALS_JSON')
        if cred_json:
            cred_dict = json.loads(cred_json)
            cred = credentials.Certificate(cred_dict)
            firebase_admin.initialize_app(cred)
            _initialized = True
            print("[AUTH] ✅ Firebase initialized from JSON env var")
            return

        # Method 3: Google Cloud default credentials (if running on GCP)
        firebase_admin.initialize_app()
        _initialized = True
        print("[AUTH] ✅ Firebase initialized with default credentials")

    except Exception as e:
        print(f"[AUTH] ⚠️ Firebase init failed: {e}")
        print("[AUTH] Running in NO-AUTH mode (development)")


def verify_token(id_token):
    """Verify a Firebase ID token and return the decoded claims."""
    if not FIREBASE_AVAILABLE or not _initialized:
        return None

    try:
        decoded = firebase_auth.verify_id_token(id_token)
        return decoded
    except firebase_auth.ExpiredIdTokenError:
        return None
    except firebase_auth.InvalidIdTokenError:
        return None
    except Exception as e:
        print(f"[AUTH] Token verification error: {e}")
        return None


def get_current_user():
    """Get the current authenticated user from the request context."""
    return getattr(g, 'current_user', None)


def login_required(f):
    """
    Decorator to protect API routes.
    Extracts and verifies Firebase ID token from Authorization header.
    Falls back to allowing access if Firebase is not configured (dev mode).
    """
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        # Check if auth is configured
        if not FIREBASE_AVAILABLE or not _initialized:
            # Dev mode: allow access, set a mock user
            g.current_user = {
                'uid': 'dev-user',
                'email': 'dev@localhost',
                'name': 'Developer',
                'tier': 'premium'
            }
            return f(*args, **kwargs)

        # Get token from Authorization header
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Missing or invalid authorization header'}), 401

        token = auth_header.split('Bearer ')[1]
        claims = verify_token(token)

        if not claims:
            return jsonify({'error': 'Invalid or expired token'}), 401

        # Set user in request context
        g.current_user = {
            'uid': claims.get('uid'),
            'email': claims.get('email'),
            'name': claims.get('name', ''),
            'picture': claims.get('picture', ''),
            'tier': claims.get('tier', 'free')  # Custom claim
        }

        return f(*args, **kwargs)

    return decorated


def optional_auth(f):
    """
    Decorator that tries to authenticate but allows unauthenticated access.
    Sets g.current_user to None if not authenticated.
    """
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        g.current_user = None

        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            token = auth_header.split('Bearer ')[1]
            claims = verify_token(token)
            if claims:
                g.current_user = {
                    'uid': claims.get('uid'),
                    'email': claims.get('email'),
                    'name': claims.get('name', ''),
                    'tier': claims.get('tier', 'free')
                }

        return f(*args, **kwargs)

    return decorated


# Initialize on import
init_firebase()
