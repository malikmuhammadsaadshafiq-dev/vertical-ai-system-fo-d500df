"""Pytest configuration and shared fixtures for backend tests."""
import pytest
import asyncio
from datetime import datetime, timedelta
import jwt
import os
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from unittest.mock import AsyncMock, MagicMock, patch

# Import models and database utilities
from core.database import Base


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_db():
    """Create test database and tables."""
    # Use in-memory SQLite for tests
    test_db_url = "sqlite+aiosqlite:///:memory:"
    
    engine = create_async_engine(
        test_db_url,
        echo=False,
        future=True
    )
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Cleanup
    await engine.dispose()


@pytest.fixture
async def db_session(test_db):
    """Provide database session for tests."""
    async_session = sessionmaker(
        test_db, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        yield session


@pytest.fixture
def app(db_session):
    """Create FastAPI test app with database."""
    from main import app
    
    # Override database dependency
    async def get_db_override():
        yield db_session
    
    from core.database import get_db
    app.dependency_overrides[get_db] = get_db_override
    
    yield app
    
    app.dependency_overrides.clear()


@pytest.fixture
def client_jwt():
    """Generate valid JWT token for testing."""
    payload = {
        "email": "lawyer@legal.com",
        "exp": datetime.utcnow() + timedelta(hours=1),
        "sub": "test-user"
    }
    secret = os.getenv("JWT_SECRET", "test-secret")
    token = jwt.encode(payload, secret, algorithm="HS256")
    return token


@pytest.fixture
def expired_jwt():
    """Generate expired JWT token for testing."""
    payload = {
        "email": "lawyer@legal.com",
        "exp": datetime.utcnow() - timedelta(hours=1),
        "sub": "test-user"
    }
    secret = os.getenv("JWT_SECRET", "test-secret")
    token = jwt.encode(payload, secret, algorithm="HS256")
    return token


@pytest.fixture
def invalid_jwt():
    """Generate invalid JWT token."""
    return "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalid.invalid"


@pytest.fixture
async def authenticated_headers(client_jwt):
    """Get headers with valid JWT."""
    return {"Authorization": f"Bearer {client_jwt}"}


@pytest.fixture
def mock_llm_client():
    """Mock LLM client for extraction tests."""
    mock = AsyncMock()
    mock.complete_with_tools = AsyncMock(
        return_value={
            "parties": ["Acme Corp", "TechStart Inc"],
            "effective_date": "2024-05-01",
            "governing_law": "New York"
        }
    )
    return mock


@pytest.fixture
def mock_pdf_parser():
    """Mock PDF parser."""
    mock = AsyncMock()
    mock.extract_text = AsyncMock(
        return_value="""
        Non-Disclosure Agreement
        Parties: Acme Corporation, TechStart Inc
        Effective Date: May 1, 2024
        Governing Law: New York
        """
    )
    return mock


@pytest.fixture
async def sample_pdf_content():
    """Create sample PDF content for testing."""
    pdf_header = b"%PDF-1.4\n"
    pdf_content = b"Sample PDF contract content for testing."
    pdf_footer = b"\n%%EOF"
    return pdf_header + pdf_content + pdf_footer


@pytest.fixture
async def sample_docx_content():
    """Create sample DOCX content for testing."""
    # Minimal DOCX (ZIP) structure
    docx_header = b"PK\x03\x04"
    docx_content = b"\x14\x00\x06\x00\x08\x00" + b"\x00" * 100
    return docx_header + docx_content


@pytest.fixture
def valid_email():
    """Valid email for testing."""
    return "test@legal.com"


@pytest.fixture
def invalid_email():
    """Invalid email for testing."""
    return "not-an-email"


@pytest.fixture
def test_user_data():
    """Test user data."""
    return {
        "email": "user@legal.com",
        "name": "Test User",
        "company": "Test Law Firm"
    }


@pytest.fixture
def test_document_data():
    """Test document data."""
    return {
        "filename": "test_contract.pdf",
        "file_type": "application/pdf",
        "size_bytes": 12345,
        "status": "PENDING"
    }


@pytest.fixture
def test_extraction_data():
    """Test extraction result data."""
    return {
        "parties": ["Party A", "Party B"],
        "effective_date": "2024-01-01",
        "governing_law": "New York",
        "contract_type": "NDA",
        "risk_flags": ["missing_signature_block"]
    }


@pytest.fixture
def test_lead_data():
    """Test lead data."""
    return {
        "name": "John Lawyer",
        "email": "john@lawfirm.com",
        "company": "Smith & Associates",
        "phone": "+1-555-0123"
    }


# Autouse fixtures for setup/teardown

@pytest.fixture(autouse=True)
async def reset_database(db_session):
    """Reset database between tests."""
    yield
    # Cleanup after test
    await db_session.rollback()


@pytest.fixture(autouse=True)
def mock_external_services():
    """Mock external services like email, LLM, etc."""
    with patch('core.email_client.send_magic_link') as mock_email:
        mock_email.return_value = True
        yield


# Async test helper

def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "asyncio: mark test as an async test"
    )


@pytest.fixture
def anyio_backend():
    """Use asyncio for async tests."""
    return "asyncio"
