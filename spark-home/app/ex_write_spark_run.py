from pyspark.sql import SparkSession
from pyspark.sql.functions import col

if __name__ == "__main__":
    spark = SparkSession.builder.appName("Write_Examples").enableHiveSupport().getOrCreate()
    spark.sql("set hive.exec.dynamic.partition.mode=nonstrict")
    spark.sparkContext.setLogLevel("ERROR")

    data_df = spark.read.csv("file:/home/assets/emp.csv",header=True,inferSchema=True)

    dept_emp = [(100,"Tech"),(200,"Civil"),(300,"Civil"),(400,"Tech"),(600, "Mech"),(500, "Civil")]

    dep_emp_df = spark.createDataFrame(dept_emp,["id","department"])

    emp_data_df = data_df.join(dep_emp_df, data_df.id == dep_emp_df.id, "inner").select(data_df.id,data_df.name,data_df.age,dep_emp_df.department.alias("dept"))

    emp_data_df.show()

    emp_data_df.write.mode("overwrite").insertInto("learning.hv_emp_part")

    spark.sql("select * from learning.hv_emp_part").show()

    spark.stop()