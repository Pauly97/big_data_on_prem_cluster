from pyspark.sql import SparkSession

if __name__ == "__main__":
    spark = SparkSession.builder.appName("Write_Examples").getOrCreate()

    spark.sparkContext.setLogLevel("ERROR")

    data_df = spark.read.csv("file:/home/assets/emp.csv")

    data_df = spark.read.csv("file:/home/assets/emp.csv",header=True,inferSchema=True)

    # Save as Table
    data_df.write.saveAsTable("learning.emp")
    data_df.write.saveAsTable("learning.emp",mode="ignore") # No error , no overwrite
    data_df.write.saveAsTable("learning.emp",mode="overwrite") # Replace existing table by dropping and recreating
    data_df.write.saveAsTable("learning.emp",mode="append") # Add data to existing table

    # Insert into table
    data_df.write.insertInto("learning.emp") # Add data to existing table

    """
        Create Hive Table and load data into it

        CREATE TABLE learning.hv_emp (id int ,name string ,age int) 
        ROW FORMAT DELIMITED FIELDS TERMINATED BY ',';

        CREATE EXTERNAL TABLE learning.hv_emp_ext(id int ,name string ,age int)
        ROW FORMAT DELIMITED FIELDS TERMINATED BY ','
        LOCATION '/hive_ext/emp/hv_emp_ext';

        CREATE TABLE learning.hv_emp_part(id int ,name string ,age int)
        PARTITIONED BY (dept string)
        ROW FORMAT DELIMITED FIELDS TERMINATED BY ',';
    """

    data_df.write.insertInto("learning.hv_emp")
    data_df.write.insertInto("learning.hv_emp_ext")

    dept_emp = [(100,"Tech"),(200,"Civil"),(300,"Civil"),(400,"Tech"),(600, "Mech"),(500, "Civil")]
    dep_emp_df = spark.createDataFrame(dept_emp,["id","department"])

    emp_data_df = data_df.join( dep_emp_df,data_df.id ==dep_emp_df.id,"inner" )

    data_df.createOrReplaceTempView("emp_details")

    dep_emp_df.createOrReplaceTempView("dep_emp_details")

    emp_data_df = spark.sql("select ed.id , ed.name , ed.age , ded.department from emp_details ed join dep_emp_details ded on ed.id = ded.id")

    # Insert into can't be done with partitioned by table 
    emp_data_df.write.partitionBy("department").insertInto("learning.hv_emp_part")

    emp_data_df.write.partitionBy("department").saveAsTable("learning.hv_emp_part",mode="overwrite")

    emp_data_df.write.partitionBy("department").saveAsTable("learning.hv_emp_part",mode="append")

    spark.sql("set hive.exec.dynamic.partition.mode=nonstrict")

    emp_data_df.select("id", "name", "age", "department").write.mode("append").insertInto("learning.hv_emp_part")

    # Debug
    spark.sql("show tables in learning").show()
    spark.sql("select * from learning.emp").show()
    spark.sql("select * from learning.hv_emp").show()
    spark.sql("select * from learning.hv_emp_ext").show()
    spark.sql("select * from learning.hv_emp_part").show()
    spark.sql("describe formatted learning.emp").show(truncate=False)

    spark.stop()