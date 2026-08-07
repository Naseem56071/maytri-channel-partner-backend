import random
from ninja import Router
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.conf import settings
from django.http import HttpRequest
from .models import User, OTPVerification
from django.utils import timezone
from datetime import timedelta
from .schemas import (
    SendOTPSchema,
    VerifyOTPSchema,
    RegisterSchema,
    LoginSchema,
    ForgotPasswordSchema,
    ResetPasswordSchema,
)

router = Router()

@router.post("/send-otp")
def send_otp_api(request: HttpRequest, payload: SendOTPSchema):
    otp_code = str(random.randint(100000, 999999))
    
    print("=" * 60)
    print(f"REGISTRATION OTP FOR {payload.phone}:", otp_code)
    print("=" * 60)

    OTPVerification.objects.update_or_create(
        identifier=payload.phone,
        defaults={"otp": otp_code, "created_at": timezone.now()}
    )

    return {"status": True, "message": "OTP Generated and stored in DB. Check terminal."}


@router.post("/verify-otp")
def verify_otp_api(request: HttpRequest, payload: VerifyOTPSchema):
    try:
        otp_record = OTPVerification.objects.get(identifier=payload.phone)
    except OTPVerification.DoesNotExist:
        return 400, {"status": False, "message": "No OTP request found. Please request a new OTP."}

    if otp_record.is_expired():
        otp_record.delete()
        return 400, {"status": False, "message": "OTP has expired. Please request a new one."}

    if payload.otp != otp_record.otp:
        return 400, {"status": False, "message": "Invalid OTP code."}

    otp_record.delete()

    request.session[f"verified_{payload.phone}"] = True

    return {"status": True, "message": "Phone number verified successfully!"}


@router.post("/register")
def register_api(request: HttpRequest, payload: RegisterSchema):
    if payload.password != payload.confirm_password:
        return 400, {"error": "Passwords do not match."}

    if User.objects.filter(email=payload.email).exists():
        return 400, {"error": "Email already exists."}

    if User.objects.filter(phone=payload.phone).exists():
        return 400, {"error": "Phone number already exists."}

    session_key = f"verified_{payload.phone}"
    is_verified = request.session.get(session_key, False)

    if not is_verified:
        return 400, {"error": "Phone number is unverified. Please verify via OTP first."}

    User.objects.create(
        title=payload.title,
        name=payload.name,
        email=payload.email,
        phone=payload.phone,
        password=make_password(payload.password),
        pan=payload.pan.upper() if payload.pan else "",
        aadhar="[Redacted]",
        occupation=payload.occupation,
        registration_number=payload.registration_number,
        company_name=payload.company_name,
        address=payload.address,
        house_flat_company=payload.house_flat_company,
        street=payload.street,
        country=payload.country,
        state_region=payload.state_region,
        city=payload.city,
        zip_pincode=payload.zip_pincode,
    )

    request.session.pop(session_key, None)

    return {"success": True, "message": "Registration successful! You can now log in."}


@router.post("/login")
def login_api(request: HttpRequest, payload: LoginSchema):
    # Determine if identifier is email or phone
    user_obj = (
        User.objects.filter(email=payload.identifier).first()
        or User.objects.filter(phone=payload.identifier).first()
    )

    if not user_obj:
        return 400, {"error": "Invalid email/phone or password."}

    # Use Django's authenticate backend (passing email/phone as the username field depending on your User model setup)
    user = authenticate(request, username=user_obj.email, password=payload.password)

    if user is not None:
        # Log the user in using Django's auth framework (sets up request.user)
        login(request, user)
        return {"success": True, "message": f"Welcome back, {user.name}!"}
    
    return 400, {"error": "Invalid email/phone or password."}


@router.post("/logout")
def logout_api(request: HttpRequest):
    # Clear the authenticated user state via Django auth logout
    logout(request)
    return {"success": True, "message": "Logged out successfully."}


@router.post("/forgot-password")
def forgot_password_api(request: HttpRequest, payload: ForgotPasswordSchema):
    user = User.objects.filter(email=payload.email).first()

    if not user:
        return 400, {"error": "Email address not found."}

    reset_otp = random.randint(100000, 999999)
    request.session["reset_email"] = payload.email
    request.session["reset_otp"] = str(reset_otp)

    try:
        send_mail(
            subject="Password Reset OTP",
            message=f"Your OTP to reset your password is: {reset_otp}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[payload.email],
            fail_silently=False,
        )
    except Exception:
        print("=" * 60)
        print("PASSWORD RESET EMAIL OTP:", reset_otp)
        print("=" * 60)

    return {"success": True, "message": "An OTP has been sent to your email address."}


@router.post("/reset-password")
def reset_password_api(request: HttpRequest, payload: ResetPasswordSchema):
    if "reset_email" not in request.session:
        return 400, {"error": "Session expired or invalid request."}

    saved_otp = request.session.get("reset_otp")

    if payload.otp != saved_otp:
        return 400, {"error": "Invalid OTP."}

    if payload.new_password != payload.confirm_password:
        return 400, {"error": "Passwords do not match."}

    email = request.session.get("reset_email")
    user = User.objects.filter(email=email).first()
    if user:
        user.password = make_password(payload.new_password)
        user.save()

        request.session.pop("reset_email", None)
        request.session.pop("reset_otp", None)

        return {"success": True, "message": "Password reset successfully! You can now log in."}
    
    return 400, {"error": "User not found."}


@router.get("/send-test-email")
def send_test_email_api(request: HttpRequest):
    try:
        send_mail(
            subject="Welcome to Maytri",
            message="This is a test email from Django. sent by Naseem.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=["mohammednaseeem56071@gmail.com"],
            fail_silently=False,
        )
        return {"success": True, "message": "Email sent successfully!"}
    except Exception as e:
        return 500, {"error": f"Failed to send email: {e}"}