"""
Silver Layer: Student Data Validation
======================================
Gate 2: Structural Validation (Bronze → Silver)

Purpose: Clean and validate student data structure and formats
Focus: Schema conformance, data types, required fields, basic business rules
Action: DROP - Remove invalid records from the pipeline
Quality Dimensions: Validity, Completeness, Accuracy

This script transforms bronze data into clean, validated silver layer data by:
- Enforcing schema and data types
- Validating required fields
- Checking data formats and ranges
- Dropping records that don't meet structural standards

Author: Ahmed | DataMindAI
"""

from pyspark import pipelines as dp
from pyspark.sql.functions import (
    col, 
    to_date, 
    when, 
    year, 
    current_date,
    datediff,
    trim,
    upper,
    regexp_replace
)
import sys
sys.path.append('..')
from utils.quality_rules import StructuralValidationRules


@dp.table(
    name="silver_student_enrollments",
    comment="Validated and cleansed student enrollment data",
    table_properties={
        "quality.level": "silver",
        "pipelines.autoOptimize.managed": "true"
    }
)
@dp.expect_all_or_drop(StructuralValidationRules.get_rules())
def validate_silver_student_enrollments():
    """
    Transform bronze data into validated silver layer.
    
    Structural Validations Applied:
    ------------------------------
    Student ID Rules:
    - valid_student_id_format: 8-digit numeric format
    - student_id_not_null: Must be present
    
    Personal Info Rules:
    - valid_email: Standard email format
    - first_name_not_null: Required field
    - last_name_not_null: Required field
    - valid_age: Between 16 and 100
    
    Enrollment Rules:
    - course_code_format: 4 letters + 4 digits (e.g., COMP1001)
    - valid_enrollment_date: Between 2010-01-01 and today
    - valid_fee_status: H (Home), O (Overseas), or I (Islands)
    - valid_mode_of_study: FT (Full-time), PT (Part-time), or SW (Sandwich)
    - valid_tuition_fee: Between 0 and 50,000
    
    Transformations Applied:
    -----------------------
    1. Date parsing and validation
    2. String trimming and case standardization
    3. Data type casting
    4. Calculated fields (e.g., enrollment_year)
    
    Returns:
    -------
    DataFrame: Validated silver layer student enrollment data
    """
    
    # Read from bronze layer
    bronze_df = spark.read.table("bronze_student_enrollments")
    
    # Transform and validate
    silver_df = (
        bronze_df
            # Clean and standardize string fields
            .withColumn("student_id", trim(col("student_id")))
            .withColumn("first_name", trim(col("first_name")))
            .withColumn("last_name", trim(col("last_name")))
            .withColumn("email", trim(col("email")))
            .withColumn("course_code", upper(trim(col("course_code"))))
            .withColumn("fee_status", upper(trim(col("fee_status"))))
            .withColumn("mode_of_study", upper(trim(col("mode_of_study"))))
            .withColumn("country_code", upper(trim(col("country_code"))))
            
            # Parse and validate dates
            .withColumn("enrollment_date", to_date(col("enrollment_date"), "yyyy-MM-dd"))
            .withColumn("expected_completion_date", 
                       to_date(col("expected_completion_date"), "yyyy-MM-dd"))
            .withColumn("graduation_date", 
                       to_date(col("graduation_date"), "yyyy-MM-dd"))
            .withColumn("date_of_birth", to_date(col("date_of_birth"), "yyyy-MM-dd"))
            
            # Cast numeric fields
            .withColumn("age", col("age").cast("int"))
            .withColumn("tuition_fee", col("tuition_fee").cast("decimal(10,2)"))
            
            # Add calculated fields
            .withColumn("enrollment_year", year(col("enrollment_date")))
            .withColumn("enrollment_age_days", 
                       datediff(current_date(), col("enrollment_date")))
            .withColumn("is_international", 
                       when(col("fee_status") != "H", True).otherwise(False))
            
            # Select final columns for silver layer
            .select(
                "student_id",
                "first_name",
                "last_name",
                "email",
                "date_of_birth",
                "age",
                "course_code",
                "course_name",
                "enrollment_date",
                "enrollment_year",
                "enrollment_age_days",
                "expected_completion_date",
                "graduation_date",
                "fee_status",
                "mode_of_study",
                "tuition_fee",
                "country_code",
                "nationality",
                "is_international",
                "source_file",
                "ingestion_timestamp"
            )
    )
    
    return silver_df


@dp.view(
    name="silver_validation_summary",
    comment="Summary of validation results for silver layer"
)
def silver_validation_summary():
    """
    Provide summary statistics on silver layer validation.
    
    Metrics:
    -------
    - Total records processed
    - Records by fee status
    - Records by mode of study
    - Age distribution
    - Enrollment year distribution
    
    Returns:
    -------
    DataFrame: Validation summary statistics
    """
    return spark.sql("""
        SELECT 
            COUNT(*) as total_records,
            COUNT(DISTINCT student_id) as unique_students,
            COUNT(DISTINCT course_code) as unique_courses,
            
            -- Fee status distribution
            COUNT(CASE WHEN fee_status = 'H' THEN 1 END) as home_students,
            COUNT(CASE WHEN fee_status = 'O' THEN 1 END) as overseas_students,
            COUNT(CASE WHEN fee_status = 'I' THEN 1 END) as islands_students,
            
            -- Mode of study distribution
            COUNT(CASE WHEN mode_of_study = 'FT' THEN 1 END) as fulltime_students,
            COUNT(CASE WHEN mode_of_study = 'PT' THEN 1 END) as parttime_students,
            COUNT(CASE WHEN mode_of_study = 'SW' THEN 1 END) as sandwich_students,
            
            -- Age statistics
            MIN(age) as min_age,
            MAX(age) as max_age,
            ROUND(AVG(age), 2) as avg_age,
            
            -- Tuition fee statistics
            MIN(tuition_fee) as min_tuition,
            MAX(tuition_fee) as max_tuition,
            ROUND(AVG(tuition_fee), 2) as avg_tuition,
            
            -- Enrollment trends
            MIN(enrollment_date) as earliest_enrollment,
            MAX(enrollment_date) as latest_enrollment,
            COUNT(DISTINCT enrollment_year) as enrollment_years
            
        FROM silver_student_enrollments
    """)


