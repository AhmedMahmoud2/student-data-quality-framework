"""
Student Data Quality Framework - Interactive Demo
==================================================
This notebook demonstrates the complete data quality pipeline from Bronze to Gold.

Follow the steps below to see data quality validation in action.

Author: Ahmed | DataMindAI
"""

# COMMAND ----------
# MAGIC %md
# MAGIC # Student Data Quality & Validation Framework
# MAGIC ## Interactive Demo Notebook
# MAGIC 
# MAGIC This notebook demonstrates:
# MAGIC 1. Sample data generation with intentional quality issues
# MAGIC 2. Bronze layer ingestion with technical validation
# MAGIC 3. Silver layer transformation with structural validation
# MAGIC 4. Gold layer business validation with quarantine pattern
# MAGIC 5. Quality metrics and monitoring
# MAGIC 
# MAGIC **Prerequisites:**
# MAGIC - Databricks Runtime 13.3 LTS or higher
# MAGIC - Unity Catalog enabled (optional but recommended)
# MAGIC - Permissions to create catalogs/schemas

# COMMAND ----------
# MAGIC %md
# MAGIC ## Step 1: Environment Setup

# COMMAND ----------

# Create catalog and schemas
spark.sql("""
CREATE CATALOG IF NOT EXISTS student_data
COMMENT 'Student enrollment data with quality framework'
""")

spark.sql("""
USE CATALOG student_data
""")

# Create schemas for each layer
for schema in ["bronze", "silver", "gold", "quarantine"]:
    spark.sql(f"""
    CREATE SCHEMA IF NOT EXISTS {schema}
    COMMENT '{schema.capitalize()} layer for student data'
    """)

print("✅ Environment setup complete!")
print("📂 Created catalog: student_data")
print("📂 Created schemas: bronze, silver, gold, quarantine")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Step 2: Generate Sample Data
# MAGIC 
# MAGIC We'll generate 10,000 student records with:
# MAGIC - 95% clean, valid data
# MAGIC - 5% records with intentional quality issues for testing

# COMMAND ----------

# Run the data generator
%run ./data/sample_data_generator

# Generate sample data
generate_sample_data(
    num_records=10000,
    issue_rate=0.05,
    output_path="/mnt/student-data/raw/enrollments/"
)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Step 3: Create Bronze Layer Pipeline
# MAGIC 
# MAGIC **Gate 1: Technical Validation**
# MAGIC - Purpose: Can we read the data?
# MAGIC - Action: WARN (keep all records)
# MAGIC - Focus: File readability, JSON parsing

# COMMAND ----------

from pyspark import pipelines as dp
from pyspark.sql.functions import *
import sys
sys.path.append('./src')
from utils.quality_rules import TechnicalValidationRules

# Bronze layer with technical validation
@dp.table(
    name="student_data.bronze.enrollments",
    comment="Raw student enrollment data with technical validation"
)
@dp.expect_all(TechnicalValidationRules.get_rules())
def bronze_layer():
    """Ingest raw data with technical validation."""
    return (
        spark.read.table("raw_student_enrollments")
            .withColumn("source_file", lit("sample_data_generator"))
            .withColumn("ingestion_timestamp", current_timestamp())
            .withColumn("raw_data", lit(None))
    )

