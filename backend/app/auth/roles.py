from fastapi import HTTPException

# ---------------- ROLES ----------------
OWNER = "owner"
VIEWER = "viewer"
SUPPLIER = "supplier"


# ---------------- ROLE CHECK ----------------
def require_role(current_user, allowed_roles: list):

    user_role = current_user.get("role")

    if user_role not in allowed_roles:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to perform this action"
        )