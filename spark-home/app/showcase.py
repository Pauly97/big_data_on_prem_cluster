from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("ShowCase----") \
    .master("spark://spark-master:7077") \
    .config("spark.eventLog.enabled", "true") \
    .config("spark.eventLog.dir", "hdfs://namenode:9000/spark-logs") \
    .config("spark.history.fs.logDirectory", " hdfs://namenode:9000/spark-logs") \
    .getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

sc = spark.sparkContext

print("-*-"*25)
print("\n")
print("Welcome to Spark Showcase")
print("\n")
print("-*-"*25)
print("\n")

rdd = sc.parallelize([("computer","Electronics"),("Kiwi","Fruit"),("Mobile","Electronics"),("Orange","Fruit"),("Mouse","Electronics"),("Apple","Fruit"),("Banana","Fruit")])

map_rdd = rdd.map(lambda x: (x[1],x[0]))

result = map_rdd.collect()

print(result)

print(map_rdd.getNumPartitions())

map_rdd = map_rdd.coalesce(1)

result_coalesced = map_rdd.collect()

print(result_coalesced)

print("\n")
print("-*-"*25)
print("\n")
print("Spark Showcase Completed")
print("\n")
print("-*-"*25)
spark.stop()
