import asyncio
from io import BytesIO

import pytest
from fastapi import HTTPException, UploadFile

from auth import get_secret_key
from polygon_upload import CSVPolygonParser, MAX_POLYGON_CSV_BYTES
from report_engine import ReportMetadata, create_title_page


@pytest.mark.parametrize(
    "secret_key",
    [None, "short", "your-secret-key-change-this-placeholder-value"],
)
def test_jwt_secret_rejects_missing_weak_or_placeholder_values(secret_key, monkeypatch):
    if secret_key is None:
        monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError):
        get_secret_key(secret_key)


def test_jwt_secret_accepts_a_strong_configured_value():
    assert get_secret_key("a" * 64) == "a" * 64


def test_polygon_csv_upload_rejects_oversized_content():
    upload = UploadFile(
        filename="polygon.csv",
        file=BytesIO(b"x" * (MAX_POLYGON_CSV_BYTES + 1)),
    )

    with pytest.raises(HTTPException) as error:
        asyncio.run(CSVPolygonParser.parse_csv_file(upload))

    assert error.value.status_code == 413


def test_report_title_page_includes_field_verification_disclaimer():
    metadata = ReportMetadata(
        title="Test report",
        location="Test location",
        coordinates=(-25.0, 28.0),
        mineral="gold",
    )

    page_content = create_title_page(metadata)

    assert any(
        "FIELD VERIFICATION REQUIRED" in element.getPlainText()
        for element in page_content
        if hasattr(element, "getPlainText")
    )