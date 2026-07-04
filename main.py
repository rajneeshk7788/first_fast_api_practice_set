from fastapi import FastAPI, HTTPException, status
from typing import List

from schemas import UserCreate, UserUpdate, UserOut

app = FastAPI(title="FastAPI Demo")

# Mock database (in-memory)
USERS_DB: dict[int, dict] = {
    1: {
        "id": 1,
        "email": "alice@example.com",
        "username": "alice",
        "full_name": "Alice Smith",
        "is_active": True,
        "password": "hashedpassword123"
    },
    2: {
        "id": 2,
        "email": "bob@example.com",
        "username": "bob",
        "full_name": "Bob Jones",
        "is_active": True,
        "password": "hashedpassword456"
    }
}
user_id_counter = 3


@app.get("/")
def read_root():
    return {"message": "Hello, FastAPI!"}


@app.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate):
    global user_id_counter
    # Check if email already exists
    for u in USERS_DB.values():
        if u["email"] == user.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        if u["username"] == user.username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )

    user_data = user.model_dump()
    user_id = user_id_counter
    user_data["id"] = user_id
    
    # Store in mock DB
    USERS_DB[user_id] = user_data
    user_id_counter += 1
    
    return user_data


@app.get("/users", response_model=List[UserOut])
def get_users():
    return list(USERS_DB.values())


@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int):
    if user_id not in USERS_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    return USERS_DB[user_id]


@app.put("/users/{user_id}", response_model=UserOut)
def update_user(user_id: int, user_update: UserUpdate):
    if user_id not in USERS_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    
    current_user = USERS_DB[user_id]
    update_data = user_update.model_dump(exclude_unset=True)

    # Check for conflicts if email or username is being updated
    for u_id, u in USERS_DB.items():
        if u_id != user_id:
            if "email" in update_data and u["email"] == update_data["email"]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered by another user"
                )
            if "username" in update_data and u["username"] == update_data["username"]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already taken by another user"
                )

    for key, value in update_data.items():
        current_user[key] = value

    USERS_DB[user_id] = current_user
    return current_user


@app.delete("/users/{user_id}", status_code=status.HTTP_200_OK)
def delete_user(user_id: int):
    if user_id not in USERS_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    deleted_user = USERS_DB.pop(user_id)
    return {"status": "success", "message": f"User {deleted_user['username']} deleted successfully"}
