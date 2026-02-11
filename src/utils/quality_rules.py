"""
Quality Rules Module
====================
Centralized quality rules for student data validation across Bronze, Silver, and Gold layers.

This module provides reusable quality rules that can be applied consistently across
multiple datasets and pipelines.

Author: Ahmed | DataMindAI
"""

from typing import Dict, List


class TechnicalValidationRules:
    """
    Gate 1: Technical Validation Rules (Source → Bronze)
    
    Purpose: Ensure data is technically ingestible
    Focus: File readability, parsing, basic ingestion
    Action: WARN (keep all records for investigation)
    Quality Dimensions: Validity (format)
    """
    
    @staticmethod
    def get_rules() -> Dict[str, str]:
        """
        Returns technical validation rules for bronze layer ingestion.
        
        Returns:
            Dict[str, str]: Dictionary of rule_name: rule_constraint
        """
        return {
            "file_readable": "source_file IS NOT NULL",
            "has_payload": "LENGTH(raw_data) > 0",
            "valid_json": "TRY_PARSE_JSON(raw_data) IS NOT NULL",
            "has_ingestion_timestamp": "ingestion_timestamp IS NOT NULL",
            "non_empty_record": "raw_data IS NOT NULL"
        }


class StructuralValidationRules:
    """
    Gate 2: Structural Validation Rules (Bronze → Silver)
    
    Purpose: Ensure data structure conforms to schema and business rules
    Focus: Schema conformance, data types, required fields
    Action: DROP (remove invalid records)
    Quality Dimensions: Validity, Completeness, Accuracy
    """
    
    @staticmethod
    def get_student_id_rules() -> Dict[str, str]:
        """Student ID format validation rules."""
        return {
            "valid_student_id_format": "student_id RLIKE '^[0-9]{8}$'",
            "student_id_not_null": "student_id IS NOT NULL"
        }
    
    @staticmethod
    def get_personal_info_rules() -> Dict[str, str]:
        """Personal information validation rules."""
        return {
            "valid_email": "email RLIKE '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,}$'",
            "first_name_not_null": "first_name IS NOT NULL",
            "last_name_not_null": "last_name IS NOT NULL",
            "valid_age": "age BETWEEN 16 AND 100"
        }
    
    @staticmethod
    def get_enrollment_rules() -> Dict[str, str]:
        """Enrollment data validation rules."""
        return {
            "course_code_format": "course_code RLIKE '^[A-Z]{4}[0-9]{4}$'",
            "valid_enrollment_date": """
                enrollment_date IS NOT NULL 
                AND enrollment_date >= '2010-01-01'
                AND enrollment_date <= CURRENT_DATE()
            """,
            "valid_fee_status": "fee_status IN ('H', 'O', 'I')",  # Home, Overseas, Islands
            "valid_mode_of_study": "mode_of_study IN ('FT', 'PT', 'SW')",  # Full-time, Part-time, Sandwich
            "valid_tuition_fee": "tuition_fee >= 0 AND tuition_fee <= 50000"
        }
    
    @staticmethod
    def get_rules() -> Dict[str, str]:
        """
        Returns all structural validation rules combined.
        
        Returns:
            Dict[str, str]: Dictionary of all structural validation rules
        """
        rules = {}
        rules.update(StructuralValidationRules.get_student_id_rules())
        rules.update(StructuralValidationRules.get_personal_info_rules())
        rules.update(StructuralValidationRules.get_enrollment_rules())
        return rules


class BusinessValidationRules:
    """
    Gate 3: Business Validation Rules (Silver → Gold)
    
    Purpose: Ensure data meets business KPI and analytical requirements
    Focus: Cross-field logic, business rules, regulatory compliance
    Action: FAIL or QUARANTINE (unacceptable for business use)
    Quality Dimensions: Consistency, Timeliness, Uniqueness
    """
    
    @staticmethod
    def get_hesa_compliance_rules() -> Dict[str, str]:
        """HESA (Higher Education Statistics Agency) compliance rules for UK universities."""
        return {
            "hesa_valid_fee_status": "fee_status IN ('H', 'O', 'I')",
            "hesa_valid_study_mode": "mode_of_study IN ('FT', 'PT', 'SW')",
            "hesa_uk_home_fee_logic": """
                CASE 
                    WHEN fee_status = 'H' THEN country_code = 'GB'
                    ELSE TRUE
                END
            """
        }
    
    @staticmethod
    def get_business_logic_rules() -> Dict[str, str]:
        """Business logic validation rules."""
        return {
            "enrollment_before_graduation": """
                graduation_date IS NULL 
                OR enrollment_date < graduation_date
            """,
            "undergraduate_fee_cap": """
                CASE 
                    WHEN course_code LIKE 'UG%' THEN tuition_fee <= 9250
                    ELSE TRUE
                END
            """,
            "postgraduate_fee_cap": """
                CASE 
                    WHEN course_code LIKE 'PG%' THEN tuition_fee <= 35000
                    ELSE TRUE
                END
            """,
            "valid_course_duration": """
                expected_completion_date IS NULL
                OR expected_completion_date > enrollment_date
            """
        }
    
    @staticmethod
    def get_timeliness_rules() -> Dict[str, str]:
        """Data timeliness and freshness rules."""
        return {
            "recent_enrollment": """
                enrollment_date >= ADD_MONTHS(CURRENT_DATE(), -24)
            """,
            "fresh_data": """
                ingestion_timestamp >= CURRENT_DATE() - INTERVAL 1 DAY
            """
        }
    
    @staticmethod
    def get_rules() -> Dict[str, str]:
        """
        Returns all business validation rules combined.
        
        Returns:
            Dict[str, str]: Dictionary of all business validation rules
        """
        rules = {}
        rules.update(BusinessValidationRules.get_hesa_compliance_rules())
        rules.update(BusinessValidationRules.get_business_logic_rules())
        rules.update(BusinessValidationRules.get_timeliness_rules())
        return rules
    
    @staticmethod
    def get_quarantine_condition() -> str:
        """
        Returns the condition for quarantining records that fail business validation.
        
        Returns:
            str: SQL expression for quarantine condition
        """
        rules = BusinessValidationRules.get_rules()
        return "NOT({0})".format(" AND ".join(rules.values()))


