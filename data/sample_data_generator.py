"""
Sample Student Data Generator
==============================
Generate realistic synthetic student enrollment data for testing and demonstration.

This script creates sample data with:
- Realistic UK university student information
- HESA-compliant codes and formats
- Mix of valid and invalid records for quality testing
- Configurable data quality issues

Author: Ahmed | DataMindAI
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, expr, lit, when, rand, floor, 
    date_add, current_date, concat, lpad
)
from pyspark.sql.types import *
import random
from datetime import datetime, timedelta


class StudentDataGenerator:
    """Generate synthetic student enrollment data."""
    
    # Reference data for realistic generation
    FIRST_NAMES = [
        "James", "Emma", "Oliver", "Sophia", "William", "Isabella",
        "Mohammed", "Amelia", "Muhammad", "Mia", "Noah", "Ava",
        "Jack", "Charlotte", "Harry", "Emily", "George", "Lily"
    ]
    
    LAST_NAMES = [
        "Smith", "Jones", "Williams", "Brown", "Taylor", "Davies",
        "Wilson", "Evans", "Thomas", "Johnson", "Roberts", "Walker",
        "Khan", "Ahmed", "Ali", "Patel", "Singh", "Chen", "Wang"
    ]
    
    COURSE_CODES = [
        "COMP1001", "MATH2001", "ENGL1001", "BIOL2001", "CHEM1001",
        "PHYS2001", "HIST1001", "PSYC2001", "ECON1001", "BUSI2001",
        "NURS1001", "MEDI3001", "LAWS1001", "ARTS2001", "ENGR3001"
    ]
    
    COURSE_NAMES = {
        "COMP1001": "Computer Science BSc",
        "MATH2001": "Mathematics BSc",
        "ENGL1001": "English Literature BA",
        "BIOL2001": "Biological Sciences BSc",
        "CHEM1001": "Chemistry BSc",
        "PHYS2001": "Physics BSc",
        "HIST1001": "History BA",
        "PSYC2001": "Psychology BSc",
        "ECON1001": "Economics BSc",
        "BUSI2001": "Business Management BSc",
        "NURS1001": "Nursing BSc",
        "MEDI3001": "Medicine MBBS",
        "LAWS1001": "Law LLB",
        "ARTS2001": "Fine Arts BA",
        "ENGR3001": "Engineering MEng"
    }
    
    COUNTRIES = ["GB", "US", "CN", "IN", "NG", "PK", "BD", "DE", "FR", "IT"]
    
    NATIONALITIES = {
        "GB": "British",
        "US": "American",
        "CN": "Chinese",
        "IN": "Indian",
        "NG": "Nigerian",
        "PK": "Pakistani",
        "BD": "Bangladeshi",
        "DE": "German",
        "FR": "French",
        "IT": "Italian"
    }
    
    def __init__(self, spark: SparkSession):
        """Initialize generator with Spark session."""
        self.spark = spark
    
    def generate_base_data(self, num_records: int = 10000) -> "DataFrame":
        """
        Generate base student enrollment data.
        
        Args:
            num_records: Number of records to generate
            
        Returns:
            DataFrame with synthetic student data
        """
        
        # Create base sequence
        df = self.spark.range(0, num_records)
        
        # Generate student data
        df = (
            df
            # Student ID (8 digits)
            .withColumn("student_id", 
                       lpad((10000000 + col("id")).cast("string"), 8, "0"))
            
            # Personal information
            .withColumn("first_name", 
                       expr(f"element_at(array{tuple(self.FIRST_NAMES)}, " +
                            f"cast(rand() * {len(self.FIRST_NAMES)} as int) + 1)"))
            .withColumn("last_name",
                       expr(f"element_at(array{tuple(self.LAST_NAMES)}, " +
                            f"cast(rand() * {len(self.LAST_NAMES)} as int) + 1)"))
            .withColumn("email",
                       concat(col("first_name"), lit("."), col("last_name"), 
                             lit("@university.ac.uk")))
            
            # Age (16-40, with most 18-25)
            .withColumn("age", 
                       (floor(rand() * 25) + 16).cast("int"))
            
            # Date of birth (calculated from age)
            .withColumn("date_of_birth",
                       date_add(current_date(), -col("age") * 365))
            
            # Course information
            .withColumn("course_code",
                       expr(f"element_at(array{tuple(self.COURSE_CODES)}, " +
                            f"cast(rand() * {len(self.COURSE_CODES)} as int) + 1)"))
            
            # Enrollment date (last 2 years)
            .withColumn("enrollment_date",
                       date_add(current_date(), -(floor(rand() * 730)).cast("int")))
            
            # Expected completion (3-4 years after enrollment)
            .withColumn("expected_completion_date",
                       date_add(col("enrollment_date"), 
                               (1095 + floor(rand() * 365)).cast("int")))
            
            # Graduation date (null for current students, set for ~30%)
            .withColumn("graduation_date",
                       when(rand() < 0.3, 
                           date_add(col("expected_completion_date"), 
                                   (floor(rand() * 180) - 90).cast("int")))
                       .otherwise(None))
            
            # Country code
            .withColumn("country_code",
                       expr(f"element_at(array{tuple(self.COUNTRIES)}, " +
                            f"cast(rand() * {len(self.COUNTRIES)} as int) + 1)"))
            
            # Fee status (Home=60%, Overseas=35%, Islands=5%)
            .withColumn("fee_status",
                       when(rand() < 0.60, "H")
                       .when(rand() < 0.95, "O")
                       .otherwise("I"))
            
            # Mode of study (Full-time=80%, Part-time=15%, Sandwich=5%)
            .withColumn("mode_of_study",
                       when(rand() < 0.80, "FT")
                       .when(rand() < 0.95, "PT")
                       .otherwise("SW"))
            
            # Tuition fee (based on fee status and course type)
            .withColumn("tuition_fee",
                       when(col("fee_status") == "H", 9250.00)  # UK home students
                       .when(col("course_code").startswith("MEDI"), 38000.00)  # International medicine
                       .when(col("course_code").startswith("UG"), 
                            (15000 + floor(rand() * 10000)).cast("decimal(10,2)"))
                       .otherwise((18000 + floor(rand() * 15000)).cast("decimal(10,2)")))
        )
        
        # Add course names using UDF
        course_name_expr = " ".join([
            f"WHEN course_code = '{code}' THEN '{name}'"
            for code, name in self.COURSE_NAMES.items()
        ])
        df = df.withColumn("course_name",
                          expr(f"CASE {course_name_expr} ELSE 'Unknown' END"))
        
        # Add nationality based on country code
        nationality_expr = " ".join([
            f"WHEN country_code = '{code}' THEN '{nat}'"
            for code, nat in self.NATIONALITIES.items()
        ])
        df = df.withColumn("nationality",
                          expr(f"CASE {nationality_expr} ELSE 'Other' END"))
        
        return df.drop("id")
    
    def inject_quality_issues(self, df: "DataFrame", 
                             issue_rate: float = 0.05) -> "DataFrame":
        """
        Inject deliberate quality issues for testing validation.
        
        Args:
            df: Clean DataFrame
            issue_rate: Percentage of records to corrupt (0.0-1.0)
            
        Returns:
            DataFrame with quality issues
        """
        
        # Random marker for which records to corrupt
        df = df.withColumn("_corrupt_marker", rand())
        
        # Inject various issues
        df = (
            df
            # Issue 1: Invalid student ID format (remove leading zeros)
            .withColumn("student_id",
                       when(col("_corrupt_marker") < issue_rate * 0.2,
                           col("student_id").cast("int").cast("string"))
                       .otherwise(col("student_id")))
            
            # Issue 2: Invalid email format (remove @ symbol)
            .withColumn("email",
                       when((col("_corrupt_marker") >= issue_rate * 0.2) & 
                           (col("_corrupt_marker") < issue_rate * 0.4),
                           expr("replace(email, '@', '_at_')"))
                       .otherwise(col("email")))
            
            # Issue 3: Invalid course code format (lowercase)
            .withColumn("course_code",
                       when((col("_corrupt_marker") >= issue_rate * 0.4) & 
                           (col("_corrupt_marker") < issue_rate * 0.6),
                           expr("lower(course_code)"))
                       .otherwise(col("course_code")))
            
            # Issue 4: Invalid fee status (use full words)
            .withColumn("fee_status",
                       when((col("_corrupt_marker") >= issue_rate * 0.6) & 
                           (col("_corrupt_marker") < issue_rate * 0.7),
                           when(col("fee_status") == "H", "HOME")
                           .when(col("fee_status") == "O", "OVERSEAS")
                           .otherwise("ISLANDS"))
                       .otherwise(col("fee_status")))
            
            # Issue 5: Home fee status but non-GB country (business rule violation)
            .withColumn("fee_status",
                       when((col("_corrupt_marker") >= issue_rate * 0.7) & 
                           (col("_corrupt_marker") < issue_rate * 0.8) &
                           (col("country_code") != "GB"),
                           "H")
                       .otherwise(col("fee_status")))
            
            # Issue 6: Invalid age (< 16 or > 100)
            .withColumn("age",
                       when((col("_corrupt_marker") >= issue_rate * 0.8) & 
                           (col("_corrupt_marker") < issue_rate * 0.9),
                           (floor(rand() * 50) + 101).cast("int"))
                       .otherwise(col("age")))
            
            # Issue 7: Future enrollment date
            .withColumn("enrollment_date",
                       when(col("_corrupt_marker") >= issue_rate * 0.9,
                           date_add(current_date(), (floor(rand() * 365) + 1).cast("int")))
                       .otherwise(col("enrollment_date")))
        )
        
        return df.drop("_corrupt_marker")
    
    def save_to_json(self, df: "DataFrame", path: str):
        """Save DataFrame to JSON format."""
        df.write.mode("overwrite").json(path)
        print(f"✅ Saved {df.count()} records to {path}")
    
    def save_to_delta(self, df: "DataFrame", table_name: str):
        """Save DataFrame to Delta table."""
        df.write.mode("overwrite").saveAsTable(table_name)
        print(f"✅ Saved {df.count()} records to table {table_name}")


def generate_sample_data(num_records: int = 10000, 
                        issue_rate: float = 0.05,
                        output_path: str = "/mnt/student-data/raw/enrollments/"):
    """
    Main function to generate sample student data.
    
    Args:
        num_records: Number of student records to generate
        issue_rate: Percentage of records with quality issues (0.0-1.0)
        output_path: Where to save the generated data
    """
    
    spark = SparkSession.builder.getOrCreate()
    generator = StudentDataGenerator(spark)
    
    print(f"🎓 Generating {num_records} student enrollment records...")
    print(f"📊 Quality issue rate: {issue_rate*100}%")
    
    # Generate base data
    df = generator.generate_base_data(num_records)
    print(f"✅ Generated base data: {df.count()} records")
    
    # Inject quality issues
    df_with_issues = generator.inject_quality_issues(df, issue_rate)
    print(f"⚠️  Injected quality issues into ~{int(num_records * issue_rate)} records")
    
    # Show sample
    print("\n📋 Sample of generated data:")
    df_with_issues.select(
        "student_id", "first_name", "last_name", "email", 
        "course_code", "enrollment_date", "fee_status", 
        "mode_of_study", "tuition_fee"
    ).show(10, truncate=False)
    
    # Save to JSON
    generator.save_to_json(df_with_issues, output_path)
    
    # Also save to Delta for direct testing
    generator.save_to_delta(df_with_issues, "raw_student_enrollments")
    
    print("\n✨ Data generation complete!")
    print(f"📂 Output location: {output_path}")
    print(f"📊 Total records: {num_records}")
    print(f"✅ Clean records: ~{int(num_records * (1 - issue_rate))}")
    print(f"⚠️  Records with issues: ~{int(num_records * issue_rate)}")
    print("\n🚀 Ready to run the data quality pipeline!")


# Run if executed directly
if __name__ == "__main__":
    # Generate 10,000 records with 5% quality issues
    generate_sample_data(
        num_records=10000,
        issue_rate=0.05,
        output_path="/mnt/student-data/raw/enrollments/"
    )
