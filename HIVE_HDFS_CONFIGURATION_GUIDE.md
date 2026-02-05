HIVE & HDFS CONFIGURATION GUIDE
================================

Complete configuration reference for storing Spark/Hive tables in HDFS instead of local filesystem.

---

KEY PRINCIPLE
=============

For .saveAsTable() and CREATE TABLE to store data in HDFS, each layer must specify HDFS explicitly:

1. Docker → CORE_CONF_fs_defaultFS
2. Spark config → spark.sql.warehouse.dir
3. Hive config → hive.metastore.warehouse.dir
4. Spark session → spark.hadoop.hive.metastore.warehouse.dir

Missing ANY one causes tables to use file:// instead of HDFS!

---

1. DOCKER COMPOSE CONFIGURATION
================================

File: docker-compose.yml

SPARK MASTER ENVIRONMENT VARIABLES:
-----------------------------------
CORE_CONF_fs_defaultFS=hdfs://namenode:9000
SPARK_CONF_DIR=/opt/spark/conf
HADOOP_CONF_DIR=/opt/spark/conf
PYSPARK_PYTHON=python3

SPARK WORKER ENVIRONMENT VARIABLES:
-----------------------------------
CORE_CONF_fs_defaultFS=hdfs://namenode:9000
SPARK_CONF_DIR=/opt/spark/conf
HADOOP_CONF_DIR=/opt/spark/conf
PYSPARK_PYTHON=python3

VOLUME MOUNTS (BOTH CONTAINERS):
--------------------------------
./conf/hive-site.xml:/opt/spark/conf/hive-site.xml
./conf/spark-defaults.conf:/opt/spark/conf/spark-defaults.conf:ro

BENEFITS:

Configuration              | Benefit
---------------------------|--------------------------------------------------
CORE_CONF_fs_defaultFS     | Sets HDFS as default filesystem for all operations
SPARK_CONF_DIR             | Tells Spark where to find spark-defaults.conf
HADOOP_CONF_DIR            | Tells Hadoop where to find config files
Mounted hive-site.xml      | Spark and Hive use same metastore configuration
Mounted spark-defaults.conf| Applies settings to both master and worker

Overall: ✅ Consistent configuration across all containers

---

2. SPARK DEFAULTS CONFIGURATION
================================

File: conf/spark-defaults.conf

CONTENT:
--------
spark.sql.warehouse.dir                        hdfs://namenode:9000/user/hive/warehouse
spark.sql.catalogImplementation                hive
spark.hadoop.hive.exec.dynamic.partition       true
spark.hadoop.hive.exec.dynamic.partition.mode  nonstrict

DETAILED EXPLANATION:

Configuration                                    | Purpose                          | Benefit
------------------------------------------------|----------------------------------|----------------------------------
spark.sql.warehouse.dir=hdfs://...              | Default location for tables      | Tables save to HDFS not local
spark.sql.catalogImplementation=hive            | Use Hive as SQL catalog          | Tables managed by Hive metastore
spark.hadoop.hive.exec.dynamic.partition=true  | Allow dynamic partitioning       | Flexible partition handling
spark.hadoop.hive.exec.dynamic.partition.mode  | Allow all-dynamic partitions     | More flexible options

Overall: ✅ Tables save to Hive in HDFS with partitioning support

---

3. HIVE SITE CONFIGURATION
===========================

File: conf/hive-site.xml

REQUIRED PROPERTIES:

Property Name                           | Value
----------------------------------------|-----------------------------------------------------
hive.metastore.uris                     | thrift://hive-metastore:9083
hive.metastore.warehouse.dir            | hdfs://namenode:9000/user/hive/warehouse
javax.jdo.option.ConnectionURL          | jdbc:postgresql://hive-metastore-postgresql:5432/metastore
javax.jdo.option.ConnectionDriverName   | org.postgresql.Driver
javax.jdo.option.ConnectionUserName     | hive
javax.jdo.option.ConnectionPassword     | hive

DETAILED EXPLANATION:

Property Name                    | Purpose                          | Benefit
---------------------------------|----------------------------------|------------------------------------------
hive.metastore.uris              | Connect to Hive metastore        | Spark can query table metadata
hive.metastore.warehouse.dir     | CRITICAL: Default table location | MUST use full HDFS URI (not bare path)
ConnectionURL                    | Connect to PostgreSQL database   | Metadata persists across restarts
ConnectionDriverName             | PostgreSQL JDBC driver           | Enables database connectivity
ConnectionUserName/Password      | Database authentication          | Secure metadata store access

