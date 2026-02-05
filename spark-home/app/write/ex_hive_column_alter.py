from pyspark.sql import SparkSession
from Spark_variables import *


spark = SparkSession.builder.appName("Example_Write_Hive_MNGD").enableHiveSupport().master(sparkMaster).getOrCreate()

schema = "orderid int, product string, amt int, city string, cid int"

sales_data_df = spark.read.csv(f"{filePath}/salesdata.csv",header=True, sep='|',schema=schema)

tbl_name = "learning.tbl_sales_data_alt"

new_sales_data_df = sales_data_df.select("cid", "product", "amt")

new_sales_data_df.write.csv(f"{hdfsPath}/sales_data_alt",sep='~',header=True,mode="overwrite")