"""Application checks for the synthetic SQLite inventory."""

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from sqlalchemy import Column, Integer, MetaData, Table, event, func, select
import schema_inventory as app

EXPECTED = {"tables": [
    {"name": "jobs", "columns": [
        {"name": "id", "type": "INTEGER", "nullable": False},
        {"name": "team_id", "type": "INTEGER", "nullable": True}]},
    {"name": "teams", "columns": [
        {"name": "id", "type": "INTEGER", "nullable": False},
        {"name": "name", "type": "TEXT", "nullable": False}]}]}
ROOT = Path(__file__).resolve().parent


class InventoryTests(unittest.TestCase):
    def test_exact_sqlite_contract(self):
        self.assertEqual(app.inventory(app.fixture()), EXPECTED)

    def test_empty_schema(self):
        self.assertEqual(app.inventory(MetaData()), {"tables": []})

    def test_quoted_identifiers(self):
        metadata = MetaData()
        Table('table"quoted', metadata, Column('column"quoted', Integer, nullable=True))
        self.assertEqual(app.inventory(metadata), {"tables": [{
            "name": 'table"quoted', "columns": [
                {"name": 'column"quoted', "type": "INTEGER", "nullable": True}]}]})

    def test_independent_processes_are_byte_identical_and_bounded(self):
        command = [sys.executable, "-B", "-s", str(ROOT / "schema_inventory.py")]
        first = subprocess.check_output(command)
        second = subprocess.check_output(command)
        self.assertEqual(first, second)
        self.assertEqual(first, (json.dumps(EXPECTED, separators=(",", ":")) + "\n").encode())
        for forbidden in (str(ROOT), str(Path.home()), "password", "secret", "token"):
            self.assertNotIn(forbidden.encode(), first)

    def test_no_rows_single_memory_engine_and_disposal(self):
        metadata = app.fixture()
        real_create = app.create_engine
        engines = []
        statements = []

        def create(url):
            self.assertEqual(url, "sqlite:///:memory:")
            engine = real_create(url)
            engines.append(engine)
            event.listen(engine, "before_cursor_execute",
                         lambda conn, cursor, sql, params, ctx, many: statements.append(sql))
            real_dispose = engine.dispose

            def dispose():
                with engine.connect() as connection:
                    for table in metadata.tables.values():
                        count = connection.scalar(select(func.count()).select_from(table))
                        self.assertEqual(count, 0)
                real_dispose()

            engine.dispose = unittest.mock.Mock(side_effect=dispose)
            return engine

        with patch.object(app, "create_engine", side_effect=create):
            self.assertEqual(app.inventory(metadata), EXPECTED)
        self.assertEqual(len(engines), 1)
        engines[0].dispose.assert_called_once_with()
        self.assertFalse(any(sql.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                             for sql in statements))

    def test_disposes_on_inspection_failure(self):
        engine = app.create_engine("sqlite:///:memory:")
        with patch.object(app, "create_engine", return_value=engine), \
                patch.object(app, "inspect", side_effect=RuntimeError("synthetic failure")), \
                patch.object(engine, "dispose", wraps=engine.dispose) as dispose:
            with self.assertRaisesRegex(RuntimeError, "synthetic failure"):
                app.inventory(app.fixture())
            dispose.assert_called_once_with()

    def test_cli_rejects_connection_string_argument(self):
        result = subprocess.run([sys.executable, "-B", "-s", "schema_inventory.py",
                                 "sqlite:///synthetic.db"], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertFalse((ROOT / "synthetic.db").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