Overall: ✅ Hive stores metadata in PostgreSQL, data in HDFS

---

4. SPARK SESSION CONFIGURATION
===============================

File: project-bucket/orchestration/com/inceptez/retail/CommonUtils.py

REQUIRED CONFIGURATIONS IN get_spark_session():

FOR DELTA TYPE:
---------------
.config("spark.sql.catalogImplementation", "hive")
.config("spark.sql.warehouse.dir", "hdfs://namenode:9000/user/hive/warehouse")
.config("spark.hadoop.hive.metastore.warehouse.dir", "hdfs://namenode:9000/user/hive/warehouse")
.enableHiveSupport()

FOR NON-DELTA TYPE:
-------------------
.config("spark.sql.catalogImplementation", "hive")
.config("spark.sql.warehouse.dir", "hdfs://namenode:9000/user/hive/warehouse")
.config("spark.hadoop.hive.metastore.warehouse.dir", "hdfs://namenode:9000/user/hive/warehouse")
.enableHiveSupport()

DETAILED EXPLANATION:

Configuration                                 | Purpose                       | Benefit
----------------------------------------------|-------------------------------|--------------------------------------
spark.sql.catalogImplementation=hive          | Use Hive as SQL catalog       | Tables managed by Hive
spark.sql.warehouse.dir=hdfs://...            | Spark warehouse location      | Spark knows where to write data
spark.hadoop.hive.metastore.warehouse.dir     | CRITICAL: Hive warehouse      | Hive knows where to store tables
.enableHiveSupport()                          | Enable Hive integration       | Spark can access Hive tables

Overall: ✅ .saveAsTable() and CREATE TABLE use HDFS warehouse

---

COMPLETE BENEFITS MATRIX
=========================

WHAT WORKS AFTER ALL CONFIGURATIONS:

Operation                                          | Expected Location                                  | Status
---------------------------------------------------|----------------------------------------------------|----------
df.write.mode("overwrite").saveAsTable("table")    | hdfs://namenode:9000/user/hive/warehouse/table    | ✅ HDFS
spark.sql("CREATE TABLE db.table AS SELECT...")   | hdfs://namenode:9000/user/hive/warehouse/db.table | ✅ HDFS
spark.sql("CREATE EXTERNAL TABLE ... LOCATION...") | User-specified HDFS location                       | ✅ HDFS
Data Persistence                                   | PostgreSQL metastore                               | ✅ Survives Restarts
Multiple Runs (DROP and recreate)                 | Tables properly cleaned in HDFS                    | ✅ Works Correctly
Both Master & Worker                              | Both use same configuration                        | ✅ Consistent
Partitioned Tables                                | hdfs://.../table/partition_col=val                 | ✅ HDFS

---

CONFIGURATION CHECKLIST
=======================

DOCKER COMPOSE (docker-compose.yml):
✓ CORE_CONF_fs_defaultFS=hdfs://namenode:9000 (spark-master)
✓ SPARK_CONF_DIR=/opt/spark/conf (spark-master)
✓ HADOOP_CONF_DIR=/opt/spark/conf (spark-master)
✓ CORE_CONF_fs_defaultFS=hdfs://namenode:9000 (spark-worker-1)
✓ SPARK_CONF_DIR=/opt/spark/conf (spark-worker-1)
✓ HADOOP_CONF_DIR=/opt/spark/conf (spark-worker-1)
✓ Volume mount hive-site.xml to /opt/spark/conf/
✓ Volume mount spark-defaults.conf to /opt/spark/conf/

SPARK DEFAULTS (conf/spark-defaults.conf):
✓ spark.sql.warehouse.dir=hdfs://namenode:9000/user/hive/warehouse
✓ spark.sql.catalogImplementation=hive

HIVE SITE (conf/hive-site.xml):
✓ hive.metastore.warehouse.dir=hdfs://namenode:9000/user/hive/warehouse (FULL URI!)
✓ hive.metastore.uris=thrift://hive-metastore:9083
✓ PostgreSQL connection properties configured

SPARK SESSION (CommonUtils.py):
✓ spark.sql.catalogImplementation=hive
✓ spark.sql.warehouse.dir=hdfs://namenode:9000/user/hive/warehouse
✓ spark.hadoop.hive.metastore.warehouse.dir=hdfs://namenode:9000/user/hive/warehouse
✓ .enableHiveSupport() called

