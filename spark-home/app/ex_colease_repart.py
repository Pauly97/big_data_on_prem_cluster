from pyspark.sql import SparkSession

def print_partitions(df, label):
    print("*****" + str(label) + "*******")
    partitions = df.rdd.glom().collect()
    for idx, part in enumerate(partitions):
        print("Partition "+str(idx) +" : " + str(part))

if __name__ == "__main__":
    # Initialize Spark session
    spark = SparkSession.builder \
        .appName("Coalesce vs Repartition Demo") \
        .master("spark://spark-master:7077") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("ERROR")

    # Create a sample DataFrame with 10 numbers and 4 partitions
    data = [(i,) for i in range(10)]
    df = spark.createDataFrame(data, ["number"]).repartition(4)
    print_partitions(df, "Original DataFrame (4 partitions):")

    # Repartition to 6 partitions (increases partitions, full shuffle)
    df_repart = df.repartition(6)
    print_partitions(df_repart, "After repartition(6):")

    # Coalesce to 2 partitions (decreases partitions, avoids full shuffle)
    df_coalesce = df.coalesce(2)
    print_partitions(df_coalesce, "After coalesce(2):")

    # Coalesce to more partitions (should not increase partitions)
    df_coalesce_more = df.coalesce(8)
    print_partitions(df_coalesce_more, "After coalesce(8) (should remain 4) [Because coalease will only reduce not increase]:")

    spark.stop()


# Output:
# *****Original DataFrame (4 partitions):*******
# Partition 0 : [Row(number=0), Row(number=5)]
# Partition 1 : [Row(number=2), Row(number=6)]
# Partition 2 : [Row(number=4), Row(number=8)]
# Partition 3 : [Row(number=3), Row(number=1), Row(number=7), Row(number=9)]
# *****After repartition(6):*******
# Partition 0 : [Row(number=6)]
# Partition 1 : [Row(number=3), Row(number=8)]
# Partition 2 : [Row(number=0), Row(number=9)]
# Partition 3 : [Row(number=2)]
# Partition 4 : [Row(number=4), Row(number=7)]
# Partition 5 : [Row(number=1), Row(number=5)]
# *****After coalesce(2):*******
# Partition 0 : [Row(number=0), Row(number=5), Row(number=2), Row(number=6)]
# Partition 1 : [Row(number=4), Row(number=8), Row(number=3), Row(number=1), Row(number=7), Row(number=9)]
# *****After coalesce(8) (should remain 4) [Because coalease will only reduce not increase]:*******
# Partition 0 : [Row(number=0), Row(number=5)]
# Partition 1 : [Row(number=2), Row(number=6)]
# Partition 2 : [Row(number=4), Row(number=8)]
# Partition 3 : [Row(number=3), Row(number=1), Row(number=7), Row(number=9)]