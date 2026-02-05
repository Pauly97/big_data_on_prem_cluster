#!/bin/bash

# Bring up the cluster
echo "Starting PySpark + HDFS cluster..."
docker compose up -d

echo ""
echo "Cluster is starting up. Please wait a few moments for all services to be ready."
echo ""
echo "Available UIs:"
echo "- HDFS NameNode:     http://localhost:9870"
echo "- Spark Master:      http://localhost:8080"
echo "- Spark Worker:      http://localhost:8081"
echo "- Spark Application: http://localhost:4040 (when running jobs)"
echo "- Jupyter Notebook:  http://localhost:8888"
echo ""
echo "To run PySpark interactively:"
echo "  docker exec -it spark-master /usr/local/bin/start-pyspark.sh"
echo ""
echo "To access Jupyter notebook:"
echo "  Open http://localhost:8888 in your browser"
echo ""
echo "Example HDFS operations:"
echo "  # List HDFS root"
echo "  docker exec -it namenode hdfs dfs -ls /"
echo "  # Create directory"
echo "  docker exec -it namenode hdfs dfs -mkdir /data"
echo "  # Put file to HDFS"
echo "  docker exec -it namenode hdfs dfs -put /tmp/sample.txt /data/"


# docker-compose build --no-cache

# Execute PySpark shell
# docker exec -it spark-master pyspark

docker compose up spark-worker-1 hive-metastore hive-server

pip install ipython

export PYSPARK_DRIVER_PYTHON=ipython

export PATH=$PATH":/spark/bin/pyspark"

docker exec -it spark-master /spark/bin/pyspark --master spark://spark-master:7077

docker exec spark-master /spark/bin/spark-submit --master spark://spark-master:7077 /app/wordcount.py

cd ..\Class_Notes\Hive\SalesData\

docker cp Company_details01.csv namenode:Company_details.csv

docker exec -it namenode hdfs dfs -mkdir -p /test/data/

docker exec -it namenode hdfs dfs -put Company_details.csv /test/data/Company_details.csv

docker exec -it namenode hdfs dfs -mkdir -p /spark-history

docker exec -it namenode hdfs dfs -mkdir -p /spark-logs

docker exec -it namenode hdfs dfs -chmod 777 /spark-history

docker exec -it namenode hdfs dfs -chmod -R 777 /spark-logs

docker system df

# Creat link in windows
# mklink /d new_link_path target_path
# mklink /d "D:\Big_Data\Playground\assets" "D:\Big_Data\Class_Notes\Hive\SalesData"
# mklink /d "E:\Learnig React JS\BigData\big_data_cluster\SalesData_lnk" "E:\Learnig React JS\BigData\big_data\Hive\SalesData"
# rm "D:\Big_Data\Playground\assets"

# Copy all spark jar files
cp  /home/assets/jars/*.jar /spark/jars/
chmod 644 /spark/jars/*.jar
mkdir -p /spark/gcs
cp /home/assets/gcs/key.json /spark/gcs/key.json
cp /home/assets/gcs/*.json /spark/gcs/
cp /opt/spark/conf/spark-defaults.conf /spark/conf/


# Pyspark installed packages

pip install pyspark
python3 -m venv venv
source venv/bin/activate

# to fix the auto run issue 

# Press Ctrl + Shift + P
# Search: Preferences: Open User Settings
# Disable this:
# Python › Terminal: Activate Environment
# Also disable:
# Python › Terminal: Auto Activate Environment


# SSH connect to dataproc
# gcloud compute ssh --zone "us-central1-b" "cluster-1381-m" --tunnel-through-iap --project "learning-data-97"