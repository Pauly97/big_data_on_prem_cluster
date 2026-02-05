# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **Docker-based big data cluster** running Hadoop, Spark, and Hive. It provides a local multi-container distributed computing environment for data processing, analytics, and pipeline orchestration.

Key components:
- **HDFS**: Distributed file storage (NameNode, DataNode)
- **Spark**: Distributed processing engine (Master, Worker)
- **Hive**: SQL interface over HDFS
- **YARN**: Resource management (ResourceManager, NodeManager)
- **Airflow**: Workflow orchestration
- **MySQL**: Database for retail data (recently added)
- **GCS Integration**: Cloud storage integration for data export

## Essential Commands

### Starting and Managing Cluster

```bash
# Start cluster with interactive menu (recommended for development)
./dev-start.sh

# Quick start with all containers
docker-compose up -d

# Stop cluster
docker-compose down

# View running containers and ports
docker ps

# Build custom Docker images
make build
```

### MySQL Database Access

**Connect to MySQL:**
```bash
# As root
docker exec -it mysql mysql -u root -proot

# As retail user
docker exec -it mysql mysql -u retail -pRoot123$ -h localhost
```

**Check Initialization Status:**
```bash
# View initialization logs
docker logs mysql | grep -i "init\|error\|warning"

# Verify databases exist
docker exec -it mysql mysql -u root -proot -e "SHOW DATABASES;"

# Check tables in each database
docker exec -it mysql mysql -u root -proot -e "USE empoffice; SHOW TABLES;"
docker exec -it mysql mysql -u root -proot -e "USE custpayments; SHOW TABLES;"
```

**Reset MySQL (if needed):**
```bash
# Full reset script (removes container and volume)
chmod +x mysql-reset.sh
./mysql-reset.sh

# Then restart:
docker-compose up -d mysql
```

### Running Jobs

**HQL (Hive SQL) Scripts:**
```bash
cd project-bucket/orchestration
./run_hql.sh path/to/script.hql                    # Run single file
./run_hql.sh code/hql/pipeline/01_rawds_create_db.hql code/hql/pipeline/02_rawds_customers.hql  # Multiple files
./run_all.sh code/hql/pipeline                      # Run all HQL scripts in directory
```

**PySpark Scripts:**
```bash
./run_spark.sh path/to/script.py                   # Run via main.py wrapper
./run_spark.sh --direct path/to/script.py          # Run script directly
./run_all.sh code/pyspark/pipeline                 # Run all Spark scripts in directory
```

**Full Pipeline:**
```bash
./master_pipeline.sh                               # Run all HQL then all Spark scripts
./master_pipeline.sh --hql-only                    # HQL scripts only
./master_pipeline.sh --spark-only                  # Spark scripts only
```

### Interactive Shell Access

```bash
# PySpark REPL
docker exec -it spark-master /usr/local/bin/start-pyspark.sh

# Hive shell
docker exec -it hive-server hive

# Beeline (Hive command-line client)
docker exec -it hive-server beeline -u jdbc:hive2://localhost:10000 -n root

# HDFS operations
docker exec -it namenode hdfs dfs -ls /              # List
docker exec -it namenode hdfs dfs -mkdir -p /data    # Create directory
docker exec -it namenode hdfs dfs -put file.txt /    # Upload file
```

## Architecture & Codebase Structure

### Project Layout

```
/                              # Cluster infrastructure & setup
├── base/                      # Base Docker image for all Hadoop services
├── namenode/                  # HDFS NameNode Dockerfile
├── datanode/                  # HDFS DataNode Dockerfile
├── resourcemanager/           # YARN ResourceManager Dockerfile
├── nodemanager/               # YARN NodeManager Dockerfile
├── historyserver/             # Spark HistoryServer Dockerfile
├── submit/                    # Spark submit container Dockerfile
├── Makefile                   # Docker build targets
├── docker-compose.yml         # Container orchestration
├── dev-start.sh               # Interactive cluster startup (RECOMMENDED)
└── run.sh                     # Simple startup script

project-bucket/                # Application code & data
├── code/
│   ├── hql/                   # Hive SQL scripts
│   │   └── pipeline/          # Numbered scripts (01_*, 02_*, etc.)
│   ├── pyspark/               # PySpark application code
│   │   ├── pipeline/          # Numbered Spark scripts for orchestration
│   │   ├── main.py            # Entry point for Spark jobs
│   │   └── global_config/     # Configuration (env_vars.py)
│   ├── Airflow/               # Airflow DAG definitions
│   │   └── dags/              # DAG scripts
│   └── shell/                 # Shell scripts
├── orchestration/             # Orchestration scripts (edge node)
│   ├── master_pipeline.sh     # Run entire pipeline
│   ├── run_hql.sh             # Run specific HQL files
│   ├── run_spark.sh           # Run specific Spark files
│   ├── run_all.sh             # Run all scripts in directory
│   └── logs/                  # Timestamped execution logs
├── data/                      # Local data files
├── mysql/                     # MySQL database files
├── gcs/                       # GCS credentials (service-ac.json)
├── retail_orchestration/      # Retail data pipeline code
└── .env                       # Configuration for orchestration scripts
```

### Data Flow Architecture

