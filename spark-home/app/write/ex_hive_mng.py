from pyspark.sql import SparkSession
from Spark_variables import *


spark = SparkSession.builder.appName("Example_Write_Hive_MNGD").enableHiveSupport().master(sparkMaster).getOrCreate()

schema = "orderid int, product string, amt int, city string, cid int"

sales_data_df = spark.read.csv(f"{filePath}/salesdata.csv",header=True, sep='|',schema=schema)

# Write DF to hive Managed Table 
tbl_name = "learning.tbl_sales_data"

sales_data_df.write.saveAsTable(tbl_name)