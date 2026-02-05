from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, IntegerType
from pyspark.sql.functions import *

if __name__ == "__main__":
    spark = SparkSession.builder.appName("ReadJSON").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")

    my_colm = "id int , emp_name string, emp_age int, error_rec string"

    my_colm_strct = StructType([
        StructField("id" , IntegerType() , True),
        StructField("emp_name" , StringType() , True),
        StructField("emp_age" , IntegerType() , True),
        StructField("error_rec" , StringType() , True),
    ])

    # emp_df = spark.read.json("file:/home/assets/emp.json")
    emp_df = spark.read.json("file:/home/assets/emp.json",mode="permissive", schema=my_colm_strct, columnNameOfCorruptRecord="error_rec" )

    emp_df.show(truncate=False)
        # +----+--------+-------+-------------------------------------------------+
        # |id  |emp_name|emp_age|error_rec                                        |
        # +----+--------+-------+-------------------------------------------------+
        # |1   |Alice   |30     |null                                             |
        # |2   |Naveen  |35     |null                                             |
        # |null|Kaveen  |25     |    {"id":"3","emp_name":"Kaveen","emp_age":25}  |
        # |4   |Charlied|null   |    {"id":4,"emp_name":"Charlied","emp_age":"28"}|
        # |5   |Eve     |22     |null                                             |
        # +----+--------+-------+-------------------------------------------------+

    emp_df.select("error_rec").alias("Exception").where("error_rec is not null").show() # -- ALias Fails
    # Reason :
    # The issue is that in Spark, .alias() works differently depending on where you call it:
    #     On a column → renames just that column (but you still need to project it inside select).
    #     On a DataFrame → renames the whole DataFrame (used in joins, not for renaming columns).
    er_data = emp_df.select(emp_df["error_rec"].alias("Exception")).where(col("error_rec").isNotNull())

    er_data.withColumn("jsonData",from_json(col("Exception"),my_colm_strct)).show(truncate=False)

    er_data.show(truncate=False)

        # +-------------------------------------------------+---------------+
        # |Exception                                        |jsonData       |
        # +-------------------------------------------------+---------------+
        # |    {"id":"3","emp_name":"Kaveen","emp_age":25}  |[, Kaveen, 25,]|
        # |    {"id":4,"emp_name":"Charlied","emp_age":"28"}|[4, Charlied,,]|
        # +-------------------------------------------------+---------------+


    # Tring to process the Error Data

    er_grp_df = er_data.withColumn(
        "json",
        from_json(
            col("Exception"),
            StructType(
                [
                    StructField("id", StringType()),StructField("emp_name", StringType()),StructField("emp_age", StringType())
                ]
            )
        )
    ).show()

    # +-------------------------------------------------+-----------------+
    # |Exception                                        |json             |
    # +-------------------------------------------------+-----------------+
    # |    {"id":"3","emp_name":"Kaveen","emp_age":25}  |[3, Kaveen, 25]  |
    # |    {"id":4,"emp_name":"Charlied","emp_age":"28"}|[4, Charlied, 28]|
    # +-------------------------------------------------+-----------------+

    er_grp_df = er_data.withColumn("json", from_json(col("Exception"),StructType([StructField("id", StringType()),StructField("emp_name", StringType()),StructField("emp_age", StringType())])))

    er_grp_data = er_data.withColumn("json", from_json(col("Exception"),"id string, emp_name string, emp_age string"))


    er_grp_data.show(truncate=False)
    # +-------------------------------------------------+-----------------+
    # |Exception                                        |json             |
    # +-------------------------------------------------+-----------------+
    # |    {"id":"3","emp_name":"Kaveen","emp_age":25}  |[3, Kaveen, 25]  |
    # |    {"id":4,"emp_name":"Charlied","emp_age":"28"}|[4, Charlied, 28]|
    # +-------------------------------------------------+-----------------+

    er_grp_df.select("json").show()

    er_df = er_grp_data.select("json.id", "json.emp_name", "json.emp_age")

    er_df.show()
    # +---+--------+-------+
    # | id|emp_name|emp_age|
    # +---+--------+-------+
    # |  3|  Kaveen|     25|
    # |  4|Charlied|     28|
    # +---+--------+-------+

    er_df.write.json("file:/home/assets/empOutput")

    er_data.write.json("file:/home/assets/empOutput")

    # Return the dict of column name with data types
    er_df.dtypes


    spark.stop()