#!/bin/sh
# Runs once, on an empty Postgres volume (docker-entrypoint-initdb.d).
# Least privilege: neither Metabase connection uses the superuser.
#   metabase_app: owns only the `metabase` database (Metabase's own settings, users, dashboards)
#   metabase_ro:  read-only on the DW; dbt grants it SELECT on the marts (see dbt_encomendas/dbt_project.yml)
set -e
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
     -v app_pw="$MB_DB_PASSWORD" -v ro_pw="$MB_RO_PASSWORD" <<'SQL'
CREATE ROLE metabase_app LOGIN PASSWORD :'app_pw';
CREATE DATABASE metabase OWNER metabase_app;
CREATE ROLE metabase_ro LOGIN PASSWORD :'ro_pw';
SQL
