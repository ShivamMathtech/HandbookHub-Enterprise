from pathlib import Path

from app.core.security import hash_password, verify_password
from app.sample_pdf import create_sample_pdf


def test_password_hash_round_trip():
    hashed = hash_password("StrongPassword@123")
    assert hashed != "StrongPassword@123"
    assert verify_password("StrongPassword@123", hashed)
    assert not verify_password("wrong-password", hashed)


def test_sample_pdf_generation(tmp_path: Path):
    target = tmp_path / "sample.pdf"
    pages = create_sample_pdf(target, "Test Handbook", "A useful sample", "Test Author")
    assert pages == 14
    assert target.exists()
    assert target.read_bytes().startswith(b"%PDF")