---

TROUBLESHOOTING
===============

ISSUE: Tables Save to file:// Instead of HDFS
---
Cause: One or more configuration layers missing HDFS URI

Solution: Verify all four layers are configured
Command:
  docker exec spark-master pyspark

Inside pyspark:
  spark.sql("SET spark.sql.warehouse.dir").show(truncate=False)
  spark.sql("SET spark.sql.catalogImplementation").show(truncate=False)
  spark.sql("SET spark.hadoop.hive.metastore.warehouse.dir").show(truncate=False)

Should see: hdfs://namenode:9000/... for all three

---

ISSUE: DROP TABLE Fails with "File Exists"
---
Cause: Using file:// (local filesystem) - cleanup doesn't work properly

Solution:
1. Ensure all configs use hdfs://namenode:9000/...
2. Delete stuck files manually:
   docker exec namenode hdfs dfs -rm -r /user/hive/warehouse/db.db/table_name

---

ISSUE: .saveAsTable() Works but CREATE TABLE Uses Local
---
Cause: Bare path without scheme in CREATE TABLE

Solution: Always use full HDFS URI

WRONG:
  CREATE TABLE db.table LOCATION '/user/hive/warehouse/table'

CORRECT:
  CREATE TABLE db.table LOCATION 'hdfs://namenode:9000/user/hive/warehouse/table'

---

BEST PRACTICES
==============

PATH USAGE:

Scenario                          | Use This                                    | Reason
----------------------------------|---------------------------------------------|--------------------------------
.saveAsTable("table")             | Full config (location automatic)            | Config handles location
CREATE TABLE LOCATION             | hdfs://namenode:9000/...                    | Explicit and unambiguous
CREATE EXTERNAL TABLE LOCATION    | hdfs://namenode:9000/...                    | Explicit and unambiguous
HDFS commands                     | /user/hive/...                              | Uses default filesystem

---

CONFIGURATION STRATEGY:

1. Always specify full HDFS URIs in table locations
2. Don't rely on bare paths like /user/hive/... unless all layers configured
3. Use external tables for data you want to keep after DROP TABLE
4. Use managed tables for temporary data that should be cleaned up
5. Test with verification commands after each config change

---

TESTING YOUR CONFIGURATION
===========================

STEP 1: Restart Cluster
-----------------------
docker-compose down
docker-compose up -d
(Wait 30 seconds for all containers to be ready)

STEP 2: Verify Configs Are Loaded
----------------------------------
docker exec spark-master pyspark

Inside pyspark:
  spark.sql("SET spark.sql.warehouse.dir").show(truncate=False)
  spark.sql("SET spark.sql.catalogImplementation").show(truncate=False)
  spark.sql("SET spark.hadoop.hive.metastore.warehouse.dir").show(truncate=False)

Expected output: All should show hdfs://namenode:9000/...

STEP 3: Test .saveAsTable()
----------------------------
Inside pyspark:
  df = spark.createDataFrame([("test",)], ["col"])
  df.write.mode("overwrite").saveAsTable("test_table")

STEP 4: Verify Location
------------------------
Inside pyspark:
  spark.sql("DESC FORMATTED test_table").show(truncate=False)

Check the "Location:" field - should show hdfs://namenode:9000/...

STEP 5: Verify Data in HDFS
----------------------------
docker exec namenode hdfs dfs -ls /user/hive/warehouse/

Should show test_table directory

---

RELATED FILES
=============

docker-compose.yml
  - Container orchestration and environment setup

conf/spark-defaults.conf
  - Spark SQL and Hive configuration

conf/hive-site.xml
  - Hive metastore and database connection

project-bucket/orchestration/com/inceptez/retail/CommonUtils.py
  - Spark session creation with required configs

---

SUMMARY
=======

Layer                | Key Configuration               | Impact
---------------------|---------------------------------|------------------------------------------
1. Docker            | CORE_CONF_fs_defaultFS         | Sets default filesystem to HDFS
2. Spark Config      | spark.sql.warehouse.dir        | Spark knows where to write managed tables
3. Hive Config       | hive.metastore.warehouse.dir   | Hive knows where to store managed tables
4. Spark Session     | spark.hadoop.hive.metastore... | Hive receives warehouse location from Spark

All four layers MUST specify HDFS URIs for .saveAsTable() to work correctly!

---

Last Updated: December 2025
Big Data Cluster Configuration