**Layer 1: Raw Data (rawds)**
- Ingested data stored in HDFS and Hive
- Created by HQL scripts (01_*, 02_*, etc.)
- Exported to GCS via Spark

**Layer 2: Curated Data (curatedds)**
- Transformed/cleaned data
- Business-level aggregations
- Also exported to GCS

**Execution Order Convention:**
Files are executed alphabetically/numerically:
- `01-09`: Raw layer (database/table creation)
- `10-19`: Curated layer (transformations)
- `20-29`: Export to GCS
- `30-39`: Validation/cleanup

### Key Files to Know

**Configuration:**
- `project-bucket/.env` - Edge node orchestration config (paths, commands, database names)
- `project-bucket/code/pyspark/global_config/env_vars.py` - Spark job configuration
- `.env` (root) - Cluster environment variables (Spark master, HDFS, GCS)

**Entry Points:**
- `project-bucket/code/pyspark/main.py` - Main Spark job entry point (used by `run_spark.sh`)
- `project-bucket/orchestration/master_pipeline.sh` - Complete pipeline orchestration
- `dev-start.sh` - Interactive cluster startup

### Hadoop/Yarn Configuration

Configuration files use environment variable transformation:
- `CORE_CONF_*` → `/etc/hadoop/core-site.xml`
- `HDFS_CONF_*` → `/etc/hadoop/hdfs-site.xml`
- `YARN_CONF_*` → `/etc/hadoop/yarn-site.xml`
- Double underscores (`__`) become dashes (`-`) in property names

See `entrypoint.sh` in base image for transformation logic.

## UI Access

When cluster is running, access these management interfaces:

| Service | URL | Port |
|---------|-----|------|
| HDFS NameNode | http://localhost:9870 | 9870 |
| YARN ResourceManager | http://localhost:8088 | 8088 |
| Spark Master | http://localhost:8080 | 8080 |
| Spark Worker | http://localhost:8081 | 8081 |
| Spark Application | http://localhost:4040 | 4040 (when job running) |
| Hive | localhost:10000 | 10000 |
| Jupyter Notebook | http://localhost:8888 | 8888 |

## Development Workflow

### Adding a New Spark Job

1. Create a new `.py` file in `project-bucket/code/pyspark/pipeline/` with numeric prefix (e.g., `22_new_job.py`)
2. Import configuration: `from global_config.env_vars import *`
3. Run via: `./orchestration/run_spark.sh project-bucket/code/pyspark/pipeline/22_new_job.py`
4. Or run in interactive PySpark: `docker exec -it spark-master /usr/local/bin/start-pyspark.sh`

### Adding a New HQL Script

1. Create a `.hql` file in `project-bucket/code/hql/pipeline/` with numeric prefix (e.g., `05_new_table.hql`)
2. Run via: `./orchestration/run_hql.sh project-bucket/code/hql/pipeline/05_new_table.hql`
3. Check logs in `project-bucket/orchestration/logs/`

### Common Issues

**Container Connection Failed:**
- Verify containers are running: `docker ps`
- Check Docker service is running

**Permission Denied on .sh scripts:**
- Make scripts executable: `chmod +x orchestration/*.sh`

**Path Issues in Orchestration:**
- Update `PROJECT_ROOT_EDGE` in `project-bucket/.env` if project location changes
- Ensure `PROJECT_ROOT_CONTAINER` remains `/assets` (mounted in docker-compose.yml)

**GCS Integration:**
- Service account key must be at `project-bucket/gcs/key.json`
- Set `GOOGLE_APPLICATION_CREDENTIALS` pointing to this file
- Check environment variables in config files

## MySQL Database Configuration

The MySQL service is automatically initialized on first start with three databases:

**Databases Created:**
- `empoffice` - Employee and office data
- `ordersproducts` - Orders and products (reserved for future use)
- `custpayments` - Customer and payment information

**Default User:**
- Username: `retail`
- Password: `Root123$`
- Permissions: Full access to all three databases

**Initialization Process:**
1. Scripts in `project-bucket/mysql/init/` execute in alphabetical order:
   - `01-init-databases.sql` - Creates databases and users
   - `02-empoffice-tables.sql` - Creates employees and offices tables
   - `03-custpayments-tables.sql` - Creates customers and payments tables

2. Data persists using Docker volumes (`mysql_data`)
3. WSL permission issues are handled by:
   - Using Docker-managed volumes (not bind mounts)
   - Proper character set and authentication plugin configuration
   - Health checks to verify database readiness

## Important Notes

- The cluster is designed for development/testing, not production (uses shared storage volumes in `lcVolm/`)
- Docker Desktop on Windows requires "Expose daemon on tcp://localhost:2375 without TLS" enabled (see README.md)
- **MySQL Data Persistence:** Uses Docker-managed volume (`mysql_data`) for reliability in WSL
- **MySQL Initialization:** Runs automatically on first start; remove volume with `./mysql-reset.sh` to reinitialize
- HQL script execution depends on matching HIVE_CMD configuration in `.env`
- Spark scripts use `main.py` as wrapper by default; use `--direct` flag to bypass
- All orchestration scripts create timestamped logs in `project-bucket/orchestration/logs/`
