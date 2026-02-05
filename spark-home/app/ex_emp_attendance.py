from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, IntegerType
from pyspark.sql.functions import *

if __name__ == "__main__":
    spark = SparkSession.builder.appName("ReadMultilineJSON").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")

    emp_col = "emp_id int, name string, dept string , swipe_time string"
    emp_col = "emp_id int, name string, dept string , swipe_time date"
    emp_col = "emp_id int, name string, dept string , swipe_time timeStamp"

    emp_df_str = spark.read.json("file:/home/assets/attendance.json",schema=emp_col)

    emp_df = emp_df_str.where("swipe_time <> 'INVALID'")

    emp_date_df = emp_df.withColumn("swipe_time" , col("swipe_time").cast("timeStamp")).withColumn("day", dayofmonth(col("swipe_time"))).withColumn("time" , hour("swipe_time"))

    emp_fst_lgn_df = emp_date_df.select("emp_id", "name", "dept", col("time").alias("first_login")).groupBy("time")

    # My sort try
    spark.read.json("file:/home/assets/attendance.json",schema="emp_id int, name string, dept string , swipe_time timeStamp").select("emp_id", "name", "dept", col("swipe_time").alias("first_login")).where(col("swipe_time").isNotNull()).groupBy("emp_id", "name", "dept").orderBy("swipe_time").show()

    # Actual code : 

    schema = StructType([
        StructField("emp_id", IntegerType(), True),
        StructField("name", StringType(), True),
        StructField("dept", StringType(), True),
        StructField("swipe_time", StringType(), True)  # keep string first
    ])
    
    df = spark.read.json("file:/home/assets/attendance.json", schema=schema)

    df_clean = df.withColumn("swipe_time", to_timestamp(col("swipe_time"), "yyyy-MM-dd HH:mm:ss")).where(col("swipe_time").isNotNull())
    
    first_login_df = df_clean.groupBy("emp_id", "name", "dept").agg(min("swipe_time").alias("first_login")).orderBy(col("first_login").asc(), col("emp_id").asc())