@dp.view(
    name="silver_quality_issues",
    comment="Records that were dropped during silver validation"
)
def silver_quality_issues():
    """
    Identify records that were dropped during silver validation.
    
    This view helps data stewards understand what data quality issues exist
    in the source system and may need to be addressed.
    
    Returns:
    -------
    DataFrame: Records from bronze that didn't make it to silver
    """
    return spark.sql("""
        SELECT 
            b.student_id,
            b.email,
            b.course_code,
            b.enrollment_date,
            b.source_file,
            b.ingestion_timestamp,
            -- Identify specific issues
            CASE 
                WHEN b.student_id IS NULL THEN 'Missing student ID'
                WHEN b.student_id NOT RLIKE '^[0-9]{8}$' THEN 'Invalid student ID format'
                WHEN b.email IS NULL THEN 'Missing email'
                WHEN b.email NOT RLIKE '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,}$' 
                    THEN 'Invalid email format'
                WHEN b.course_code IS NULL THEN 'Missing course code'
                WHEN b.course_code NOT RLIKE '^[A-Z]{4}[0-9]{4}$' THEN 'Invalid course code format'
                WHEN b.enrollment_date IS NULL THEN 'Missing enrollment date'
                WHEN b.enrollment_date < '2010-01-01' THEN 'Enrollment date too old'
                WHEN b.enrollment_date > CURRENT_DATE() THEN 'Future enrollment date'
                WHEN b.fee_status NOT IN ('H', 'O', 'I') THEN 'Invalid fee status'
                WHEN b.mode_of_study NOT IN ('FT', 'PT', 'SW') THEN 'Invalid mode of study'
                WHEN b.tuition_fee < 0 OR b.tuition_fee > 50000 THEN 'Invalid tuition fee'
                WHEN b.age < 16 OR b.age > 100 THEN 'Invalid age'
                ELSE 'Multiple issues'
            END as issue_type
        FROM bronze_student_enrollments b
        LEFT JOIN silver_student_enrollments s 
            ON b.student_id = s.student_id 
            AND b.course_code = s.course_code
        WHERE s.student_id IS NULL
    """)


@dp.view(
    name="silver_duplicate_check",
    comment="Identify potential duplicate enrollments"
)
def silver_duplicate_check():
    """
    Check for duplicate student-course combinations.
    
    While duplicates are allowed at silver layer, this view helps identify
    them for potential investigation before moving to gold layer.
    
    Returns:
    -------
    DataFrame: Duplicate student enrollments
    """
    return spark.sql("""
        SELECT 
            student_id,
            course_code,
            COUNT(*) as enrollment_count,
            MIN(enrollment_date) as first_enrollment,
            MAX(enrollment_date) as last_enrollment,
            COLLECT_LIST(source_file) as source_files
        FROM silver_student_enrollments
        GROUP BY student_id, course_code
        HAVING COUNT(*) > 1
        ORDER BY enrollment_count DESC
    """)


"""
USAGE INSTRUCTIONS
==================

1. Prerequisites:
   - Bronze layer must be populated: bronze_student_enrollments
   - Appropriate permissions on silver schema

2. Run Pipeline:
   The pipeline will automatically apply all validations and drop invalid records.

3. Monitor Quality:
   -- Overall summary
   SELECT * FROM silver_validation_summary
   
   -- Check dropped records
   SELECT * FROM silver_quality_issues
   
   -- Find duplicates
   SELECT * FROM silver_duplicate_check

4. Quality Metrics:
   SELECT 
       expectation_name,
       passed_records,
       failed_records,
       ROUND(passed_records * 100.0 / (passed_records + failed_records), 2) as pass_rate
   FROM event_log
   WHERE dataset_name = 'silver_student_enrollments'
   AND event_type = 'flow_progress'

EXPECTED QUALITY THRESHOLDS
===========================
- Overall pass rate: >= 95%
- Student ID validity: >= 99%
- Email validity: >= 98%
- Date validity: >= 97%
- Fee status validity: >= 99%

COMMON DATA QUALITY ISSUES
===========================
1. Invalid Student ID Format:
   - Expected: 8 digits (e.g., "12345678")
   - Common errors: Leading zeros missing, alphanumeric IDs

2. Invalid Email Format:
   - Expected: standard email pattern
   - Common errors: Missing @ symbol, invalid domain

3. Invalid Course Codes:
   - Expected: 4 letters + 4 digits (e.g., "COMP1001")
   - Common errors: Wrong length, missing zeros

4. Invalid Dates:
   - Expected: Between 2010-01-01 and today
   - Common errors: Future dates, very old dates, invalid formats

5. Invalid Fee Status:
   - Expected: H, O, or I
   - Common errors: Lowercase, full words instead of codes

REMEDIATION ACTIONS
===================
For records in silver_quality_issues:
1. Contact source system owner
2. Fix data at source if systematic issue
3. Create manual correction process for exceptions
4. Update validation rules if business rules changed
"""
