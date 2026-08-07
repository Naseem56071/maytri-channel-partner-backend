from ninja import NinjaAPI
from apps.accounts.api import router as accounts_router

# Initialize the global Django Ninja API instance
api = NinjaAPI(
    title="Maytri Authentication & Core API",
    version="1.0.0",
    description="Backend API for user authentication, OTP verification, and registration."
)

# Register app routers under specific prefixes
api.add_router("/accounts/", accounts_router)