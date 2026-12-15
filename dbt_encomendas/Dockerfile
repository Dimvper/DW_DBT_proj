# Same versions as ../.venv, so local and Docker runs behave the same.
FROM python:3.11-slim
RUN pip install --no-cache-dir dbt-core==1.12.8 dbt-postgres==1.11.0
WORKDIR /dbt
CMD ["dbt", "build"]
