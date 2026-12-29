"""Starter PostgreSQL inspection and query tools for the agent."""

from __future__ import annotations

from typing import Any

import psycopg2

from src.config import HarnessConfig
from src.tools.registry import Tool, ToolRegistry


def _connect(config: HarnessConfig, db_name: str):
    return psycopg2.connect(
        host=config.pg_host,
        port=config.pg_port,
        user=config.pg_user,
        password=config.pg_password,
        dbname=db_name,
    )


def register_sql_tools(
    registry: ToolRegistry,
    config: HarnessConfig,
    db_name: str,
    max_rows: int = 50,
    timeout_ms: int = 10_000,
) -> None:
    """Register basic read-oriented PostgreSQL tools bound to `db_name`.

    Note: BIRD-CRITIC-1 template databases are named `<db_id>_template`.
    Adjust `db_name` (or add a sandboxed clone helper) if your agent runs write queries.
    """

    def list_tables() -> dict[str, Any]:
        with _connect(config, db_name) as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT table_schema, table_name
                FROM information_schema.tables
                WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
                ORDER BY table_schema, table_name;
                """
            )
            return {"tables": [f"{schema}.{table}" for schema, table in cur.fetchall()]}

    def describe_table(table_name: str, schema: str = "public") -> dict[str, Any]:
        with _connect(config, db_name) as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_schema = %s AND table_name = %s
                ORDER BY ordinal_position;
                """,
                (schema, table_name),
            )
            columns = [
                {"name": name, "type": dtype, "nullable": nullable == "YES"}
                for name, dtype, nullable in cur.fetchall()
            ]
            return {"schema": schema, "table": table_name, "columns": columns}

    def run_sql(query: str) -> dict[str, Any]:
        conn = _connect(config, db_name)
        try:
            with conn.cursor() as cur:
                cur.execute(f"SET statement_timeout = {int(timeout_ms)};")
                cur.execute(query)
                if cur.description is None:
                    result = {"rowcount": cur.rowcount, "rows": []}
                else:
                    cols = [desc[0] for desc in cur.description]
                    rows = cur.fetchmany(max_rows)
                    result = {"columns": cols, "rows": [list(r) for r in rows]}
            # Always rollback so exploratory queries do not mutate template DBs.
            conn.rollback()
            return result
        finally:
            conn.close()

    registry.register(
        Tool(
            name="list_tables",
            description="List all user tables in the current PostgreSQL database.",
            parameters={"type": "object", "properties": {}, "required": []},
            handler=list_tables,
        )
    )
    registry.register(
        Tool(
            name="describe_table",
            description="Return column names, types, and nullability for a table.",
            parameters={
                "type": "object",
                "properties": {
                    "table_name": {"type": "string", "description": "Name of the table."},
                    "schema": {
                        "type": "string",
                        "description": "Schema name (defaults to 'public').",
                    },
                },
                "required": ["table_name"],
            },
            handler=describe_table,
        )
    )
    registry.register(
        Tool(
            name="run_sql",
            description="Execute a SQL query against the database (rolled back after execution).",
            parameters={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "SQL query to execute."},
                },
                "required": ["query"],
            },
            handler=run_sql,
        )
    )
