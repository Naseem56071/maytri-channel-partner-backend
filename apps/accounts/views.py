from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import OTPVerification
from .models import User, Role
import random
import json
from django.http import JsonResponse
from django.contrib.auth.hashers import make_password, check_password
from django.core.mail import send_mail
from django.conf import settings
from django.http import HttpResponse
from .decorators import custom_login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import Permission
from django.contrib.auth.decorators import login_required,permission_required

# @permission_required("view_users_list")

def send_otp(request):
    if request.method == "POST":
        # Support both JSON bodies and form-urlencoded requests
        if request.content_type == "application/json":
            try:
                data = json.loads(request.body)
                phone = data.get("phone")
            except json.JSONDecodeError:
                phone = None
        else:
            phone = request.POST.get("phone")
        if not phone:
            return JsonResponse(
                {"status": False, "message": "Phone number is required."}
            )

        if len(phone) != 10 or not phone.isdigit():
            return JsonResponse(
                {"status": False, "message": "Enter a valid 10-digit mobile number."}
            )

        otp = str(random.randint(100000, 999999))

        # This will now successfully print to your Django runserver terminal
        print("=" * 50)
        print("PHONE :", phone)
        print("OTP   :", otp)
        print("=" * 50)

        OTPVerification.objects.update_or_create(
            identifier=phone,
            defaults={
                "otp": otp,
                "is_verified": False,
            },
        )

        return JsonResponse({"status": True, "message": "OTP sent successfully."})

    return JsonResponse({"status": False, "message": "Invalid request."})


def verify_otp(request):

    if request.method == "POST":

        data = json.loads(request.body)

        phone = data.get("phone")
        entered_otp = data.get("otp")

        if not phone or not entered_otp:
            return JsonResponse(
                {"status": False, "message": "Phone number and OTP are required."}
            )

        try:
            otp_record = OTPVerification.objects.get(identifier=phone)

        except OTPVerification.DoesNotExist:
            return JsonResponse({"status": False, "message": "Please send OTP first."})

        if otp_record.is_expired():
            otp_record.delete()
            return JsonResponse(
                {"status": False, "message": "OTP has expired. Please resend OTP."}
            )

        if otp_record.otp != entered_otp:
            return JsonResponse({"status": False, "message": "Invalid OTP."})

        otp_record.is_verified = True
        otp_record.save()

        return JsonResponse(
            {"status": True, "message": "Phone number verified successfully."}
        )

    return JsonResponse({"status": False, "message": "Invalid request."})


def register(request):

    if request.method == "POST":

        title = request.POST.get("title")
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        # pan = request.POST.get("pan")
        # aadhar = request.POST.get("aadhar")
        occupation = request.POST.get("occupation")
        registration_number = request.POST.get("registration_number")
        company_name = request.POST.get("company_name")
        address = request.POST.get("address")
        house_flat_company = request.POST.get("house_flat_company")
        street = request.POST.get("street")
        country = request.POST.get("country")
        state_region = request.POST.get("state_region")
        city = request.POST.get("city")
        zip_pincode = request.POST.get("zip_pincode")

        # Password validation
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("register")

        # Email validation
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect("register")

        # Phone validation
        if User.objects.filter(phone=phone).exists():
            messages.error(request, "Phone number already exists.")
            return redirect("register")

        # OTP verification
        try:
            otp_record = OTPVerification.objects.get(identifier=phone)

        except OTPVerification.DoesNotExist:
            messages.error(request, "Please generate OTP first.")
            return redirect("register")

        if otp_record.is_expired():
            otp_record.delete()
            messages.error(request, "OTP has expired. Please resend OTP.")
            return redirect("register")

        if not otp_record.is_verified:
            messages.error(request, "Please verify your OTP.")
            return redirect("register")

        # Create User
        User.objects.create_user(
            title=title,
            name=name,
            email=email,
            phone=phone,
            password=password,
            # pan=pan.upper() if pan else "",
            # aadhar=aadhar,
            occupation=occupation,
            registration_number=registration_number,
            company_name=company_name,
            address=address,
            house_flat_company=house_flat_company,
            street=street,
            country=country,
            state_region=state_region,
            city=city,
            zip_pincode=zip_pincode,
        )

        # Remove OTP after successful registration
        otp_record.delete()

        messages.success(request, "Registration successful. Please login.")

        return redirect("login")

    return render(request, "accounts/register.html")


def login_view(request):

    if request.method == "POST":

        identifier = request.POST.get("identifier")
        password = request.POST.get("password")

        # Login with Email
        user = authenticate(request, email=identifier, password=password)

        # If email login fails, try phone
        if user is None:
            from .models import User

            try:
                user_obj = User.objects.get(phone=identifier)

                user = authenticate(request, email=user_obj.email, password=password)

            except User.DoesNotExist:
                user = None

        if user:

            login(request, user)

            messages.success(request, f"Welcome {user.name}")

            return redirect("dashboard")

        messages.error(request, "Invalid Email/Phone or Password")

        return redirect("login")

    return render(request, "accounts/login.html")


