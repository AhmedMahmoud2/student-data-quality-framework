"""
Gold Layer: Business-Ready Student Data
========================================
Gate 3: Business Validation (Silver → Gold)

Purpose: Ensure data meets business requirements and regulatory compliance
Focus: Cross-field logic, business KPIs, HESA compliance, uniqueness
Action: FAIL or QUARANTINE - Zero tolerance for business rule violations
Quality Dimensions: Consistency, Timeliness, Uniqueness

This script creates business-ready data by:
- Validating HESA compliance rules
- Enforcing business logic constraints
- Ensuring data uniqueness (primary key)
- Quarantining invalid records for investigation
- Providing audit trail for quality decisions

Author: Ahmed | DataMindAI
"""

from pyspark import pipelines as dp
from pyspark.sql.functions import (
    col, 
    expr, 
    current_timestamp,
    sha2,
    concat_ws,
    when,
    count
)
import sys
sys.path.append('..')
from utils.quality_rules import BusinessValidationRules


# Get business validation rules
business_rules = BusinessValidationRules.get_rules()
quarantine_condition = BusinessValidationRules.get_quarantine_condition()


@dp.table(
    name="gold_student_enrollments_staged",
    comment="Staged gold data with quality flag for business validation",
    temporary=True,
    partition_cols=["quality_passed"],
    table_properties={
        "quality.level": "gold_staging"
    }
)
@dp.expect_all(business_rules)
def stage_gold_student_enrollments():
    """
    Stage silver data with business validation quality flag.
    
    Business Validations Applied:
    ----------------------------
    HESA Compliance Rules:
    - hesa_valid_fee_status: Fee status in (H, O, I)
    - hesa_valid_study_mode: Mode of study in (FT, PT, SW)
    - hesa_uk_home_fee_logic: If fee_status='H', country must be 'GB'
    
    Business Logic Rules:
    - enrollment_before_graduation: Enrollment date < graduation date
    - undergraduate_fee_cap: UG courses <= £9,250
    - postgraduate_fee_cap: PG courses <= £35,000
    - valid_course_duration: Completion date > enrollment date
    
    Timeliness Rules:
    - recent_enrollment: Within last 24 months
    - fresh_data: Ingested within last 24 hours
    
    Transformations:
    ---------------
    1. Add quality_passed flag (Boolean)
    2. Add quality_check_timestamp
    3. Add record_hash for change detection
    4. Add validation_errors (list of failed rules)
    
    Returns:
    -------
    DataFrame: Staged gold data with quality flag
    """
    
    silver_df = spark.read.table("silver_student_enrollments")
    
    # Add quality flag and metadata
    staged_df = (
        silver_df
            # Quality flag: False if any business rule fails
            .withColumn("quality_passed", ~expr(quarantine_condition))
            
            # Add quality check timestamp
            .withColumn("quality_check_timestamp", current_timestamp())
            
            # Create record hash for change detection
            .withColumn("record_hash", 
                       sha2(concat_ws("||",
                                     col("student_id"),
                                     col("course_code"),
                                     col("enrollment_date"),
                                     col("tuition_fee"),
                                     col("fee_status")), 256))
            
            # Add validation error details (for debugging quarantined records)
            .withColumn("validation_errors", 
                       when(~col("quality_passed"),
                            concat_ws(", ",
                                when(col("fee_status").isin("H", "O", "I"), None)
                                    .otherwise("Invalid fee status"),
                                when(col("mode_of_study").isin("FT", "PT", "SW"), None)
                                    .otherwise("Invalid mode of study"),
                                when((col("fee_status") == "H") & (col("country_code") != "GB"), 
                                     "Home fee status but not GB country")
                                    .otherwise(None),
                                when((col("course_code").startswith("UG")) & (col("tuition_fee") > 9250),
                                     "UG fee exceeds cap")
                                    .otherwise(None),
                                when((col("course_code").startswith("PG")) & (col("tuition_fee") > 35000),
                                     "PG fee exceeds cap")
                                    .otherwise(None)
                            ))
                       .otherwise(None))
    )
    
    return staged_df


