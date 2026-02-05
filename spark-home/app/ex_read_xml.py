from pyspark.sql import SparkSession

if __name__ == "__main__":
    spark = SparkSession.builder.appName("Read_XML_File").master("spark://spark-master:7077").getOrCreate()

    spark.sparkContext.setLogLevel("ERROR")

    df = spark.read.format("xml").option("rowTag", "property").load("file:/home/assets/hive_ex.xml")

    df.show()

    # Start pyspark for xml read :
    # docker exec -it spark-master /spark/bin/pyspark  --packages com.databricks:spark-xml_2.12:0.18.0 --master spark://spark-master:7077

    # docker exec spark-master /spark/bin/spark-submit  --packages com.databricks:spark-xml_2.12:0.18.0 --master spark://spark-master:7077 /home/app/ex_read_xml.py