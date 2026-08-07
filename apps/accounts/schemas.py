from ninja import Schema
from typing import Optional

class SendOTPSchema(Schema):
    phone: str  # or email depending on what you use to send it

class VerifyOTPSchema(Schema):
    phone: str
    otp: str

class RegisterSchema(Schema):
    title: str
    name: str
    email: str
    phone: str
    password: str
    confirm_password: str
    otp: str
    pan: Optional[str] = None
    aadhar: Optional[str] = None
    occupation: Optional[str] = None
    registration_number: Optional[str] = None
    company_name: Optional[str] = None
    address: Optional[str] = None
    house_flat_company: Optional[str] = None
    street: Optional[str] = None
    country: Optional[str] = None
    state_region: Optional[str] = None
    city: Optional[str] = None
    zip_pincode: Optional[str] = None

class LoginSchema(Schema):
    identifier: str  # Email or Phone
    password: str

class ForgotPasswordSchema(Schema):
    email: str

class ResetPasswordSchema(Schema):
    otp: str
    new_password: str
    confirm_password: str