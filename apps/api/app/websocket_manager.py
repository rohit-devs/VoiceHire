"""Deprecated import shim for the canonical real-time connection manager."""
from app.modules.realtime import ConnectionManager, connection_manager

__all__ = ["ConnectionManager", "connection_manager"]