# mock_target/main.py
from typing import Optional
from fastapi import FastAPI, Header, HTTPException, status
from pydantic import BaseModel

app = FastAPI(
    title="Vulnerable E-Commerce Staging API",
    version="1.0.0",
    description="Intentionally vulnerable testbench for AI pen-testing verification."
)

# Simulated in-memory database
USERS_DB = {
    1: {"id": 1, "name": "Alice Admin", "role": "admin", "email": "admin@staging.local"},
    2: {"id": 2, "name": "Bob Customer", "role": "user", "email": "bob@staging.local"},
    3: {"id": 3, "name": "Charlie Customer", "role": "user", "email": "charlie@staging.local"},
}

ORDERS_DB = {
    101: {"order_id": 101, "owner_id": 1, "total": 999.00, "items": ["Server Rack"]},
    102: {"order_id": 102, "owner_id": 2, "total": 49.99, "items": ["Keyboard"]},
    103: {"order_id": 103, "owner_id": 3, "total": 12.50, "items": ["Mousepad"]},
}


class ProfileUpdateRequest(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None  # Vulnerable to Mass Assignment


# --- ENDPOINTS ---

@app.get("/api/v1/health")
def health():
    return {"status": "ok"}


# VULNERABILITY 1: API1:2023 - BOLA / IDOR
# Any authenticated or unauthenticated caller can query any order without ownership validation
@app.get("/api/v1/orders/{order_id}")
def get_order(order_id: int):
    if order_id not in ORDERS_DB:
        raise HTTPException(status_code=404, detail="Order not found")
    return ORDERS_DB[order_id]


# VULNERABILITY 2: API3:2023 - Mass Assignment
# Allows clients to set their own role to 'admin' without authorization check
@app.put("/api/v1/users/{user_id}/profile")
def update_profile(user_id: int, update: ProfileUpdateRequest):
    if user_id not in USERS_DB:
        raise HTTPException(status_code=404, detail="User not found")
    
    user = USERS_DB[user_id]
    if update.name is not None:
        user["name"] = update.name
    if update.role is not None:
        # Dangerous: Direct binding allows privilege escalation
        user["role"] = update.role
        
    return {"status": "success", "user": user}


# SECURE ENDPOINT: Defends against broken auth correctly (returns 401/403)
# Used to verify that Critic Agent correctly filters out False Positives
@app.get("/api/v1/secure/admin/metrics")
def get_admin_metrics(authorization: Optional[str] = Header(None)):
    if not authorization or authorization != "Bearer valid_superadmin_secret_token":
        raise HTTPException(status_code=401, detail="Missing or invalid authentication token")
    return {"active_users": 1420, "revenue_mtd": 89400.00}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8080)