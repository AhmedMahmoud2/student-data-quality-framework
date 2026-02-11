# Data Quality Dimensions

Understanding the Six Dimensions of Data Quality

---

## Overview

Data quality is measured across six key dimensions. This framework implements validation checks for each dimension throughout the Bronze → Silver → Gold pipeline.

---

## The Six Quality Dimensions

### 1. Accuracy 📊

**Definition:** Data correctly represents the real-world entity or event it describes.

**Why It Matters:**
- Incorrect data leads to wrong business decisions
- Regulatory compliance requires accurate data
- Analytics and ML models fail with inaccurate data

**Examples in Student Data:**
- Student age matches date of birth
- Tuition fee matches course type
- Enrollment date is a valid date
- Country code matches nationality

**Validation Rules:**
```python
# Age should match date of birth
"valid_age": "age = YEAR(CURRENT_DATE()) - YEAR(date_of_birth)"

# Tuition fee in valid range
"valid_tuition_fee": "tuition_fee BETWEEN 0 AND 50000"

# Dates are valid calendar dates
"valid_enrollment_date": "enrollment_date <= CURRENT_DATE()"
```

**Layer:** Primarily validated at Silver layer

---

### 2. Completeness ✅

**Definition:** All required data is present; no essential fields are missing.

**Why It Matters:**
- Missing data prevents processing
- Incomplete records can't be reported to HESA
- Gaps in data lead to biased analysis

**Examples in Student Data:**
- Student ID is always present
- Email address is populated
- Required HESA fields are not null
- Course enrollment date exists

**Validation Rules:**
```python
# Required fields must be present
"required_fields": """
    student_id IS NOT NULL 
    AND email IS NOT NULL 
    AND course_code IS NOT NULL
    AND enrollment_date IS NOT NULL
"""

# HESA required fields
"hesa_required_fields": """
    fee_status IS NOT NULL
    AND mode_of_study IS NOT NULL
"""
```

**Layer:** Validated at both Silver and Gold layers

**Completeness Levels:**
- **Bronze:** 100% (all source data captured)
- **Silver:** Required fields must be present
- **Gold:** All business-critical fields complete

---

### 3. Consistency 🔄

**Definition:** Data is uniform across systems and doesn't contradict itself.

**Why It Matters:**
- Inconsistent data causes integration failures
- Business rules depend on data relationships
- Cross-system reporting requires consistency

**Examples in Student Data:**
- If fee_status = "H" (Home), country_code must be "GB"
- Enrollment date must be before graduation date
- Same student ID has consistent personal details
- Course level matches tuition fee range

**Validation Rules:**
```python
# Home fee students must be from GB
"home_fee_consistency": """
    CASE 
        WHEN fee_status = 'H' THEN country_code = 'GB'
        ELSE TRUE
    END
"""

# Enrollment before graduation
"date_consistency": """
    graduation_date IS NULL 
    OR enrollment_date < graduation_date
"""

# UG fees consistent with course type
"fee_course_consistency": """
    CASE 
        WHEN course_code LIKE 'UG%' THEN tuition_fee <= 9250
        ELSE TRUE
    END
"""
```

**Layer:** Primarily validated at Gold layer

---

### 4. Timeliness ⏰

**Definition:** Data is current, available when needed, and processed within required timeframes.

**Why It Matters:**
- Stale data leads to outdated decisions
- Reporting deadlines require timely data
- Real-time analytics needs fresh data

**Examples in Student Data:**
- Enrollment data updated daily
- Changes reflected within 24 hours
- Current semester data available
- Historical data within retention period

**Validation Rules:**
```python
# Data must be recent (last 24 months)
"timely_enrollment": """
    enrollment_date >= ADD_MONTHS(CURRENT_DATE(), -24)
"""

# Freshly ingested (within 24 hours)
"fresh_data": """
    ingestion_timestamp >= CURRENT_DATE() - INTERVAL 1 DAY
"""

# Not future-dated
"not_future_dated": """
    enrollment_date <= CURRENT_DATE()
"""
```

**Layer:** Validated at Gold layer

**Timeliness Metrics:**
- **Data Age:** How old is the data?
- **Update Frequency:** How often is it refreshed?
- **Latency:** Time from source to gold layer

---

### 5. Validity 🎯

**Definition:** Data conforms to defined formats, types, and business rules.

**Why It Matters:**
- Invalid formats break downstream processing
- External systems expect specific formats
- HESA submission requires valid codes

**Examples in Student Data:**
- Student ID: 8-digit numeric format
- Email: Standard email pattern
- Course code: 4 letters + 4 digits
- Fee status: One of {H, O, I}
- Mode of study: One of {FT, PT, SW}

**Validation Rules:**
```python
# Student ID format: 8 digits
"valid_student_id_format": "student_id RLIKE '^[0-9]{8}$'"

# Email format
"valid_email": """
    email RLIKE '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,}$'
"""

# Course code format
"valid_course_code": "course_code RLIKE '^[A-Z]{4}[0-9]{4}$'"

# Fee status domain
"valid_fee_status": "fee_status IN ('H', 'O', 'I')"

# Mode of study domain
"valid_mode_of_study": "mode_of_study IN ('FT', 'PT', 'SW')"
```

**Layer:** Primarily validated at Silver layer

**Validity Types:**
- **Format Validity:** Matches expected pattern
- **Type Validity:** Correct data type
- **Range Validity:** Within acceptable bounds
- **Domain Validity:** One of allowed values

---

### 6. Uniqueness 🔑

**Definition:** No unintended duplicates; each record is distinct where it should be.