def logout_view(request):

    logout(request)

    messages.success(request, "Logged out successfully.")

    return redirect("login")


def forgot_password(request):

    if request.method == "POST":

        email = request.POST.get("email")

        if not email:
            messages.error(request, "Please enter your email.")
            return redirect("forgot-password")

        user = User.objects.filter(email=email).first()

        if not user:
            messages.error(request, "Email address not found.")
            return redirect("forgot-password")

        otp = str(random.randint(100000, 999999))

        # Save or update OTP in database
        OTPVerification.objects.update_or_create(
            identifier=email,
            defaults={
                "otp": otp,
                "is_verified": False,
            },
        )

        try:
            send_mail(
                subject="Password Reset OTP",
                message=f"""Hello {user.name},Your OTP for resetting your password is:
                {otp}This OTP is valid for 5 minutes.Thank you,Maytri Team""",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )

        except Exception:
            print("=" * 60)
            print("PASSWORD RESET OTP:", otp)
            print("EMAIL:", email)
            print("=" * 60)

        messages.success(request, "OTP has been sent to your registered email.")

        return redirect("reset-password")

    return render(request, "accounts/forgot_password.html")


def reset_password(request):

    if request.method == "POST":

        email = request.POST.get("email").strip()
        otp = request.POST.get("otp").strip()
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        # Check Email
        try:
            user = User.objects.get(email=email)

        except User.DoesNotExist:
            messages.error(request, "Email address not found.")
            return redirect("reset-password")

        # Password Match
        if new_password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("reset-password")

        # Password Length
        if len(new_password) < 8:
            messages.error(request, "Password must be at least 8 characters.")
            return redirect("reset-password")

        # Check OTP
        try:
            otp_record = OTPVerification.objects.get(identifier=email)

        except OTPVerification.DoesNotExist:
            messages.error(request, "Please request OTP first.")
            return redirect("forgot-password")

        # OTP Expired
        if otp_record.is_expired():
            otp_record.delete()
            messages.error(request, "OTP has expired. Please request a new OTP.")
            return redirect("forgot-password")

        # Invalid OTP
        if otp_record.otp != otp:
            messages.error(request, "Invalid OTP.")
            return redirect("reset-password")

        # Optional: Check Verification Status
        if hasattr(otp_record, "is_verified") and not otp_record.is_verified:
            messages.error(request, "Please verify your OTP first.")
            return redirect("reset-password")

        # Prevent using the same password
        if user.check_password(new_password):
            messages.error(
                request, "New password cannot be the same as your old password."
            )
            return redirect("reset-password")

        # Update Password
        user.set_password(new_password)
        user.save()

        # Delete OTP Record
        otp_record.delete()

        messages.success(request, "Password reset successfully. Please login.")

        return redirect("login")

    return render(request, "accounts/reset_password.html")


@custom_login_required
def dashboard(request):
    return render(request, "base.html")


def send_test_email(request):
    try:
        send_mail(
            subject="Welcome to Maytri",
            message="This is a test email from Django. send by Naseem to test mails are sending or not.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=["mohammednaseem56071@gmail.com"],
            fail_silently=False,
        )
        return HttpResponse("Email sent successfully!")
    except Exception as e:
        return HttpResponse(f"Failed to send email: {e}")


def role_list(request):

    roles = Role.objects.prefetch_related("permissions", "users").all().order_by("id")

    context = {
        "roles": roles,
        "total_roles": roles.count(),
    }

    return render(request, "accounts/roles/list.html", context)


def role_create(request):

    permissions = Permission.objects.all().order_by("content_type__app_label", "name")

    if request.method == "POST":

        role = Role.objects.create(
            name=request.POST.get("name"),
            code=request.POST.get("code"),
            description=request.POST.get("description"),
        )

        permission_ids = request.POST.getlist("permissions")

        role.permissions.set(permission_ids)

        return redirect("role-list")

    return render(request, "accounts/roles/create.html", {"permissions": permissions})


def role_edit(request, pk):

    role = get_object_or_404(Role, pk=pk)

    permissions = Permission.objects.all().order_by("content_type__app_label", "name")

    if request.method == "POST":

        role.name = request.POST.get("name")
        role.code = request.POST.get("code")
        role.description = request.POST.get("description")
        role.is_active = request.POST.get("is_active") == "on"

        role.save()

        permission_ids = request.POST.getlist("permissions")
        role.permissions.set(permission_ids)

        return redirect("role-list")

    return render(
        request,
        "accounts/roles/edit.html",
        {
            "role": role,
            "permissions": permissions,
        },
    )


