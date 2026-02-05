from pyspark.sql import SparkSession
from pyspark.sql.functions import col,udf,split,count

spark = SparkSession.builder.appName("Drop").master("spark://spark-master:7077").config("spark.eventLog.dir", "hdfs://namenode:9000/spark-logs").enableHiveSupport().config("hive.metastore.uris", "thrift://hive-metastore:9083").getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

schma = "orderid int, product string , amt int, city string , cid int, er_data string"

df = spark.read.csv("file:/home/assets/salesdata_1.csv",header=True,mode="permissive",schema=schma,columnNameOfCorruptRecord="er_data")

newdf = df.fillna({"product": "NA", "amt": 0,"city":"NA"})

newdf.dropna(subset="cid").show()

df.select("*").where("orderid in (7,8,12,14)").show()

spark.sql("show tables").show()

schma = "cid int ,name string ,age int ,city string ,dob string, er_data string"

cust_dt = spark.read.csv("file:/home/assets/sales/cust_details.csv",mode="permissive",header=True,schema=schma,columnNameOfCorruptRecord="er_data")

cust_dt.show()

# creating a UDF function to change the city of  full string to Abbreviation 
# eg : Texas Lundon Swansi UK -> TLS UK 
#       Lundon Judos Thriveni ASA -> LJT ASA
def change_city(city):
    try:
        parts = city.split()
        if not parts:
            return city
        result = []
        idx = 0
        if parts[0].isupper() and len(parts[0]) <= 4:
            result.append(parts[0])
            idx = 1
        abbrev = []
        for part in parts[idx:]:
            if part.isupper() and len(part) <= 4:
                abbrev.append(part)
            else:
                abbrev.append(part[0])
        result.append(''.join(abbrev))
        return ' '.join(result)
    except Exception:
        return city

change_city_udf = udf(change_city)

cust_dt_trans = cust_dt.withColumn("city",change_city_udf(col("city")))

sales_schema = "pid int, product string , amount int, date string, city string , cid int, er_data string"

sls_dta = spark.read.csv("file:/home/assets/sales/sales_prod.csv",mode="permissive",header=True,schema=sales_schema,columnNameOfCorruptRecord="er_data")

sls_dta.show()

# Cache the DataFrame before querying corrupt records
sls_dta.cache()
# Now we can safely show the corrupt records
sls_dta.select("er_data").show()

# Function to parse error data strings into arrays
from pyspark.sql.functions import regexp_replace, split, element_at

# Clean and split the error data
sls_er_dta = sls_dta.filter(col("er_data").isNotNull()).select("er_data")

# Clean the string by removing brackets and splitting
cleaned_er_df = sls_er_dta.withColumn("cleaned", regexp_replace("er_data", "\\[|\\]", "")) \
    .withColumn("split_data", split(col("cleaned"), ","))

# Create a new DataFrame with proper columns
parsed_er_df = cleaned_er_df.select(
    element_at("split_data", 1).cast("int").alias("pid"),
    regexp_replace(element_at("split_data", 2), "^\s+|\s+$", "").alias("product"),
    element_at("split_data", 3).cast("int").alias("amount"),
    regexp_replace(element_at("split_data", 4), "^\s+|\s+$", "").alias("date"),
    regexp_replace(element_at("split_data", 5), "^\s+|\s+$", "").alias("city"),
    element_at("split_data", 6).cast("int").alias("cid")
)

# Show the parsed error data
parsed_er_df.show(truncate=False)

# Union the parsed error data with the main DataFrame
sls_dta = sls_dta.filter(col("er_data").isNull()).drop("er_data")
sls_dta = sls_dta.unionByName(parsed_er_df, allowMissingColumns=True)

# handle null values

sls_dta = sls_dta.fillna("NA","city")
sls_dta = sls_dta.fillna({"product":"NA","amount":0}).filter("cid is not null")

# Transform the city column using the UDF
sls_dta = sls_dta.withColumn("city",change_city_udf(col("city")))

cust_dt = cust_dt.drop("er_data")
sls_dta = sls_dta.drop("er_data")

cust_dt = cust_dt.withColumn("city",change_city_udf(col("city")))

cust_dt.createOrReplaceTempView("cust_dt")
sls_dta.createOrReplaceTempView("sls_dta")

split()

# joining techniques types

# SQL sort hand

spark.sql("select * from cust_dt a join sls_dta b using(cid)").show()

spark.sql("select * from cust_dt a inner join sls_dta b on a.cid = b.cid").show()

cust_dt.join(sls_dta, on="cid", how="inner").show()

cust_dt.join(sls_dta, on=["cid", "city"], how="inner").show()

cust_dt.join(
    sls_dta, 
    on=[cust_dt.cid == sls_dta.cid], 
    how="inner"
).show()

# this will use for same column with different name
cust_dt.join(
    sls_dta,
    on=(col("cid") == col("cust_id")),
    how="inner"
).show()

cust_dt.alias("cust_dt").join(
    sls_dta.alias("sls_dta"),
    on=(col("cust_dt.cid") == col("sls_dta.cid")),
    how="inner"
).show()

cust_dt.join(
    sls_dta,
    (cust_dt.cid == sls_dta.cid) & (cust_dt.city == sls_dta.city),
    "inner"
).show()

# left join 

cust_dt.join(sls_dta,"cid","left").show()

cust_dt.join(sls_dta,"cid","left").orderBy("cid",ascending=False).show()

# right join 

cust_dt.join(sls_dta,"cid","right").orderBy("cid",ascending=False).show()

# full join 

cust_dt.join(sls_dta,"cid","full").count()

# cross join

cust_dt.crossJoin(sls_dta).count()

cust_dt.crossJoin(sls_dta).show()

# semi join -> returns rows from the left DataFrame where there is a match in the right DataFrame, but does not include columns from the right DataFrame.

# semi join [DSL] -> exists [SQL]

cust_dt.join(sls_dta,"cid","left_semi").show()

cust_dt.join(sls_dta,"cid","semi").show()

# anti join -> returns rows from the left DataFrame where there are no matches in the right DataFrame.

# anti join [DSL] -> not exists [SQL]

cust_dt.join(sls_dta,"cid","left_anti").show()

cust_dt.explain()

sls_dta.groupBy("city").count().orderBy("count",ascending=False).show()

sls_dta.groupby("cid").count().show()

sls_dta.groupby("cid").count().alias("cnt").show() # this one Wrong  -> method in PySpark needs to be applied to a column, not to the entire DataFrame. Here's how to fix it:

sls_dta.groupby("cid").agg(count("*").alias("cnt")).where("cnt > 1").show()

