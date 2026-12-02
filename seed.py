"""Create a synthetic fixture using the release-only migration binding."""
import os

import psycopg

with psycopg.connect(os.environ["MIGRATION_DATABASE_URL"], connect_timeout=30) as connection:
    with connection.cursor() as cursor:
        cursor.execute("CREATE TABLE IF NOT EXISTS pr_markers (name text PRIMARY KEY)")
        cursor.execute(
            "INSERT INTO pr_markers (name) VALUES (%s) ON CONFLICT DO NOTHING", ("seed",)
        )
