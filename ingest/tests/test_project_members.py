from __future__ import annotations

from .conftest import OTHER_PROJECT_ID, TEST_PROJECT_ID, viewer_headers

VIEWER = "viewer@example.com"
ADMIN = "admin@example.com"
MEMBERS = f"/v1/account/projects/{TEST_PROJECT_ID}/members"
ROTATE = f"/v1/account/projects/{TEST_PROJECT_ID}/rotate-key"


async def _add(client, email, role, actor=None):
    headers = viewer_headers(actor) if actor else viewer_headers()
    return await client.put(MEMBERS, json={"email": email, "role": role}, headers=headers)


async def test_viewer_can_read_but_not_write(client):
    assert (await _add(client, VIEWER, "viewer")).status_code == 200
    headers = viewer_headers(VIEWER, TEST_PROJECT_ID)

    assert (await client.get("/v1/runs", headers=headers)).status_code == 200
    assert (await client.post(ROTATE, headers=headers)).status_code == 403
    assert (await client.delete("/v1/incidents/x/share", headers=headers)).status_code == 403
    assert (await _add(client, "x@example.com", "viewer", VIEWER)).status_code == 403


async def test_membership_does_not_cross_projects(client):
    await _add(client, ADMIN, "admin")

    response = await client.get("/v1/runs", headers=viewer_headers(ADMIN, OTHER_PROJECT_ID))
    assert response.status_code == 404
    response = await client.get(
        f"/v1/account/projects/{OTHER_PROJECT_ID}/members", headers=viewer_headers(ADMIN)
    )
    assert response.status_code == 404


async def test_admin_manages_viewers_but_not_admins(client):
    await _add(client, ADMIN, "admin")

    assert (await _add(client, VIEWER, "viewer", ADMIN)).status_code == 200
    assert (await _add(client, VIEWER, "admin", ADMIN)).status_code == 403
    assert (await client.post(ROTATE, headers=viewer_headers(ADMIN))).status_code == 200


async def test_removed_member_loses_access(client):
    await _add(client, VIEWER, "viewer")
    response = await client.delete(f"{MEMBERS}/{VIEWER}", headers=viewer_headers())
    assert response.status_code == 204

    response = await client.get("/v1/runs", headers=viewer_headers(VIEWER, TEST_PROJECT_ID))
    assert response.status_code == 404
