import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
def graphql_client():
    """
    Create an async HTTP client for testing
    the GraphQL endpoint.
    """

    transport = ASGITransport(app=app)

    return AsyncClient(
        transport=transport,
        base_url="http://test"
    )


# ============================================================
# 1. Test Get All Tasks
# ============================================================

@pytest.mark.asyncio
async def test_get_tasks(graphql_client):

    query = """
    query {
        tasks {
            id
            title
            description
            ownerId
        }
    }
    """

    async with graphql_client as client:

        response = await client.post(
            "/graphql",
            json={
                "query": query
            }
        )

    # HTTP request should be successful
    assert response.status_code == 200

    result = response.json()

    # GraphQL should not return errors
    assert "errors" not in result

    # Response should contain data
    assert "data" in result

    # Response should contain tasks
    assert "tasks" in result["data"]

    # tasks should be a list
    assert isinstance(
        result["data"]["tasks"],
        list
    )


# ============================================================
# 2. Test Tasks With Owner
# ============================================================

@pytest.mark.asyncio
async def test_tasks_with_owner(graphql_client):

    query = """
    query {
        tasks {
            id
            title
            description
            ownerId
            owner {
                id
                name
                email
            }
        }
    }
    """

    async with graphql_client as client:

        response = await client.post(
            "/graphql",
            json={
                "query": query
            }
        )

    # HTTP request should be successful
    assert response.status_code == 200

    result = response.json()

    # GraphQL should not return errors
    assert "errors" not in result

    tasks = result["data"]["tasks"]

    # tasks should be a list
    assert isinstance(tasks, list)

    # If there are tasks, verify owner information
    if tasks:

        task = tasks[0]

        assert "owner" in task

        # A task may or may not have an owner
        if task["owner"] is not None:

            assert "id" in task["owner"]
            assert "name" in task["owner"]
            assert "email" in task["owner"]


# ============================================================
# 3. Test Get Task By ID
# ============================================================

@pytest.mark.asyncio
async def test_get_task(graphql_client):

    query = """
    query {
        task(id: 1) {
            id
            title
            description
            ownerId
        }
    }
    """

    async with graphql_client as client:

        response = await client.post(
            "/graphql",
            json={
                "query": query
            }
        )

    # HTTP request should be successful
    assert response.status_code == 200

    result = response.json()

    # GraphQL should not return errors
    assert "errors" not in result

    task = result["data"]["task"]

    # Task with ID 1 should exist
    assert task is not None

    # Verify ID
    assert task["id"] == 1

    # Verify expected fields
    assert "title" in task
    assert "description" in task
    assert "ownerId" in task


# ============================================================
# 4. Test Get Task - Not Found
# ============================================================

@pytest.mark.asyncio
async def test_get_task_not_found(graphql_client):

    query = """
    query {
        task(id: 999999) {
            id
            title
        }
    }
    """

    async with graphql_client as client:

        response = await client.post(
            "/graphql",
            json={
                "query": query
            }
        )

    # GraphQL request itself should succeed
    assert response.status_code == 200

    result = response.json()

    # No GraphQL errors expected
    assert "errors" not in result

    # Task should be None because ID does not exist
    assert result["data"]["task"] is None


# ============================================================
# 5. Test Create Task
# ============================================================

@pytest.mark.asyncio
async def test_create_task(graphql_client):

    mutation = """
    mutation {
        createTask(
            input: {
                title: "Unit Testing Task"
                description: "Created during GraphQL unit testing"
                ownerId: 1
            }
        ) {
            id
            title
            description
            ownerId
        }
    }
    """

    async with graphql_client as client:

        response = await client.post(
            "/graphql",
            json={
                "query": mutation
            }
        )

    # HTTP request should be successful
    assert response.status_code == 200

    result = response.json()

    # GraphQL should not return errors
    assert "errors" not in result

    task = result["data"]["createTask"]

    # Created task should not be None
    assert task is not None

    # Database should generate an ID
    assert task["id"] is not None

    # Verify values we sent
    assert task["title"] == "Unit Testing Task"

    assert (
        task["description"]
        == "Created during GraphQL unit testing"
    )

    assert task["ownerId"] == 1


# ============================================================
# 6. Test Update Task
# ============================================================

@pytest.mark.asyncio
async def test_update_task(graphql_client):

    mutation = """
    mutation {
        updateTask(
            id: 1
            input: {
                title: "Updated Unit Testing Task"
                description: "Updated during GraphQL unit testing"
                ownerId: 1
            }
        ) {
            id
            title
            description
            ownerId
        }
    }
    """

    async with graphql_client as client:

        response = await client.post(
            "/graphql",
            json={
                "query": mutation
            }
        )

    # HTTP request should be successful
    assert response.status_code == 200

    result = response.json()

    # GraphQL should not return errors
    assert "errors" not in result

    task = result["data"]["updateTask"]

    # Task should exist
    assert task is not None

    # Verify task ID
    assert task["id"] == 1

    # Verify updated values
    assert (
        task["title"]
        == "Updated Unit Testing Task"
    )

    assert (
        task["description"]
        == "Updated during GraphQL unit testing"
    )

    assert task["ownerId"] == 1


# ============================================================
# 7. Test Delete Task - Non Existing Task
# ============================================================

@pytest.mark.asyncio
async def test_delete_task(graphql_client):

    mutation = """
    mutation {
        deleteTask(id: 999999)
    }
    """

    async with graphql_client as client:

        response = await client.post(
            "/graphql",
            json={
                "query": mutation
            }
        )

    # HTTP request should be successful
    assert response.status_code == 200

    result = response.json()

    # GraphQL should not return errors
    assert "errors" not in result

    # Non-existing task should return False
    assert result["data"]["deleteTask"] is False


# ============================================================
# 8. Test Invalid GraphQL Query
# ============================================================

@pytest.mark.asyncio
async def test_invalid_graphql_query(graphql_client):

    query = """
    query {
        invalidField
    }
    """

    async with graphql_client as client:

        response = await client.post(
            "/graphql",
            json={
                "query": query
            }
        )

    # GraphQL usually returns HTTP 200 even when
    # the GraphQL operation contains an error.
    assert response.status_code == 200

    result = response.json()

    # There should be GraphQL errors
    assert "errors" in result