@dp.table(
    name="gold_student_enrollments",
    comment="HESA-ready student enrollments for reporting and analytics",
    table_properties={
        "quality.level": "gold",
        "delta.enableChangeDataFeed": "true",
        "pipelines.autoOptimize.managed": "true"
    }
)
def create_gold_student_enrollments():
    """
    Create final gold layer with only quality-passed records.
    
    This table contains:
    - Only records that pass all business validations
    - Primary key uniqueness enforced
    - Ready for HESA reporting
    - Ready for analytics and ML
    - Change data feed enabled for downstream consumers
    
    SLA: >= 98% of silver records should pass to gold
    
    Returns:
    -------
    DataFrame: Business-ready student enrollment data
    """
    
    return (
        spark.read.table("gold_student_enrollments_staged")
            .filter("quality_passed = true")
            .drop("quality_passed", "validation_errors")  # Clean up metadata columns
    )


@dp.table(
    name="quarantine_student_enrollments",
    comment="Records that failed business validation - requires manual review",
    table_properties={
        "quality.level": "quarantine",
        "quarantine.reason": "business_validation_failure"
    }
)
def create_quarantine_enrollments():
    """
    Quarantine records that failed business validation.
    
    These records require:
    - Manual review by data stewards
    - Investigation of root cause
    - Decision on correction or exception
    - Communication with source system owner
    
    Common Quarantine Reasons:
    -------------------------
    1. Home fee status but non-GB country
    2. Tuition fees exceeding regulatory caps
    3. Invalid HESA codes
    4. Data too old (> 24 months)
    5. Enrollment date after graduation date
    
    Returns:
    -------
    DataFrame: Quarantined student enrollment records
    """
    
    return (
        spark.read.table("gold_student_enrollments_staged")
            .filter("quality_passed = false")
    )


# Primary Key Uniqueness Validation
@dp.view(
    name="gold_pk_validation",
    comment="Validates primary key uniqueness for gold layer"
)
@dp.expect_or_fail("unique_student_course_combination", "duplicate_count = 1")
def validate_primary_key_uniqueness():
    """
    Ensure each student-course combination is unique.
    
    Primary Key: (student_id, course_code)
    
    If this expectation fails, the pipeline will stop and require
    manual intervention to resolve duplicates.
    
    Returns:
    -------
    DataFrame: Record counts by student-course combination
    """
    
    return (
        spark.read.table("gold_student_enrollments")
            .groupBy("student_id", "course_code")
            .agg(count("*").alias("duplicate_count"))
    )


# Row Count Reconciliation
@dp.view(
    name="gold_row_count_validation",
    comment="Validates acceptable data loss from bronze to gold"
)
@dp.expect_or_fail("acceptable_data_loss", "loss_percentage <= 5.0")
def validate_row_count_reconciliation():
    """
    Ensure data loss from bronze to gold is within acceptable limits.
    
    SLA: <= 5% data loss from bronze to gold
    
    Data loss can occur due to:
    - Invalid records dropped at silver (structural issues)
    - Invalid records quarantined at gold (business issues)
    
    If data loss exceeds 5%, investigate:
    1. Check silver_quality_issues view
    2. Check quarantine_student_enrollments
    3. Review expectation metrics in event_log
    
    Returns:
    -------
    DataFrame: Row count reconciliation across layers
    """
    
    return spark.sql("""
        SELECT 
            (SELECT COUNT(*) FROM bronze_student_enrollments) as bronze_count,
            (SELECT COUNT(*) FROM silver_student_enrollments) as silver_count,
            (SELECT COUNT(*) FROM gold_student_enrollments) as gold_count,
            (SELECT COUNT(*) FROM quarantine_student_enrollments) as quarantine_count,
            ROUND((1 - (
                (SELECT COUNT(*) FROM gold_student_enrollments) * 1.0 / 
                (SELECT COUNT(*) FROM bronze_student_enrollments)
            )) * 100, 2) as loss_percentage,
            CASE 
                WHEN ROUND((1 - (
                    (SELECT COUNT(*) FROM gold_student_enrollments) * 1.0 / 
                    (SELECT COUNT(*) FROM bronze_student_enrollments)
                )) * 100, 2) <= 5.0 THEN 'PASS'
                ELSE 'FAIL'
            END as quality_status
    """)