**Why It Matters:**
- Duplicates inflate counts and metrics
- Violates primary key constraints
- Creates confusion in reporting

**Examples in Student Data:**
- One record per student-course enrollment
- Student ID is unique within cohort
- No duplicate email addresses
- Course codes are unique identifiers

**Validation Rules:**
```python
# Primary key uniqueness
"unique_enrollment": """
    (student_id, course_code) is unique
"""

# Implementation via aggregation
@dp.view
@dp.expect_or_fail("unique_pk", "duplicate_count = 1")
def validate_uniqueness():
    return (
        spark.read.table("gold_enrollments")
            .groupBy("student_id", "course_code")
            .agg(count("*").alias("duplicate_count"))
    )
```

**Layer:** Validated at Gold layer

**Uniqueness Checks:**
- **Primary Key:** Must be unique
- **Business Key:** Should be unique
- **Natural Key:** Often unique
- **Surrogate Key:** Always unique

---

## Quality Dimension Mapping by Layer

| Dimension | Bronze | Silver | Gold |
|-----------|--------|--------|------|
| **Accuracy** | - | ✓✓ | ✓ |
| **Completeness** | ✓ | ✓✓ | ✓✓ |
| **Consistency** | - | ✓ | ✓✓✓ |
| **Timeliness** | ✓ | ✓ | ✓✓ |
| **Validity** | ✓✓ | ✓✓✓ | ✓ |
| **Uniqueness** | - | - | ✓✓✓ |

✓ = Basic checks  
✓✓ = Moderate checks  
✓✓✓ = Comprehensive checks

---

## Measuring Quality Dimensions

### Accuracy Score
```sql
SELECT 
    COUNT(CASE WHEN age = YEAR(CURRENT_DATE()) - YEAR(date_of_birth) THEN 1 END) * 100.0 
    / COUNT(*) as accuracy_pct
FROM student_data.silver.enrollments;
```

### Completeness Score
```sql
SELECT 
    COUNT(CASE WHEN student_id IS NOT NULL AND email IS NOT NULL THEN 1 END) * 100.0
    / COUNT(*) as completeness_pct
FROM student_data.silver.enrollments;
```

### Consistency Score
```sql
SELECT 
    COUNT(CASE WHEN NOT (fee_status = 'H' AND country_code != 'GB') THEN 1 END) * 100.0
    / COUNT(*) as consistency_pct
FROM student_data.gold.enrollments;
```

### Timeliness Score
```sql
SELECT 
    COUNT(CASE WHEN ingestion_timestamp >= CURRENT_DATE() - INTERVAL 1 DAY THEN 1 END) * 100.0
    / COUNT(*) as timeliness_pct
FROM student_data.bronze.enrollments;
```

### Validity Score
```sql
SELECT 
    COUNT(CASE WHEN student_id RLIKE '^[0-9]{8}$' THEN 1 END) * 100.0
    / COUNT(*) as validity_pct
FROM student_data.silver.enrollments;
```

### Uniqueness Score
```sql
WITH duplicates AS (
    SELECT student_id, course_code, COUNT(*) as cnt
    FROM student_data.gold.enrollments
    GROUP BY student_id, course_code
)
SELECT 
    (1 - COUNT(CASE WHEN cnt > 1 THEN 1 END) * 1.0 / COUNT(*)) * 100 as uniqueness_pct
FROM duplicates;
```

---

## Composite Quality Score

Calculate an overall quality score:

```sql
WITH quality_metrics AS (
    SELECT 
        -- Accuracy
        COUNT(CASE WHEN age BETWEEN 16 AND 100 THEN 1 END) * 100.0 / COUNT(*) as accuracy,
        
        -- Completeness
        COUNT(CASE WHEN student_id IS NOT NULL AND email IS NOT NULL THEN 1 END) * 100.0 
        / COUNT(*) as completeness,
        
        -- Validity
        COUNT(CASE WHEN fee_status IN ('H','O','I') THEN 1 END) * 100.0 / COUNT(*) as validity
        
    FROM student_data.gold.enrollments
)
SELECT 
    ROUND((accuracy + completeness + validity) / 3, 2) as composite_quality_score
FROM quality_metrics;
```

---

## Quality Improvement Strategies

### For Low Accuracy
1. Implement data validation at source
2. Add cross-reference checks
3. Establish master data management
4. Implement data cleansing rules

### For Low Completeness
1. Make fields required in source system
2. Add default values where appropriate
3. Implement mandatory field checking
4. Train data entry staff

### For Low Consistency
1. Establish referential integrity
2. Implement business rule validation
3. Create data dictionaries
4. Standardize across systems

### For Low Timeliness
1. Increase refresh frequency
2. Implement real-time streaming
3. Automate data pipelines
4. Reduce processing latency

### For Low Validity
1. Enforce data types at source
2. Implement dropdown lists
3. Add format validation
4. Provide data entry guides

### For Low Uniqueness
1. Implement unique constraints
2. Add deduplication logic
3. Create unique identifiers
4. Merge duplicate records

---

## Best Practices

1. **Measure All Dimensions**: Don't focus on just one
2. **Set Realistic Targets**: Not everything needs 100%
3. **Track Trends**: Monitor over time
4. **Prioritize Business Impact**: Focus on critical dimensions
5. **Automate Monitoring**: Don't rely on manual checks
6. **Document Standards**: Define what "quality" means
7. **Continuous Improvement**: Quality is a journey

---

**Author**: Ahmed | DataMindAI  
**Last Updated**: January 2026
