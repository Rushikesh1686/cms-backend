# Routers package init
from routers.auth import router as auth_router
from routers.users import router as users_router
from routers.item import router as items_router
from routers.vendors import router as vendors_router
from routers.outward import router as outwards_router
from routers.inward import router as inwards_router

__all__ = ["auth_router", "users_router", "items_router", "vendors_router", "outwards_router", "inwards_router"]