class QualityMetricsQueries:
    """Helper class for quality metrics queries."""
    
    @staticmethod
    def get_pass_rate_query(dataset_name: str = None) -> str:
        """
        Query to get pass rate metrics from event log.
        
        Args:
            dataset_name: Optional filter for specific dataset
            
        Returns:
            str: SQL query for pass rate metrics
        """
        where_clause = f"WHERE dataset_name = '{dataset_name}'" if dataset_name else ""
        
        return f"""
            SELECT 
                dataset_name,
                expectation_name,
                SUM(passed_records) as total_passed,
                SUM(failed_records) as total_failed,
                ROUND(SUM(passed_records) * 100.0 / 
                      (SUM(passed_records) + SUM(failed_records)), 2) as pass_rate_pct,
                MAX(update_timestamp) as last_run,
                CASE 
                    WHEN ROUND(SUM(passed_records) * 100.0 / 
                         (SUM(passed_records) + SUM(failed_records)), 2) >= 98 
                    THEN 'EXCELLENT'
                    WHEN ROUND(SUM(passed_records) * 100.0 / 
                         (SUM(passed_records) + SUM(failed_records)), 2) >= 95 
                    THEN 'MEETS SLA'
                    ELSE 'BELOW SLA'
                END as quality_status
            FROM event_log
            WHERE event_type = 'flow_progress'
            {where_clause}
            GROUP BY dataset_name, expectation_name
            ORDER BY pass_rate_pct ASC
        """
    
    @staticmethod
    def get_row_count_reconciliation_query() -> str:
        """
        Query to reconcile row counts across layers.
        
        Returns:
            str: SQL query for row count reconciliation
        """
        return """
            SELECT 
                (SELECT COUNT(*) FROM bronze_student_enrollments) as bronze_count,
                (SELECT COUNT(*) FROM silver_student_enrollments) as silver_count,
                (SELECT COUNT(*) FROM gold_student_enrollments) as gold_count,
                (SELECT COUNT(*) FROM quarantine_student_enrollments) as quarantine_count,
                ROUND((1 - (
                    (SELECT COUNT(*) FROM gold_student_enrollments) * 1.0 / 
                    (SELECT COUNT(*) FROM bronze_student_enrollments)
                )) * 100, 2) as total_loss_pct
        """


# Example usage documentation
USAGE_EXAMPLE = """
Example Usage:
==============

1. Bronze Layer (Technical Validation):
---------------------------------------
from pyspark import pipelines as dp
from utils.quality_rules import TechnicalValidationRules

@dp.table(name="bronze_student_enrollments")
@dp.expect_all(TechnicalValidationRules.get_rules())
def bronze_layer():
    return spark.readStream.table("raw_student_data")


2. Silver Layer (Structural Validation):
---------------------------------------
from utils.quality_rules import StructuralValidationRules

@dp.table(name="silver_student_enrollments")
@dp.expect_all_or_drop(StructuralValidationRules.get_rules())
def silver_layer():
    return spark.read.table("bronze_student_enrollments")


3. Gold Layer (Business Validation with Quarantine):
---------------------------------------------------
from utils.quality_rules import BusinessValidationRules

business_rules = BusinessValidationRules.get_rules()
quarantine_condition = BusinessValidationRules.get_quarantine_condition()

@dp.table(temporary=True, partition_cols=["quality_passed"])
@dp.expect_all(business_rules)
def gold_staged():
    return (
        spark.read.table("silver_student_enrollments")
            .withColumn("quality_passed", ~expr(quarantine_condition))
    )

@dp.table(name="gold_student_enrollments")
def gold_layer():
    return spark.read.table("gold_staged").filter("quality_passed = true")


4. Quality Metrics:
------------------
from utils.quality_rules import QualityMetricsQueries

metrics_query = QualityMetricsQueries.get_pass_rate_query("silver_student_enrollments")
display(spark.sql(metrics_query))
"""

if __name__ == "__main__":
    print(USAGE_EXAMPLE)
