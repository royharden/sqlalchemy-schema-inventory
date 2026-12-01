"""Deterministic inventory of a fixed, synthetic in-memory SQLite schema."""

import json
import sys

from sqlalchemy import Column, Integer, MetaData, Table, Text, create_engine, inspect


def fixture():
    metadata = MetaData()
    Table("teams", metadata,
          Column("id", Integer, primary_key=True, nullable=False),
          Column("name", Text, nullable=False))
    Table("jobs", metadata,
          Column("id", Integer, primary_key=True, nullable=False),
          Column("team_id", Integer, nullable=True))
    return metadata


def inventory(metadata):
    """Create metadata once, inspect it without rows, then dispose the engine."""
    engine = create_engine("sqlite:///:memory:")
    try:
        metadata.create_all(engine)
        inspector = inspect(engine)
        tables = []
        for name in sorted(inspector.get_table_names()):
            columns = [
                {"name": column["name"], "type": str(column["type"]).upper(),
                 "nullable": column["nullable"]}
                for column in sorted(inspector.get_columns(name),
                                     key=lambda column: column["name"])
            ]
            tables.append({"name": name, "columns": columns})
        return {"tables": tables}
    finally:
        engine.dispose()


def render(metadata):
    return json.dumps(inventory(metadata), ensure_ascii=True, separators=(",", ":")) + "\n"


def main():
    if len(sys.argv) != 1:
        raise SystemExit("This synthetic demo accepts no arguments")
    sys.stdout.write(render(fixture()))


if __name__ == "__main__":
    main()
