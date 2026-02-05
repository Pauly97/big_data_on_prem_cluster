from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("Data_Analysis").enableHiveSupport().getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

sch = "id int , name string, customer_id double, amount int , category string"

df = spark.read.csv("file:/home/assets/custdata.csv",header=True,schema=sch)

df = spark.read.csv("file:/home/assets/custdata.csv",header=True,inferSchema=True)

df.na.drop().show()

df.na.drop(how="all").show()

df.na.drop(subset=["id","name"]).show()

# +----+-------------+-----------+------+-----------+
# |  id|         name|customer_id|amount|   category|
# +----+-------------+-----------+------+-----------+
# |   1|     John Doe|       null|  null|Electronics|
# |   2|   Jane Smith|       1002|  89.5|       null|
# |   3|  Bob Johnson|       1003|  45.0|  Groceries|
# |   4|         null|       null| 120.0|       null|
# |   5|Charlie Brown|       1005| 300.0|Electronics|
# |null|         null|       null|  null|       null|
# |   7|         null|       null|  null|       null|
# +----+-------------+-----------+------+-----------+

dff = spark.read.csv("file:/home/assets/store_data.csv",header=True,inferSchema=True)

dff.na.drop(subset=["tid","amt","cid"],thresh=2).show()

# +----+--------+----+---+
# | tid| product| amt|cid|
# +----+--------+----+---+
# |   1|     pen| 250|100|
# |   2|    null|null|101|
# |   3|  laptop|null|100|
# |   4|   mouse| 150|101|
# |null|keyboard| 100|100|
# |   5|   juice|  10|105|
# +----+--------+----+---+
