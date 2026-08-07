from functools import wraps
from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages

def custom_login_required(view_func):
    """
    Custom decorator that checks if the user is authenticated.
    Sends a warning message and redirects to the login page if not.
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            return view_func(request, *args, **kwargs)
        
        # Add a flash message for the user
        messages.warning(request, "Please log in to access this page.")
        
        # Redirect to your login URL name
        login_url = reverse('login')
        return redirect(login_url)
        
    return wrapper




def permission_required(required_code):
    """Decorator to restrict view access based on Role permissions and superuser privileges."""

    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            # 1. Check authentication status
            if not request.user.is_authenticated:
                messages.warning(request, "Please log in to continue.")
                return redirect("login")  # Ensure 'login' matches your URL name

            # 2. Superusers bypass all permission barriers
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            # 3. Verify user's assigned role and check associated permissions
            user_role = getattr(request.user, "role", None)
            if user_role and user_role.is_active:
                # Queries the ManyToMany relationship utilizing your model configuration
                has_permission = user_role.permissions.filter(
                    code=required_code
                ).exists()

                if has_permission:
                    return view_func(request, *args, **kwargs)

            # 4. Deny access if unauthorized or missing permission
            messages.error(
                request, "You do not have the required permissions to access this page."
            )
            return redirect("dashboard")

        return _wrapped_view

    return decorator