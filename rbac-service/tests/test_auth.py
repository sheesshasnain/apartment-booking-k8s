
def register(client, email="user@example.com"):
    return client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": email,
            "password": "StrongPassword123",
        },
    )


def login(client, email="user@example.com"):
    return client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "StrongPassword123",
        },
    )


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_database_readiness(client):
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_user_registration(client):
    response = register(client)
    assert response.status_code == 201
    assert response.json()["email"] == "user@example.com"
    assert response.json()["role"] == "user"


def test_duplicate_email_rejected(client):
    register(client)
    response = register(client)
    assert response.status_code == 409


def test_successful_login(client):
    register(client)
    response = login(client)
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_incorrect_password_rejected(client):
    register(client)

    response = client.post(
        "/auth/login",
        json={
            "email": "user@example.com",
            "password": "WrongPassword123",
        },
    )

    assert response.status_code == 401


def test_authenticated_user_profile(client):
    register(client)
    token = login(client).json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"


def test_missing_token_rejected(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_invalid_token_rejected(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )
    assert response.status_code == 401


def test_token_verification_returns_permissions(client):
    register(client)
    token = login(client).json()["access_token"]

    response = client.post(
        "/auth/verify",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200

    data = response.json()
    assert data["role"] == "user"
    assert "apartments:read" in data["permissions"]
    assert "bookings:create" in data["permissions"]
    assert "roles:assign" not in data["permissions"]


def test_user_cannot_list_all_users(client):
    register(client)
    token = login(client).json()["access_token"]

    response = client.get(
        "/auth/users",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 403


def test_user_cannot_assign_roles(client):
    register(client)
    token = login(client).json()["access_token"]

    response = client.put(
        "/auth/users/1/role",
        headers={"Authorization": f"Bearer {token}"},
        json={"role": "manager"},
    )

    assert response.status_code == 403


def test_admin_can_list_users(client, admin_token):
    response = client.get(
        "/auth/users",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_admin_can_list_roles(client, admin_token):
    response = client.get(
        "/auth/roles",
        headers={"Authorization": f"Bearer {admin_token}"},
    )

    assert response.status_code == 200

    role_names = {role["name"] for role in response.json()}

    assert role_names == {"user", "manager", "admin"}


def test_admin_can_assign_manager_role(client, admin_token):
    register(client, "customer@example.com")

    response = client.put(
        "/auth/users/2/role",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"role": "manager"},
    )

    assert response.status_code == 200
    assert response.json()["role"] == "manager"


def test_admin_cannot_change_own_role(client, admin_token):
    response = client.put(
        "/auth/users/1/role",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"role": "user"},
    )

    assert response.status_code == 400
