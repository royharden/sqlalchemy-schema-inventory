# Synthetic SQLite schema inventory

This demonstration uses SQLAlchemy to create two fixed synthetic tables in a
single in-memory SQLite database. It reflects table and column names, SQLite
types, and nullability, then prints one deterministic JSON line.

The CLI takes no arguments. It inserts no rows, connects only to the in-memory
fixture, and disposes of its engine when inspection completes or fails.

## Run locally

Use Python 3.11 in Ubuntu or WSL Ubuntu and install the declared dependency in
a virtual environment. The byte-exact CLI test expects Linux LF line endings.
Windows Python may translate the final line ending to CRLF when redirected.

    python -m pip install -r requirements.txt
    python schema_inventory.py
    python -m unittest -v

The tests cover the fixed schema, empty metadata, an identifier containing a
quote, output stability, engine disposal, and CLI rejection of arguments.

## Dependency

The example uses [SQLAlchemy 2.1.6](https://pypi.org/project/SQLAlchemy/2.1.6/).
Its source reference is [rel_2_1_6 at the study's pinned commit](https://github.com/sqlalchemy/sqlalchemy/tree/2f6968cc126d4da2d2eabc5a51285472bb9bfc9e),
with the [upstream MIT license](https://github.com/sqlalchemy/sqlalchemy/blob/2f6968cc126d4da2d2eabc5a51285472bb9bfc9e/LICENSE).
SQLAlchemy is installed separately.
