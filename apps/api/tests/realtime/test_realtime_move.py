from app import websocket_manager as legacy
from app.modules.realtime.websocket import manager as canonical

def test_legacy_shim_points_to_canonical_manager():
    assert legacy.connection_manager is canonical.connection_manager
    assert legacy.ConnectionManager is canonical.ConnectionManager