"""
Bronze Layer: Student Data Ingestion
=====================================
Gate 1: Technical Validation (Source → Bronze)

Purpose: Ingest raw student enrollment data with minimal transformation
Focus: File readability, parsing, basic technical checks
Action: WARN - Keep all records for investigation
Quality Dimension: Validity (format)

This script reads raw student enrollment data from cloud storage and performs
basic technical validation to ensure the data is readable and parseable.

Author: Ahmed | DataMindAI
"""

from pyspark import pipelines as dp
from pyspark.sql.functions import (
    current_timestamp, 
    input_file_name, 
    col,
    from_json,
    schema_of_json,
    lit
)
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DoubleType, DateType
import sys
sys.path.append('..')
from utils.quality_rules import TechnicalValidationRules


# Define expected schema for student enrollment data
STUDENT_ENROLLMENT_SCHEMA = StructType([
    StructField("student_id", StringType(), True),
    StructField("first_name", StringType(), True),
    StructField("last_name", StringType(), True),
    StructField("email", StringType(), True),
    StructField("date_of_birth", StringType(), True),
    StructField("age", IntegerType(), True),
    StructField("course_code", StringType(), True),
    StructField("course_name", StringType(), True),
    StructField("enrollment_date", StringType(), True),
    StructField("expected_completion_date", StringType(), True),
    StructField("graduation_date", StringType(), True),
    StructField("fee_status", StringType(), True),
    StructField("mode_of_study", StringType(), True),
    StructField("tuition_fee", DoubleType(), True),
    StructField("country_code", StringType(), True),
    StructField("nationality", StringType(), True)
])


@dp.table(
    name="bronze_student_enrollments",
    comment="Raw student enrollment data from SITS with technical validation",
    table_properties={
        "quality.level": "bronze",
        "pipelines.autoOptimize.managed": "true"
    }
)
@dp.expect_all(TechnicalValidationRules.get_rules())
def ingest_bronze_student_enrollments():
    """
    Ingest raw student enrollment data from cloud storage.
    
    Technical Validations Applied:
    -----------------------------
    1. file_readable: Source file path is captured
    2. has_payload: Raw data is not empty
    3. valid_json: Data can be parsed as JSON
    4. has_ingestion_timestamp: Ingestion timestamp is recorded
    5. non_empty_record: Raw data field is not null
    
    Expected Input:
    --------------
    - Location: /mnt/student-data/raw/enrollments/
    - Format: JSON (one record per line or array of records)
    - Frequency: Daily batch or continuous streaming
    
    Output:
    ------
    Bronze table: bronze_student_enrollments
    - All raw data preserved
    - Metadata columns added (source_file, ingestion_timestamp)
    - Technical validation metrics tracked
    
    Returns:
    -------
    DataFrame: Bronze layer student enrollment data
    """
    
    # Read raw JSON data from cloud storage
    # Auto Loader (cloudFiles) provides schema inference and evolution
    raw_df = (
        spark.readStream
            .format("cloudFiles")
            .option("cloudFiles.format", "json")
            .option("cloudFiles.schemaLocation", "/mnt/checkpoint/bronze_student_schema")
            .option("cloudFiles.inferColumnTypes", "true")
            .option("cloudFiles.schemaEvolutionMode", "rescue")
            .load("/mnt/student-data/raw/enrollments/")
    )
    
    # Add metadata columns for lineage and debugging
    bronze_df = (
        raw_df
            .withColumn("source_file", input_file_name())
            .withColumn("ingestion_timestamp", current_timestamp())
            .withColumn("raw_data", col("_rescued_data"))  # Capture any schema mismatches
    )
    
    return bronze_df


@dp.table(
    name="bronze_student_enrollments_batch",
    comment="Batch version of bronze student enrollments for historical loads"
)
@dp.expect_all(TechnicalValidationRules.get_rules())
def ingest_bronze_student_enrollments_batch():
    """
    Batch ingestion variant for historical data loads.
    
    Use this for:
    - Initial historical data load
    - Backfilling missing data
    - Ad-hoc data imports
    
    Returns:
    -------
    DataFrame: Bronze layer student enrollment data (batch)
    """
    
    # Read batch JSON data
    raw_df = (
        spark.read
            .format("json")
            .schema(STUDENT_ENROLLMENT_SCHEMA)
            .load("/mnt/student-data/raw/enrollments/")
    )
    
    # Add metadata columns
    bronze_df = (
        raw_df
            .withColumn("source_file", input_file_name())
            .withColumn("ingestion_timestamp", current_timestamp())
            .withColumn("raw_data", lit(None).cast(StringType()))
    )
    
    return bronze_df


# Quality monitoring view for bronze layer
@dp.view(
    name="bronze_quality_metrics",
    comment="Quality metrics for bronze layer ingestion"
)
def bronze_quality_metrics():
    """
    Monitor bronze layer quality metrics.
    
    Metrics Tracked:
    ---------------
    - Total records ingested
    - Records with technical issues
    - Pass rate by validation rule
    - Ingestion timestamp distribution
    
    Returns:
    -------
    DataFrame: Quality metrics summary
    """
    return spark.sql("""
        SELECT 
            'bronze_student_enrollments' as layer,
            COUNT(*) as total_records,
            COUNT(CASE WHEN source_file IS NULL THEN 1 END) as missing_source_file,
            COUNT(CASE WHEN raw_data IS NOT NULL THEN 1 END) as records_with_issues,
            MIN(ingestion_timestamp) as first_ingestion,
            MAX(ingestion_timestamp) as last_ingestion,
            COUNT(DISTINCT DATE(ingestion_timestamp)) as ingestion_days
        FROM bronze_student_enrollments
    """)


"""
USAGE INSTRUCTIONS
==================

1. Setup Prerequisites:
   - Ensure /mnt/student-data/raw/enrollments/ contains JSON files
   - Grant appropriate permissions to the service principal
   - Create checkpoint location: /mnt/checkpoint/bronze_student_schema

2. Deploy Pipeline:
   databricks pipelines create --settings pipeline_config.json

3. Monitor Quality:
   SELECT * FROM bronze_quality_metrics

4. Troubleshooting:
   - Check _rescued_data column for schema mismatches
   - Review source_file for problematic files
   - Query event_log for expectation failures

EXAMPLE DATA FORMAT
===================
{
    "student_id": "12345678",
    "first_name": "Jane",
    "last_name": "Smith",
    "email": "jane.smith@university.ac.uk",
    "date_of_birth": "2000-05-15",
    "age": 24,
    "course_code": "COMP1001",
    "course_name": "Computer Science BSc",
    "enrollment_date": "2023-09-01",
    "expected_completion_date": "2026-06-30",
    "graduation_date": null,
    "fee_status": "H",
    "mode_of_study": "FT",
    "tuition_fee": 9250.00,
    "country_code": "GB",
    "nationality": "British"
}

QUALITY EXPECTATIONS
====================
All expectations use WARN action - no records are dropped at bronze layer.
This ensures we have a complete audit trail of all data received.

Failed expectations indicate:
- Corrupted files
- Schema evolution issues
- Integration problems with source system

ACTION ITEMS FOR FAILED EXPECTATIONS
====================================
1. Review source_file to identify problematic files
2. Check _rescued_data for schema mismatches
3. Contact source system owner if pattern of failures
4. Consider schema evolution if intentional changes
"""
