# Start : 
    docker exec -it spark-master /spark/bin/pyspark --master spark://spark-master:7077 --conf appName="Spark Cli Test" --conf spark.eventLog.enabled=true --conf spark.eventLog.dir=hdfs://namenode:9000/spark-logs --conf spark.history.fs.logDirectory=hdfs://namenode:9000/spark-logs --conf spark.sql.catalogImplementation=hive --conf spark.sql.warehouse.dir=hdfs://namenode:9000/spark-warehouse --conf hive.metastore.uris=thrift://namenode:9083 --conf spark.sql.hive.convertMetastoreParquet=false --conf spark.sql.hive.convertMetastoreOrc=false --conf spark.sql.hive.metastorePartitionPruning=true

    docker exec -it spark-master /spark/bin/pyspark --master spark://spark-master:7077 --conf appName="Spark Cli Test" --conf spark.eventLog.enabled=true --conf spark.eventLog.dir=hdfs://namenode:9000/spark-logs --conf spark.history.fs.logDirectory=hdfs://namenode:9000/spark-logs --conf spark.sql.catalogImplementation=hive --conf hive.metastore.uris=thrift://hive-metastore:9083 --conf spark.sql.hive.convertMetastoreParquet=false --conf spark.sql.hive.convertMetastoreOrc=false --conf spark.sql.hive.metastorePartitionPruning=true

    docker exec -it spark-master /spark/bin/pyspark --master spark://spark-master:7077 --conf appName="Spark Cli Test" --conf spark.eventLog.enabled=true --conf spark.eventLog.dir=hdfs://namenode:9000/spark-logs --conf spark.history.fs.logDirectory=hdfs://namenode:9000/spark-logs --conf spark.sql.warehouse.dir=hdfs://namenode:9000/user/hive/warehouse --conf spark.sql.catalogImplementation=hive --conf hive.metastore.uris=thrift://hive-metastore:9083 

sql('insert into test(id , Name, value) values (1, "Naveen", "Good Boy")')

spark = SparkSession.builder.appName("Spark Cli Test").enableHiveSupport().getOrCreate()
spark.sql('insert into table test(id, Name, value) values (1, "Naveen", "Good Boy")')
spark.stop()

INSERT INTO TABLE users (`id`, `username`, `email`, `password_hash`) VALUES 
(1,'admin', 'admin@example.com', '$2y$10$XMhXC/FGLHRg3IAS2.zDiOmkGS4sRsueuzOOnbcfssIkzEJnaJq9q')