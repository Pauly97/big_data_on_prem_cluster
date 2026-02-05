from pyspark.sql import SparkSession
from Spark_variables import *


spark = SparkSession.builder.appName("Example_Write_Hive_MNGD").enableHiveSupport().master(sparkMaster).getOrCreate()

schema = "orderid int, product string, amt int, city string, cid int"

sales_data_df = spark.read.csv(f"{filePath}/salesdata.csv",header=True, sep='|',schema=schema)

tbl_name = "learning.product_details"
cust_tbl_name = "learning.product_details_cust"

props = {
    "user":username,
    "password":password,
    "driver":jdbcDriver
}


# Auto create table with named -> for datatype string it create as text in table 
sales_data_df.write.jdbc(jdbcURL,tbl_name,mode="overwrite",properties=props) # this will affect both DDL and DML drop and recreate th table

sales_data_df.write.option("truncate","true").jdbc(jdbcURL,tbl_name,mode="overwrite",properties=props) # this will affect only DML not drop and recreate th table only truncate the data and insert data

# Create a custom table in mysql and load data into cust table 
sales_data_df.write.jdbc(jdbcURL,cust_tbl_name,mode="append",properties=props)


# 

props = {
    "user":username,
    "password":password,
    "driver":jdbcDriver,
    "partitionColumn" : "city",
    "lowerBound" : "1", # find the lower and upper bound by select the min and max function from the sales_data_df 
    "upperBound" : "100",
    "numPartitions" : "4",
    "pushDownPredicate" : "true"
}


# Read jdbc ways:
spark.read.jdbc(jdbcURL,tbl_name,properties=props).show()

spark.read.format("jdbc").option("query","SELECT * FROM learning.product_details").option("url",jdbcURL).option("dbtable",tbl_name).option("user",username).option("password",password).option("driver",jdbcDriver).load().show()