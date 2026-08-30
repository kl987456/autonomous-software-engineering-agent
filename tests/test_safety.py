import pytest
from fastapi import HTTPException
from backend.repository import resolve_safe_repository
def test_traversal_rejected(tmp_path):
    safe=tmp_path/"safe"; safe.mkdir()
    with pytest.raises(HTTPException) as error: resolve_safe_repository("../outside",safe)
    assert error.value.status_code==400

