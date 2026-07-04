from pydantic import BaseModel, EmailStr, Field, ConfigDict

class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50, description="The unique username of the user")
    full_name: str | None = Field(None, max_length=100, description="The full name of the user")
    is_active: bool | None = Field(True, description="Whether the user account is active")

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=100, description="The user's password (min 6 characters)")

class UserUpdate(BaseModel):
    email: EmailStr | None = Field(None, description="Updated email address")
    username: str | None = Field(None, min_length=3, max_length=50, description="Updated username")
    full_name: str | None = Field(None, max_length=100, description="Updated full name")
    password: str | None = Field(None, min_length=6, max_length=100, description="Updated password")
    is_active: bool | None = Field(None, description="Updated status of the user account")

class UserOut(UserBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
