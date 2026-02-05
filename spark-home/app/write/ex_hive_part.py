from pyspark.sql import SparkSession
from Spark_variables import *


spark = SparkSession.builder.appName("Example_Write_Hive_MNGD").enableHiveSupport().master(sparkMaster).getOrCreate()

schema = "orderid int, product string, amt int, city string, cid int"

sales_data_df = spark.read.csv(f"{filePath}/salesdata.csv",header=True, sep='|',schema=schema)

# Write DF to hive External partitioned Table  [partitioned by city]
tbl_name = "learning.ext_tbl_sales_data_part"

spark.sql(f"drop table {tbl_name}")

ext_tbl_sql = f"""
    CREATE EXTERNAL TABLE IF NOT EXISTS {tbl_name} (orderid int, product string, amt int, cid int)
    PARTITIONED BY (city string)
    ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
    LOCATION '{hdfsPath}/hive_ext/sales_data';
"""

spark.sql(ext_tbl_sql)

spark.sql(f"select * from {tbl_name}").show()
spark.sql(f"describe formatted {tbl_name}").show(truncate = False)

# This write insert showing Error -> cid cant cast string to int since cid is int already 
# this is because insert into execute based on the posistion 4th posistiom is city string but it take as cid 
sales_data_df.write.insertInto(tbl_name)
# >>> sales_data_df.show()
# +-------+-------+---+------+---+
# |orderid|product|amt|  city|cid|
# +-------+-------+---+------+---+
# |      1|  sweet|712|Lundon| 23|
# |      2|    key|652| Texas|  4|
# |      3| marker|173|    UK| 39|
# |      4|headset|657|Lundon|  1|
# +-------+-------+---+------+---+

sales_data_df.select("orderid", "product", "amt", "cid","city").write.insertInto(tbl_name)
