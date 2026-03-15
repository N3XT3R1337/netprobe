import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite+aiosqlite:///./test_netprobe.db"

test_engine = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)
test_session = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with test_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
async def setup_database():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


async def test_health_check(client: AsyncClient):
    response = await client.get("/")
    assert response.status_code == 200


async def test_list_hosts(client: AsyncClient):
    response = await client.get("/api/v1/hosts/")
    assert response.status_code == 200


async def test_list_alerts(client: AsyncClient):
    response = await client.get("/api/v1/alerts/")
    assert response.status_code == 200


async def test_dashboard_summary(client: AsyncClient):
    response = await client.get("/api/v1/dashboard/summary")
    assert response.status_code == 200


async def test_list_probes(client: AsyncClient):
    response = await client.get("/api/v1/probes/")
    assert response.status_code == 200


async def test_topology(client: AsyncClient):
    response = await client.get("/api/v1/topology/")
    assert response.status_code == 200