print("✅ Bronze layer pipeline created")
print("📊 Technical validations applied:")
for rule_name in TechnicalValidationRules.get_rules().keys():
    print(f"   - {rule_name}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Step 4: Create Silver Layer Pipeline
# MAGIC 
# MAGIC **Gate 2: Structural Validation**
# MAGIC - Purpose: Is the data in the right shape?
# MAGIC - Action: DROP invalid records
# MAGIC - Focus: Schema conformance, data types, formats

# COMMAND ----------

from utils.quality_rules import StructuralValidationRules

# Silver layer with structural validation
@dp.table(
    name="student_data.silver.enrollments",
    comment="Validated and cleansed student enrollments"
)
@dp.expect_all_or_drop(StructuralValidationRules.get_rules())
def silver_layer():
    """Transform and validate data structure."""
    bronze_df = spark.read.table("student_data.bronze.enrollments")
    
    return (
        bronze_df
            .withColumn("student_id", trim(col("student_id")))
            .withColumn("email", trim(col("email")))
            .withColumn("course_code", upper(trim(col("course_code"))))
            .withColumn("fee_status", upper(trim(col("fee_status"))))
            .withColumn("mode_of_study", upper(trim(col("mode_of_study"))))
            .withColumn("enrollment_date", to_date(col("enrollment_date")))
            .withColumn("enrollment_year", year(col("enrollment_date")))
    )

print("✅ Silver layer pipeline created")
print("📊 Structural validations applied:")
for rule_name in StructuralValidationRules.get_rules().keys():
    print(f"   - {rule_name}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Step 5: Create Gold Layer with Quarantine
# MAGIC 
# MAGIC **Gate 3: Business Validation**
# MAGIC - Purpose: Does the data make business sense?
# MAGIC - Action: QUARANTINE invalid records
# MAGIC - Focus: HESA compliance, business rules, uniqueness

# COMMAND ----------

from utils.quality_rules import BusinessValidationRules

# Get business rules and quarantine condition
business_rules = BusinessValidationRules.get_rules()
quarantine_condition = BusinessValidationRules.get_quarantine_condition()

# Staging table with quality flag
@dp.table(
    name="student_data.gold.enrollments_staged",
    temporary=True,
    partition_cols=["quality_passed"]
)
@dp.expect_all(business_rules)
def gold_staged():
    """Stage gold data with business validation."""
    return (
        spark.read.table("student_data.silver.enrollments")
            .withColumn("quality_passed", ~expr(quarantine_condition))
            .withColumn("quality_check_timestamp", current_timestamp())
    )

# Final gold table (passed records only)
@dp.table(
    name="student_data.gold.enrollments",
    comment="HESA-ready student enrollments"
)
def gold_layer():
    """Business-ready gold data."""
    return (
        spark.read.table("student_data.gold.enrollments_staged")
            .filter("quality_passed = true")
            .drop("quality_passed")
    )

# Quarantine table (failed records)
@dp.table(
    name="student_data.quarantine.enrollments",
    comment="Records requiring manual review"
)
def quarantine_layer():
    """Quarantined records for investigation."""
    return (
        spark.read.table("student_data.gold.enrollments_staged")
            .filter("quality_passed = false")
    )

print("✅ Gold layer pipeline created")
print("✅ Quarantine pattern implemented")
print("📊 Business validations applied:")
for rule_name in business_rules.keys():
    print(f"   - {rule_name}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Step 6: Run the Complete Pipeline

# COMMAND ----------

# Trigger pipeline execution
# Note: In production, this would be configured in DLT pipeline settings

# For demo purposes, let's manually execute each layer
print("🚀 Executing Bronze Layer...")
bronze_layer().write.mode("overwrite").saveAsTable("student_data.bronze.enrollments")

print("🚀 Executing Silver Layer...")
silver_layer().write.mode("overwrite").saveAsTable("student_data.silver.enrollments")

print("🚀 Executing Gold Layer...")
gold_staged().write.mode("overwrite").saveAsTable("student_data.gold.enrollments_staged")
gold_layer().write.mode("overwrite").saveAsTable("student_data.gold.enrollments")
quarantine_layer().write.mode("overwrite").saveAsTable("student_data.quarantine.enrollments")

print("\n✅ Pipeline execution complete!")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Step 7: View Quality Metrics

# COMMAND ----------

# Layer-by-layer record counts
print("📊 RECORD COUNTS BY LAYER")
print("=" * 60)

record_counts = spark.sql("""
    SELECT 
        'Bronze' as layer,
        COUNT(*) as records,
        0 as dropped
    FROM student_data.bronze.enrollments
    
    UNION ALL
    
    SELECT 
        'Silver' as layer,
        COUNT(*) as records,
        (SELECT COUNT(*) FROM student_data.bronze.enrollments) - COUNT(*) as dropped
    FROM student_data.silver.enrollments
    
    UNION ALL
    
    SELECT 
        'Gold' as layer,
        COUNT(*) as records,
        (SELECT COUNT(*) FROM student_data.quarantine.enrollments) as dropped
    FROM student_data.gold.enrollments
    
    ORDER BY 
        CASE layer 
            WHEN 'Bronze' THEN 1
            WHEN 'Silver' THEN 2
            WHEN 'Gold' THEN 3
        END
""")

display(record_counts)

# COMMAND ----------

# Calculate pass rates
print("📈 QUALITY PASS RATES")
print("=" * 60)

pass_rates = spark.sql("""
    WITH counts AS (
        SELECT 
            (SELECT COUNT(*) FROM student_data.bronze.enrollments) as bronze_count,
            (SELECT COUNT(*) FROM student_data.silver.enrollments) as silver_count,
            (SELECT COUNT(*) FROM student_data.gold.enrollments) as gold_count
    )
    SELECT 
        'Bronze → Silver' as transition,
        ROUND(silver_count * 100.0 / bronze_count, 2) as pass_rate_pct,
        CASE 
            WHEN ROUND(silver_count * 100.0 / bronze_count, 2) >= 95 THEN '✅ MEETS SLA'
            ELSE '⚠️ BELOW SLA'
        END as status
    FROM counts
    
    UNION ALL
    
    SELECT 
        'Silver → Gold' as transition,
        ROUND(gold_count * 100.0 / silver_count, 2) as pass_rate_pct,
        CASE 
            WHEN ROUND(gold_count * 100.0 / silver_count, 2) >= 98 THEN '✅ MEETS SLA'
            ELSE '⚠️ BELOW SLA'
        END as status
    FROM counts
    
    UNION ALL
    
    SELECT 
        'Bronze → Gold (Overall)' as transition,
        ROUND(gold_count * 100.0 / bronze_count, 2) as pass_rate_pct,
        CASE 
            WHEN ROUND(gold_count * 100.0 / bronze_count, 2) >= 95 THEN '✅ MEETS SLA'
            ELSE '⚠️ BELOW SLA'
        END as status
    FROM counts
""")

display(pass_rates)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Step 8: Examine Quarantined Records

# COMMAND ----------

# Show quarantined records
print("⚠️ QUARANTINED RECORDS")
print("=" * 60)
print("These records failed business validation and require review:")

quarantined = spark.sql("""
    SELECT 
        student_id,
        email,
        course_code,
        enrollment_date,
        fee_status,
        country_code,
        tuition_fee,
        -- Identify the issue
        CASE 
            WHEN fee_status = 'H' AND country_code != 'GB' 
                THEN 'Home fee but non-GB country'
            WHEN course_code LIKE 'UG%' AND tuition_fee > 9250 
                THEN 'UG fee exceeds £9,250 cap'
            WHEN course_code LIKE 'PG%' AND tuition_fee > 35000 
                THEN 'PG fee exceeds £35,000 cap'
            ELSE 'Other business rule violation'
        END as issue_reason
    FROM student_data.quarantine.enrollments
    LIMIT 20
""")

display(quarantined)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Step 9: HESA Compliance Summary

# COMMAND ----------

# HESA compliance metrics
print("📋 HESA COMPLIANCE SUMMARY")
print("=" * 60)

hesa_summary = spark.sql("""
    SELECT 
        COUNT(*) as total_students,
        
        -- Fee status distribution
        COUNT(CASE WHEN fee_status = 'H' THEN 1 END) as home_students,
        COUNT(CASE WHEN fee_status = 'O' THEN 1 END) as overseas_students,
        COUNT(CASE WHEN fee_status = 'I' THEN 1 END) as islands_students,
        
        -- Mode of study distribution
        COUNT(CASE WHEN mode_of_study = 'FT' THEN 1 END) as fulltime,
        COUNT(CASE WHEN mode_of_study = 'PT' THEN 1 END) as parttime,
        COUNT(CASE WHEN mode_of_study = 'SW' THEN 1 END) as sandwich,
        
        -- Compliance checks
        ROUND(COUNT(CASE WHEN fee_status IN ('H','O','I') THEN 1 END) * 100.0 / COUNT(*), 2) 
            as fee_status_compliance_pct,
        ROUND(COUNT(CASE WHEN mode_of_study IN ('FT','PT','SW') THEN 1 END) * 100.0 / COUNT(*), 2) 
            as study_mode_compliance_pct,
        
        -- Average tuition fee
        ROUND(AVG(tuition_fee), 2) as avg_tuition_fee
        
    FROM student_data.gold.enrollments
""")

display(hesa_summary)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Step 10: Data Quality Dashboard

# COMMAND ----------

# Create comprehensive dashboard
dashboard = spark.sql("""
    WITH layer_stats AS (
        SELECT 'Bronze' as layer, COUNT(*) as records FROM student_data.bronze.enrollments
        UNION ALL
        SELECT 'Silver' as layer, COUNT(*) as records FROM student_data.silver.enrollments
        UNION ALL
        SELECT 'Gold' as layer, COUNT(*) as records FROM student_data.gold.enrollments
        UNION ALL
        SELECT 'Quarantine' as layer, COUNT(*) as records FROM student_data.quarantine.enrollments
    )
    SELECT 
        layer,
        records,
        ROUND(records * 100.0 / (SELECT records FROM layer_stats WHERE layer = 'Bronze'), 2) as pct_of_source
    FROM layer_stats
    ORDER BY 
        CASE layer 
            WHEN 'Bronze' THEN 1
            WHEN 'Silver' THEN 2
            WHEN 'Gold' THEN 3
            WHEN 'Quarantine' THEN 4
        END
""")

print("📊 COMPLETE DATA QUALITY DASHBOARD")
print("=" * 60)
display(dashboard)

# COMMAND ----------
# MAGIC %md
# MAGIC ## Summary
# MAGIC 
# MAGIC ### What We've Demonstrated:
# MAGIC 
# MAGIC 1. **Three Quality Gates**:
# MAGIC    - Gate 1 (Bronze): Technical validation with WARN
# MAGIC    - Gate 2 (Silver): Structural validation with DROP
# MAGIC    - Gate 3 (Gold): Business validation with QUARANTINE
# MAGIC 
# MAGIC 2. **Quality Dimensions**:
# MAGIC    - Validity: Format and type checking
# MAGIC    - Completeness: Required fields present
# MAGIC    - Accuracy: Values within expected ranges
# MAGIC    - Consistency: Cross-field business logic
# MAGIC    - Timeliness: Data freshness checks
# MAGIC    - Uniqueness: Primary key validation
# MAGIC 
# MAGIC 3. **Quarantine Pattern**:
# MAGIC    - Invalid records isolated for review
# MAGIC    - No data loss - everything tracked
# MAGIC    - Clear audit trail
# MAGIC 
# MAGIC 4. **Quality Metrics**:
# MAGIC    - Pass rates by layer
# MAGIC    - HESA compliance metrics
# MAGIC    - Data quality dashboard
# MAGIC 
# MAGIC ### Next Steps:
# MAGIC 
# MAGIC 1. Review quarantined records
# MAGIC 2. Investigate root causes
# MAGIC 3. Adjust quality thresholds if needed
# MAGIC 4. Deploy to production DLT pipeline
# MAGIC 5. Set up alerting on quality metrics
# MAGIC 
# MAGIC ### Resources:
# MAGIC 
# MAGIC - [Implementation Guide](./docs/IMPLEMENTATION_GUIDE.md)
# MAGIC - [Quality Dimensions](./docs/QUALITY_DIMENSIONS.md)
# MAGIC - [Troubleshooting](./docs/TROUBLESHOOTING.md)
# MAGIC 
# MAGIC ---
# MAGIC **Author**: Ahmed | DataMindAI  
# MAGIC **Website**: [datamindaiwithhmed.com](https://datamindaiwithhmed.com)
