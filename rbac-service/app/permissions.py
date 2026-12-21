USER_PERMISSIONS = {
    "apartments:read",
    "bookings:create",
    "bookings:read_own",
    "bookings:cancel_own",
}

MANAGER_PERMISSIONS = USER_PERMISSIONS | {
    "apartments:manage",
    "bookings:read_all",
}

ADMIN_PERMISSIONS = MANAGER_PERMISSIONS | {
    "users:manage",
    "roles:assign",
}

ROLE_PERMISSIONS = {
    "user": USER_PERMISSIONS,
    "manager": MANAGER_PERMISSIONS,
    "admin": ADMIN_PERMISSIONS,
}