def role_delete(request, pk):

    role = get_object_or_404(Role, pk=pk)

    if request.method == "POST":

        role.delete()

        messages.success(request, "Role deleted successfully.")

        return redirect("role-list")

    return render(request, "accounts/roles/delete.html", {"role": role})


@login_required
def user_list(request):
    users = (
        User.objects.select_related("role")
        .filter(is_superuser=False)
        .order_by("-id")
    )
    roles = Role.objects.all()  # Fetch all roles for the inline dropdown

    context = {
        "users": users,
        "roles": roles,  # Added roles to context
        "total_users": users.count(),
    }

    return render(
        request,
        "accounts/users/list.html",
        context,
    )


@login_required
def assign_role(request, id):
    user_obj = get_object_or_404(User, id=id)

    if request.method == "POST":
        role_id = request.POST.get("role_id")
        if role_id:
            role_obj = get_object_or_404(Role, id=role_id)
            user_obj.role = role_obj
            user_obj.save()
            messages.success(
                request,
                f"Role updated to '{role_obj.name}' for {user_obj.name}.",
            )

    return redirect("user_list")  # Adjust to your list URL name if different


def user_status(request, pk):

    user = get_object_or_404(User, pk=pk)

    if user.is_superuser:
        messages.error(request, "Super Admin status cannot be changed.")
        return redirect("user_list")

    user.is_active = not user.is_active
    user.save()

    if user.is_active:
        messages.success(request, f"{user.name} has been activated.")
    else:
        messages.success(request, f"{user.name} has been deactivated.")

    return redirect("user_list")



def create_user_view(request):
    if request.method == "POST":
        title = request.POST.get("title")
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        password = request.POST.get("password")
        
        # Check if email or phone already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, "A user with this email already exists.")
            return redirect("create_user")
            
        if User.objects.filter(phone=phone).exists():
            messages.error(request, "A user with this phone number already exists.")
            return redirect("create_user")

        # Create user using create_user method to handle password hashing properly
        user = User.objects.create_user(
            username=email,  # Using email as username base or unique identifier
            email=email,
            password=password,
            title=title,
            name=name,
            phone=phone,
            occupation=request.POST.get("occupation", ""),
            company_name=request.POST.get("company_name", ""),
            registration_number=request.POST.get("registration_number", ""),
            address=request.POST.get("address", ""),
            house_flat_company=request.POST.get("house_flat_company", ""),
            street=request.POST.get("street", ""),
            country=request.POST.get("country", ""),
            state_region=request.POST.get("state_region", ""),
            city=request.POST.get("city", ""),
            zip_pincode=request.POST.get("zip_pincode", ""),
        )
        
        messages.success(request, "User created successfully.")
        return redirect("user_details", id=user.id)

    return render(request, "accounts/users/create_user.html")

@login_required
def user_details_view(request, id):
    # Fetch the user by ID (or ensure they can only view their own if security requires it)
    user_obj = get_object_or_404(User, id=id)

    context = {
        "user": user_obj,
    }
    return render(request, "accounts/users/details.html", context)


@login_required
def edit_user_profile(request, id):
    user_obj = get_object_or_404(User, id=id)

    if request.method == "POST":
        user_obj.title = request.POST.get("title", user_obj.title)
        user_obj.name = request.POST.get("name", user_obj.name)
        user_obj.phone = request.POST.get("phone", user_obj.phone)
        user_obj.occupation = request.POST.get("occupation", user_obj.occupation)
        user_obj.company_name = request.POST.get(
            "company_name", user_obj.company_name
        )
        user_obj.registration_number = request.POST.get(
            "registration_number", user_obj.registration_number
        )

        # Address Information
        user_obj.address = request.POST.get("address", user_obj.address)
        user_obj.house_flat_company = request.POST.get(
            "house_flat_company", user_obj.house_flat_company
        )
        user_obj.street = request.POST.get("street", user_obj.street)
        user_obj.country = request.POST.get("country", user_obj.country)
        user_obj.state_region = request.POST.get(
            "state_region", user_obj.state_region
        )
        user_obj.city = request.POST.get("city", user_obj.city)
        user_obj.zip_pincode = request.POST.get(
            "zip_pincode", user_obj.zip_pincode
        )

        user_obj.save()
        messages.success(request, "Your profile has been updated successfully.")
        return redirect("user_details", id=user_obj.id)

    context = {
        "user": user_obj,
    }
    return render(request, "accounts/users/edit_profile.html", context)


@login_required
def delete_user_account(request, id):
    user_obj = get_object_or_404(User, id=id)

    if request.method == "POST":
        user_obj.delete()
        messages.success(request, "Your account has been deleted successfully.")
        return redirect("register")

    context = {
        "user": user_obj,
    }
    return render(request, "accounts/users/delete_confirm.html", context)