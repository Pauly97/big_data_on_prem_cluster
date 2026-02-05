from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("Drop").enableHiveSupport().getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

df = spark.read.csv("file:/home/assets/custdata_dup.csv",header=True,inferSchema=True)

df.dropDuplicates().show()

