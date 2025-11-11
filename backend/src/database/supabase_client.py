"""Supabase client initialization and configuration."""
from supabase import create_client, Client
from src.shared.settings import settings
from typing import Optional


def get_supabase_client() -> Client:
    """
    Create and return a Supabase client instance.
    
    Returns:
        Client: Configured Supabase client
    """
    return create_client(settings.supabase_url, settings.supabase_key)


def get_supabase_client_with_token(token: str) -> Client:
    """
    Create and return a Supabase client instance with user's JWT token.
    This is needed for Row Level Security (RLS) to work correctly.
    
    Args:
        token: User's JWT access token
        
    Returns:
        Client: Configured Supabase client with user token
    """
    # Create client with the anon key
    client = create_client(settings.supabase_url, settings.supabase_key)
    
    # Set the session with the user's token
    # This is the proper way to authenticate the client for RLS
    try:
        # Use set_session to set the access token
        # The Supabase client will use this for subsequent requests
        # Note: set_session expects both tokens, but for RLS we mainly need access_token
        try:
            client.auth.set_session(access_token=token, refresh_token=token)
        except (TypeError, ValueError):
            # If set_session doesn't work, we'll set headers directly
            pass
        
        # CRITICAL: Set headers directly on the postgrest client
        # The postgrest client is what actually makes database requests
        # and it needs the Authorization header for RLS to work
        if hasattr(client, 'postgrest'):
            # The postgrest client uses httpx for HTTP requests
            # We need to set default headers on the httpx client
            try:
                # Try to access the httpx client through various paths
                postgrest = client.postgrest
                
                # Method 1: Direct session access
                if hasattr(postgrest, 'session'):
                    postgrest.session.headers.update({
                        "Authorization": f"Bearer {token}",
                        "apikey": settings.supabase_key,
                    })
                
                # Method 2: Access through _client or client attribute
                for attr_name in ['_client', 'client', '_session', 'session']:
                    if hasattr(postgrest, attr_name):
                        session_obj = getattr(postgrest, attr_name)
                        if hasattr(session_obj, 'headers'):
                            session_obj.headers.update({
                                "Authorization": f"Bearer {token}",
                                "apikey": settings.supabase_key,
                            })
                            break
                
                # Method 3: Monkey-patch the table method to add headers
                # This ensures headers are set on every request
                original_table = client.table
                def table_with_auth(table_name: str):
                    table = original_table(table_name)
                    # Set headers on the table's session if it exists
                    if hasattr(table, 'session') and hasattr(table.session, 'headers'):
                        table.session.headers.update({
                            "Authorization": f"Bearer {token}",
                            "apikey": settings.supabase_key,
                        })
                    return table
                client.table = table_with_auth
                
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error setting postgrest headers: {e}")
    except Exception as e:
        # If set_session fails, try to set headers directly
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"Could not set session, trying direct headers: {e}")
        
        # Fallback: try to set headers on various client attributes
        try:
            if hasattr(client, 'postgrest'):
                # Try to find the httpx client
                for attr in ['session', '_client', 'client']:
                    if hasattr(client.postgrest, attr):
                        obj = getattr(client.postgrest, attr)
                        if hasattr(obj, 'headers'):
                            obj.headers.update({
                                "Authorization": f"Bearer {token}",
                                "apikey": settings.supabase_key,
                            })
                            break
        except Exception as e2:
            logger.error(f"Could not set token headers: {e2}")
    
    return client


def get_supabase_service_client() -> Client:
    """
    Create and return a Supabase client with service role key.
    Use this for admin operations that require elevated permissions.
    
    Returns:
        Client: Configured Supabase client with service role
    """
    if not settings.supabase_service_role_key:
        raise ValueError("SUPABASE_SERVICE_ROLE_KEY not configured")
    return create_client(settings.supabase_url, settings.supabase_service_role_key)


# Global client instance (lazy initialization)
_supabase_client: Client | None = None


def get_client() -> Client:
    """
    Get or create the global Supabase client instance.
    
    Returns:
        Client: Global Supabase client
    """
    global _supabase_client
    if _supabase_client is None:
        _supabase_client = get_supabase_client()
    return _supabase_client
