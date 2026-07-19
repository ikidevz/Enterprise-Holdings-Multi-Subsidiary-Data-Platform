from __future__ import annotations

import pandas as pd
from snowflake.connector.pandas_tools import write_pandas

from src.data_access import get_conn

DATABASE = "enterprise_holdings_dw"
DEFAULT_SCHEMA = "ML"


def _qualified(table_name: str, schema: str = DEFAULT_SCHEMA) -> str:
    """Return a fully qualified Snowflake table name."""
    return f"{DATABASE}.{schema}.{table_name.upper()}"


def write_table_full_refresh(
    df: pd.DataFrame,
    table_name: str,
    schema: str = DEFAULT_SCHEMA,
) -> pd.DataFrame:
    """
    Replace an entire table with the contents of ``df``.

    Intended for tables owned by a single ML notebook or pipeline
    (customer segments, recommendations, association rules, forecasts, etc.).

    Running the notebook multiple times produces the same final state
    (idempotent full refresh).
    """
    with get_conn() as conn:
        write_pandas(
            conn=conn,
            df=df,
            table_name=table_name.upper(),
            schema=schema,
            auto_create_table=True,
            overwrite=True,
        )

    return df


def write_table_scoped_refresh(
    df: pd.DataFrame,
    table_name: str,
    scope_column: str,
    scope_value: str,
    schema: str = DEFAULT_SCHEMA,
) -> pd.DataFrame:
    """
    Idempotent scoped refresh for shared ML tables.

    Behavior:
    - Creates table if missing.
    - Evolves schema by adding missing columns.
    - Deletes only the requested scope.
    - Inserts refreshed scope rows.
    - Safe to rerun multiple times.
    """

    tmp_table = f"TMP_{table_name.upper()}"
    target_table = _qualified(table_name, schema)

    # Snowflake stores unquoted identifiers uppercase
    df.columns = [
        col.upper()
        for col in df.columns
    ]

    scope_column = scope_column.upper()

    with get_conn() as conn:

        with conn.cursor() as cur:

            # --------------------------------------------------
            # 1. Create staging table
            # --------------------------------------------------
            write_pandas(
                conn=conn,
                df=df,
                table_name=tmp_table,
                schema=schema,
                auto_create_table=True,
                overwrite=True,
            )

            # --------------------------------------------------
            # 2. Create target table if missing
            # --------------------------------------------------
            cur.execute(
                f"""
                CREATE TABLE IF NOT EXISTS {target_table}
                LIKE {schema}.{tmp_table}
                """
            )

            # --------------------------------------------------
            # 3. Schema evolution
            # --------------------------------------------------

            cur.execute(
                """
                SELECT COLUMN_NAME
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = %s
                  AND TABLE_NAME = %s
                """,
                (
                    schema.upper(),
                    table_name.upper(),
                ),
            )

            existing_columns = {
                row[0]
                for row in cur.fetchall()
            }

            for column in df.columns:
                if column not in existing_columns:
                    cur.execute(
                        f"""
                        ALTER TABLE {target_table}
                        ADD COLUMN IF NOT EXISTS {column} VARCHAR
                        """
                    )

            # --------------------------------------------------
            # 4. Validate scope column exists
            # --------------------------------------------------

            if scope_column not in df.columns:

                raise ValueError(
                    f"""
Dataframe missing scope column:

{scope_column}

Available columns:
{list(df.columns)}
"""
                )

            # --------------------------------------------------
            # 5. Delete current partition
            # --------------------------------------------------

            cur.execute(
                f"""
                DELETE FROM {target_table}
                WHERE {scope_column} = %s
                """,
                (scope_value,),
            )

            # --------------------------------------------------
            # 6. Insert refreshed partition
            # --------------------------------------------------

            cur.execute(
                """
                SELECT COLUMN_NAME
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = %s
                  AND TABLE_NAME = %s
                ORDER BY ORDINAL_POSITION
                """,
                (
                    schema.upper(),
                    table_name.upper(),
                ),
            )

            target_columns = [
                row[0]
                for row in cur.fetchall()
            ]

            insert_columns = [
                c
                for c in target_columns
                if c in df.columns
            ]

            columns_sql = ", ".join(insert_columns)

            cur.execute(
                f"""
                INSERT INTO {target_table}
                (
                    {columns_sql}
                )
                SELECT
                    {columns_sql}
                FROM {schema}.{tmp_table}
                """
            )

        conn.commit()

    return df


def write_scores_idempotent(
    scores_df: pd.DataFrame,
    model_name: str,
    key_col: str,
    schema: str = DEFAULT_SCHEMA,
) -> pd.DataFrame:
    """
    Upsert ML model scores into ML.ML_SCORES.

    Expected input columns:

    - key_col
    - score
    - scored_at

    Storage schema:

    - entity_key
    - model_name
    - score
    - scored_at

    Merge key:

    - entity_key
    - model_name
    - scored_at

    Allows repeated execution for the same model
    and scoring date without duplicate rows.
    """

    tmp_table = "TMP_SCORES"
    target_table = _qualified("ml_scores", schema)

    scores_df = (
        scores_df
        .rename(
            columns={
                key_col: "ENTITY_KEY",
                "score": "SCORE",
                "scored_at": "SCORED_AT",
            }
        )
        .drop_duplicates(
            subset=[
                "ENTITY_KEY",
                "SCORED_AT"
            ],
            keep="last"
        )
        .copy()
    )

    required_cols = {
        "ENTITY_KEY",
        "SCORE",
        "SCORED_AT",
    }

    missing = required_cols - set(scores_df.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    with get_conn() as conn:
        with conn.cursor() as cur:

            # Create temporary staging table
            write_pandas(
                conn=conn,
                df=scores_df,
                table_name=tmp_table,
                schema=schema,
                auto_create_table=True,
                overwrite=True,
            )

            # Create target table if missing
            cur.execute(
                f"""
                CREATE TABLE IF NOT EXISTS {target_table} (
                    entity_key VARCHAR,
                    model_name VARCHAR,
                    score FLOAT,
                    scored_at DATE
                )
                """
            )

            # Merge scores
            cur.execute(
                f"""
                MERGE INTO {target_table} AS tgt
                USING {schema}.{tmp_table} AS src

                    ON tgt.entity_key = src.entity_key
                   AND tgt.model_name = '{model_name}'
                   AND tgt.scored_at = src.scored_at

                WHEN MATCHED THEN
                    UPDATE SET
                        score = src.score

                WHEN NOT MATCHED THEN
                    INSERT (
                        entity_key,
                        model_name,
                        score,
                        scored_at
                    )
                    VALUES (
                        src.entity_key,
                        '{model_name}',
                        src.score,
                        src.scored_at
                    )
                """
            )

            cur.execute(
                f"""
                SELECT *
                FROM {target_table}
                WHERE model_name = %s
                AND scored_at = CURRENT_DATE()
                """,
                (model_name,)
            )

            result = cur.fetch_pandas_all()

        conn.commit()
        return result
