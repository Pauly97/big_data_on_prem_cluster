from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, IntegerType
from pyspark.sql.functions import *

if __name__ == "__main__":
    spark = SparkSession.builder.appName("ReadMultilineJSON").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")

    cust_schema = StructType(
        [
            StructField("id", IntegerType(), True),
            StructField("name", StringType(), True),
            StructField("age", IntegerType(), True)
        ]
    )

    cust_schema = "id int , name string, age int"

    str_cust_schema = "id string , name string, age string"

    # Read multiline JSON file
    df = spark.read.json("file:/home/assets/multiline.json",multiLine=True,schema=cust_schema)

    # Error With  Read data :
    # +---+--------+----+
    # | id|    name| age|
    # +---+--------+----+
    # |  4|Charlied|null|
    # +---+--------+----+

    df = spark.read.json("file:/home/assets/multiline.json",multiLine=True,schema=str_cust_schema)

    df.show()
    # +---+--------+--------+
    # | id|    name|     age|
    # +---+--------+--------+
    # |  1|   Alice|      30|
    # |  2|  Naveen|    null|
    # |  3|  Kaveen|      25|
    # |  4|Charlied|dsdsddsd|
    # |  5|     Eve|    null|
    # +---+--------+--------+
    
    df.printSchema()
    # root
    # |-- id: string (nullable = true)
    # |-- name: string (nullable = true)
    # |-- age: string (nullable = true)

    # modify the column with actual data types

    df = df.withColumn("id",col("id").cast("int")).withColumn("age",col("age").cast("int"))

    df.printSchema()
    # root
    # |-- id: integer (nullable = true)
    # |-- name: string (nullable = true)
    # |-- age: integer (nullable = true)

    df.show()
    # +---+--------+----+
    # | id|    name| age|
    # +---+--------+----+
    # |  1|   Alice|  30|
    # |  2|  Naveen|null|
    # |  3|  Kaveen|  25|
    # |  4|Charlied|null|
    # |  5|     Eve|null|
    # +---+--------+----+

    # Show the DataFrame
    df.show(truncate=False)

    # Print the schema
    df.printSchema()

    spark.stop()


# Output : 

# +----+---+-------+
# |age |id |name   |
# +----+---+-------+
# |30  |1  |Alice  |
# |null|2  |Bob    |
# |25  |3  |null   |
# |28  |4  |Charlie|
# |null|5  |null   |
# +----+---+-------+

# root
#  |-- age: long (nullable = true)
#  |-- id: long (nullable = true)
#  |-- name: string (nullable = true)

# Note: Ensure that the multiline.json file is properly formatted with each JSON object on a new line.


# updated ouput is need to ask doubt tomorrow

# +---+--------+----+
# |id |name    |age |
# +---+--------+----+
# |4  |Charlied|null|
# +---+--------+----+

# root
#  |-- id: integer (nullable = true)
#  |-- name: string (nullable = true)
#  |-- age: integer (nullable = true)