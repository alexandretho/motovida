from pathlib import Path
import sys

import pytest
from sqlalchemy import create_engine, inspect, text

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.migrations import _validate_existing_schema  # noqa: E402


def test_legacy_schema_rejects_incompatible_column_type(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'wrong-type.db'}")
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE users (id TEXT PRIMARY KEY)"))

    with engine.connect() as connection:
        with pytest.raises(RuntimeError, match=r"users.id \(tipo\)"):
            _validate_existing_schema(connection)

    with engine.connect() as connection:
        assert connection.scalar(text("SELECT COUNT(*) FROM users")) == 0
        assert "alembic_version" not in inspect(connection).get_table_names()
