from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("Company_details") \
    .master("spark://spark-master:7077") \
    .config("spark.eventLog.enabled", "true") \
    .config("spark.eventLog.dir", "hdfs://namenode:9000/spark-logs") \
    .config("spark.history.fs.logDirectory", " hdfs://namenode:9000/spark-logs") \
    .getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

sc = spark.sparkContext

num = sc.parallelize(range(1,100))

data = spark.read.option('header',True).csv("hdfs://namenode:9000/test/data/Company_details.csv")
# counts = data.rdd.flatMap(lambda line: line.value.split()) \
#                  .map(lambda word: (word, 1)) \
#                  .reduceByKey(lambda a, b: a + b)

data.show()  # Trigger the action to read the data

data.createOrReplaceTempView("comp_details")

word_counts = spark.sql("SELECT `Company Name`, COUNT(*) as count FROM comp_details GROUP BY `Company Name`")

word_counts.show()  # Display the word counts

India_rec = spark.sql("SELECT * FROM comp_details WHERE `Country` = 'India'")

China_rec = spark.sql("SELECT * FROM comp_details WHERE `Country` = 'China'")

Pakistan_rec = spark.sql("SELECT * FROM comp_details WHERE `Country` = 'Pakistan'")

India_rec.write.mode("overwrite").csv("hdfs://namenode:9000/output/India")

China_rec.write.mode("overwrite").csv("hdfs://namenode:9000/output/China")

Pakistan_rec.write.mode("overwrite").csv("hdfs://namenode:9000/output/Pakistan")

spark.stop()