# Quality Metrics Dashboard
@dp.view(
    name="gold_quality_dashboard",
    comment="Comprehensive quality metrics for gold layer"
)
def create_gold_quality_dashboard():
    """
    Create quality metrics dashboard for monitoring.
    
    Metrics Included:
    ----------------
    - Layer-by-layer record counts
    - Pass rates for each expectation
    - Quarantine statistics
    - HESA compliance summary
    - Data freshness indicators
    
    Returns:
    -------
    DataFrame: Quality metrics dashboard
    """
    
    return spark.sql("""
        WITH layer_counts AS (
            SELECT 
                'Bronze' as layer,
                COUNT(*) as record_count,
                0 as quarantine_count
            FROM bronze_student_enrollments
            
            UNION ALL
            
            SELECT 
                'Silver' as layer,
                COUNT(*) as record_count,
                (SELECT COUNT(*) FROM bronze_student_enrollments) - COUNT(*) as quarantine_count
            FROM silver_student_enrollments
            
            UNION ALL
            
            SELECT 
                'Gold' as layer,
                COUNT(*) as record_count,
                (SELECT COUNT(*) FROM quarantine_student_enrollments) as quarantine_count
            FROM gold_student_enrollments
        ),
        quality_metrics AS (
            SELECT 
                COUNT(*) as total_gold_records,
                COUNT(CASE WHEN fee_status = 'H' THEN 1 END) as home_students,
                COUNT(CASE WHEN fee_status = 'O' THEN 1 END) as overseas_students,
                COUNT(CASE WHEN fee_status = 'I' THEN 1 END) as islands_students,
                ROUND(AVG(tuition_fee), 2) as avg_tuition_fee,
                MAX(quality_check_timestamp) as last_quality_check
            FROM gold_student_enrollments
        )
        SELECT 
            lc.*,
            ROUND(lc.record_count * 100.0 / 
                  (SELECT record_count FROM layer_counts WHERE layer = 'Bronze'), 2) as pass_rate_pct,
            qm.total_gold_records,
            qm.home_students,
            qm.overseas_students,
            qm.islands_students,
            qm.avg_tuition_fee,
            qm.last_quality_check
        FROM layer_counts lc
        CROSS JOIN quality_metrics qm
        ORDER BY 
            CASE layer
                WHEN 'Bronze' THEN 1
                WHEN 'Silver' THEN 2
                WHEN 'Gold' THEN 3
            END
    """)


"""
USAGE INSTRUCTIONS
==================

1. Prerequisites:
   - Silver layer populated: silver_student_enrollments
   - Appropriate permissions on gold and quarantine schemas

2. Deploy Pipeline:
   The pipeline will automatically:
   - Apply business validations
   - Quarantine invalid records
   - Validate primary key uniqueness
   - Check data loss thresholds
   - Fail if critical expectations not met

3. Monitor Quality:
   -- Dashboard
   SELECT * FROM gold_quality_dashboard
   
   -- Quarantined records
   SELECT * FROM quarantine_student_enrollments
   ORDER BY quality_check_timestamp DESC
   
   -- PK validation
   SELECT * FROM gold_pk_validation
   WHERE duplicate_count > 1
   
   -- Row reconciliation
   SELECT * FROM gold_row_count_validation

4. Handle Quarantined Records:
   a) Investigate validation_errors column
   b) Contact source system if systematic issue
   c) Create exception request if business justified
   d) Fix and reprocess if data error

QUALITY THRESHOLDS
==================
- Bronze to Gold pass rate: >= 95%
- Primary key uniqueness: 100%
- HESA compliance: >= 98%
- Data freshness: >= 99% within 24 hours

EXPECTED RESULTS
================
Example for 10,000 bronze records:

Layer    | Records | Quarantined | Pass Rate
---------|---------|-------------|----------
Bronze   | 10,000  | 0           | 100%
Silver   | 9,600   | 400         | 96%
Gold     | 9,450   | 150         | 98.4%

Total Bronze to Gold: 94.5% (within 95% SLA)

QUARANTINE RESOLUTION WORKFLOW
==============================
1. Data Steward reviews quarantine_student_enrollments
2. For each record:
   - Check validation_errors column
   - Investigate root cause
   - Options:
     a) Fix at source and reprocess
     b) Create manual correction
     c) Approve exception if justified
     d) Reject if truly invalid
3. Document decision in ticketing system
4. Update source system to prevent recurrence

HESA REPORTING READINESS
=========================
Gold layer is ready for HESA submission when:
✓ Pass rate >= 98%
✓ No duplicate student-course combinations
✓ All fee status codes valid (H, O, I)
✓ All mode of study codes valid (FT, PT, SW)
✓ Home fee students have GB country code
✓ Tuition fees within regulatory caps
✓ Data refreshed within 24 hours
"""
