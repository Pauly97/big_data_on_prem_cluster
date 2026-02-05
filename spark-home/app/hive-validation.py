from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("SparkWithHive") \
    .master("spark://spark-master:7077") \
    .config("spark.eventLog.enabled", "true") \
    .config("spark.eventLog.dir", "hdfs://namenode:9000/spark-logs") \
    .config("spark.history.fs.logDirectory", " hdfs://namenode:9000/spark-logs") \
    .enableHiveSupport() \
    .config("hive.metastore.uris", "thrift://hive-metastore:9083") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")


# List all Hive databases
spark.sql("SHOW DATABASES").show()

# Switch to your Hive DB
spark.sql("USE zealphp")

spark.sql("SHOW TABLES").show()

# Query a Hive table
df = spark.sql("SELECT * FROM users")

df.show()