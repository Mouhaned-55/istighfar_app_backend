import pytest
from fastapi.testclient import TestClient


def test_list_adhkar_returns_defaults(client: TestClient) -> None:
    response = client.get("/adhkar")

    assert response.status_code == 200
    body = response.json()
    assert [d["text"] for d in body] == [
        "أستغفر الله",
        "سبحان الله",
        "الحمد لله",
        "الله أكبر",
        "لا إله إلا الله",
    ]
    assert body[0] == {
        "id": 1,
        "text": "أستغفر الله",
        "transliteration": "Astaghfirullah",
        "target_count": None,
    }


def test_create_dhikr_returns_201_with_id(client: TestClient) -> None:
    response = client.post(
        "/adhkar",
        json={
            "text": "سبحان الله وبحمده",
            "transliteration": "SubhanAllahi wa bihamdihi",
            "target_count": 100,
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["text"] == "سبحان الله وبحمده"
    assert body["transliteration"] == "SubhanAllahi wa bihamdihi"
    assert body["target_count"] == 100


def test_create_dhikr_defaults_target_count_to_33(client: TestClient) -> None:
    response = client.post("/adhkar", json={"text": "حسبي الله"})

    assert response.status_code == 201
    assert response.json()["target_count"] == 33


@pytest.mark.parametrize("target_count", [0, -5])
def test_create_dhikr_rejects_non_positive_target_count(
    client: TestClient, target_count: int
) -> None:
    response = client.post(
        "/adhkar", json={"text": "حسبي الله", "target_count": target_count}
    )

    assert response.status_code == 422


@pytest.mark.parametrize("text", ["", "   "])
def test_create_dhikr_rejects_blank_text(client: TestClient, text: str) -> None:
    response = client.post("/adhkar", json={"text": text})

    assert response.status_code == 422


def test_create_dhikr_rejects_text_over_200_chars(client: TestClient) -> None:
    response = client.post("/adhkar", json={"text": "a" * 201})

    assert response.status_code == 422


def test_create_dhikr_assigns_different_ids(client: TestClient) -> None:
    first = client.post("/adhkar", json={"text": "حسبي الله"})
    second = client.post("/adhkar", json={"text": "لا حول ولا قوة إلا بالله"})

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] != second.json()["id"]


def test_create_dhikr_rejects_duplicate_text(client: TestClient) -> None:
    client.post("/adhkar", json={"text": "حسبي الله"})
    response = client.post("/adhkar", json={"text": "  حسبي الله  "})

    assert response.status_code == 409
    assert response.json() == {"detail": "Dhikr already exists"}


def test_created_dhikr_appears_in_list(client: TestClient) -> None:
    created = client.post("/adhkar", json={"text": "حسبي الله"}).json()

    response = client.get("/adhkar")

    assert created in response.json()


# ---------- GET /adhkar/{id} ----------


def test_get_dhikr_returns_it(client: TestClient) -> None:
    response = client.get("/adhkar/1")

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "text": "أستغفر الله",
        "transliteration": "Astaghfirullah",
        "target_count": None,
    }


def test_get_dhikr_unknown_id_returns_404(client: TestClient) -> None:
    response = client.get("/adhkar/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Dhikr not found"}


def test_get_dhikr_non_integer_id_returns_422(client: TestClient) -> None:
    response = client.get("/adhkar/abc")

    assert response.status_code == 422


# ---------- PATCH /adhkar/{id} ----------


def test_update_dhikr_changes_only_sent_fields(client: TestClient) -> None:
    response = client.patch("/adhkar/1", json={"target_count": 100})

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "text": "أستغفر الله",
        "transliteration": "Astaghfirullah",
        "target_count": 100,
    }


def test_update_dhikr_trims_text(client: TestClient) -> None:
    response = client.patch("/adhkar/1", json={"text": "  حسبي الله  "})

    assert response.status_code == 200
    assert response.json()["text"] == "حسبي الله"


def test_update_dhikr_can_clear_transliteration(client: TestClient) -> None:
    response = client.patch("/adhkar/1", json={"transliteration": None})

    assert response.status_code == 200
    assert response.json()["transliteration"] is None


def test_update_dhikr_is_persisted(client: TestClient) -> None:
    client.patch("/adhkar/1", json={"target_count": 100})

    response = client.get("/adhkar/1")

    assert response.json()["target_count"] == 100


def test_update_dhikr_empty_body_changes_nothing(client: TestClient) -> None:
    before = client.get("/adhkar/1").json()

    response = client.patch("/adhkar/1", json={})

    assert response.status_code == 200
    assert response.json() == before


def test_update_dhikr_unknown_id_returns_404(client: TestClient) -> None:
    response = client.patch("/adhkar/999", json={"target_count": 10})

    assert response.status_code == 404
    assert response.json() == {"detail": "Dhikr not found"}


@pytest.mark.parametrize(
    "body",
    [
        {"text": ""},
        {"text": "   "},
        {"text": "a" * 201},
        {"text": None},
        {"target_count": 0},
        {"target_count": -5},
        {"target_count": None},
    ],
)
def test_update_dhikr_rejects_invalid_body(
    client: TestClient, body: dict[str, object]
) -> None:
    response = client.patch("/adhkar/1", json=body)

    assert response.status_code == 422


def test_update_dhikr_to_existing_text_returns_409(client: TestClient) -> None:
    # Dhikr 2 is "سبحان الله".
    response = client.patch("/adhkar/1", json={"text": "سبحان الله"})

    assert response.status_code == 409
    assert response.json() == {"detail": "Dhikr already exists"}


def test_update_dhikr_keeping_its_own_text_is_allowed(client: TestClient) -> None:
    response = client.patch("/adhkar/1", json={"text": "أستغفر الله"})

    assert response.status_code == 200


# ---------- DELETE /adhkar/{id} ----------


def test_delete_dhikr_returns_204_and_removes_it(client: TestClient) -> None:
    response = client.delete("/adhkar/1")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/adhkar/1").status_code == 404
    assert all(d["id"] != 1 for d in client.get("/adhkar").json())


def test_delete_dhikr_unknown_id_returns_404(client: TestClient) -> None:
    response = client.delete("/adhkar/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Dhikr not found"}


def test_ids_are_not_reused_after_delete(client: TestClient) -> None:
    created = client.post("/adhkar", json={"text": "حسبي الله"}).json()
    client.delete(f"/adhkar/{created['id']}")

    new = client.post("/adhkar", json={"text": "لا حول ولا قوة إلا بالله"}).json()

    assert new["id"] != created["id"]
