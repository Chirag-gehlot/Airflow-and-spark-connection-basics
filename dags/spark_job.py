
from pyspark.sql import SparkSession
from pyspark.sql.functions import sum

# Create Spark session
spark = SparkSession.builder \
    .appName("AirflowSparkSalesJob") \
    .getOrCreate()

# Sample sales data
data = [
    ("Laptop", 50000),
    ("Mobile", 20000),
    ("Laptop", 60000),
    ("Tablet", 15000),
    ("Mobile", 25000)
]

columns = ["product", "sales"]

# Create DataFrame
df = spark.createDataFrame(data, columns)

print("Original Sales Data:")
df.show()

# Calculate total sales by product
result = df.groupBy("product").agg(
    sum("sales").alias("total_sales")
)

print("Aggregated Sales:")
result.show()

spark.stop()
