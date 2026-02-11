# Troubleshooting Guide

Common issues and solutions for the Student Data Quality Framework.

---

## Table of Contents

1. [Pipeline Issues](#pipeline-issues)
2. [Data Quality Issues](#data-quality-issues)
3. [Performance Issues](#performance-issues)
4. [Configuration Issues](#configuration-issues)
5. [Deployment Issues](#deployment-issues)

---

## Pipeline Issues

### Issue: Pipeline Fails at Bronze Layer

**Symptoms:**
- Pipeline stops during bronze ingestion
- Error: "Failed to read from source"

**Possible Causes:**
1. Source path not accessible
2. Cloud storage permissions incorrect
3. Mount point not configured

**Solutions:**

```python
# Verify source path exists
dbutils.fs.ls("/mnt/student-data/raw/enrollments/")

# Check mount point
dbutils.fs.mounts()

# Test read permissions
spark.read.json("/mnt/student-data/raw/enrollments/").count()
```

**Fix:**
```python
# Remount storage if needed
dbutils.fs.mount(
  source = "s3a://your-bucket/student-data/",
  mount_point = "/mnt/student-data",
  extra_configs = {"key": "value"}
)
```

---

### Issue: Pipeline Fails at Silver Layer

**Symptoms:**
- Bronze layer successful
- Silver layer shows DROP action failures
- High number of dropped records

**Possible Causes:**
1. Invalid data formats in source
2. Structural validation too strict
3. Schema mismatch

**Solutions:**

Check silver_quality_issues view:
```sql
SELECT 
    issue_type,
    COUNT(*) as count
FROM silver_quality_issues
GROUP BY issue_type
ORDER BY count DESC;
```

Review top issues:
```sql
SELECT * FROM silver_quality_issues
LIMIT 100;
```

**Fix:**

Adjust validation rules in `src/utils/quality_rules.py`:
```python
# Example: Relax email validation
"valid_email": "email IS NOT NULL"  # Less strict
```

---

### Issue: Pipeline Fails at Gold Layer

**Symptoms:**
- expect_or_fail validation triggers
- Pipeline stops completely

**Possible Causes:**
1. Primary key duplicates
2. Row count reconciliation failure
3. Business rule violations exceed threshold

**Solutions:**

Check for duplicate primary keys:
```sql
SELECT 
    student_id,
    course_code,
    COUNT(*) as duplicates
FROM student_data.silver.enrollments
GROUP BY student_id, course_code
HAVING COUNT(*) > 1;
```

Check row counts:
```sql
SELECT * FROM gold_row_count_validation;
```

**Fix:**

Deduplicate before gold layer:
```python
# In silver layer transformation
.dropDuplicates(["student_id", "course_code"])
```

---

## Data Quality Issues

### Issue: High Quarantine Rate

**Symptoms:**
- > 5% of records in quarantine
- Business validations failing

**Diagnostic Query:**
```sql
SELECT 
    validation_errors,
    COUNT(*) as count
FROM student_data.quarantine.enrollments
GROUP BY validation_errors
ORDER BY count DESC;
```

**Common Issues and Fixes:**

#### 1. Home Fee Status but Non-GB Country
```sql
-- Find affected records
SELECT * FROM student_data.quarantine.enrollments
WHERE validation_errors LIKE '%Home fee status but not GB country%';
```

**Fix:**
- Contact source system to correct fee_status
- Or create business exception if justified

#### 2. Tuition Fee Exceeds Cap
```sql
-- Find fee violations
SELECT * FROM student_data.quarantine.enrollments
WHERE validation_errors LIKE '%fee exceeds cap%';
```

**Fix:**
- Verify if fees are actually correct
- Update fee caps in config if regulations changed
- Create exceptions for special programs

---

### Issue: Low Pass Rate (< 95%)

**Symptoms:**
- Bronze → Silver pass rate below SLA
- Silver → Gold pass rate below SLA

**Diagnostic:**
```sql
-- Check pass rates
WITH counts AS (
    SELECT 
        (SELECT COUNT(*) FROM student_data.bronze.enrollments) as bronze,
        (SELECT COUNT(*) FROM student_data.silver.enrollments) as silver,
        (SELECT COUNT(*) FROM student_data.gold.enrollments) as gold
)
SELECT 
    ROUND(silver * 100.0 / bronze, 2) as bronze_to_silver_pct,
    ROUND(gold * 100.0 / silver, 2) as silver_to_gold_pct,
    ROUND(gold * 100.0 / bronze, 2) as overall_pct
FROM counts;
```

**Root Cause Analysis:**

1. Check expectation failures:
```sql
SELECT 
    dataset_name,
    expectation_name,
    SUM(failed_records) as failures
FROM event_log
WHERE event_type = 'flow_progress'
GROUP BY dataset_name, expectation_name
ORDER BY failures DESC;
```

2. Identify most common issues:
```sql
SELECT * FROM silver_quality_issues
LIMIT 1000;
```

**Fix:**

If systemic issue in source data:
1. Contact source system owner
2. Document issue
3. Create temporary workaround if needed
4. Track in issue tracker

---

## Performance Issues

### Issue: Slow Pipeline Execution

**Symptoms:**
- Pipeline takes hours to complete
- Spark UI shows long task durations

**Solutions:**

1. Check partition count:
```python
# Increase shuffle partitions
spark.conf.set("spark.sql.shuffle.partitions", 400)
```

2. Enable auto-optimization:
```sql
ALTER TABLE student_data.gold.enrollments
SET TBLPROPERTIES (
  'delta.autoOptimize.optimizeWrite' = 'true',
  'delta.autoOptimize.autoCompact' = 'true'
);
```

3. Add Z-ordering:
```sql
OPTIMIZE student_data.gold.enrollments
ZORDER BY (student_id, enrollment_date);
```

---

### Issue: Out of Memory Errors

**Symptoms:**
- "OutOfMemoryError: Java heap space"
- Tasks failing with OOM

**Solutions:**

1. Increase executor memory:
```python
# In cluster config
spark.executor.memory = 16g
spark.driver.memory = 8g
```

2. Enable disk spill:
```python
spark.conf.set("spark.memory.offHeap.enabled", "true")
spark.conf.set("spark.memory.offHeap.size", "10g")
```

3. Process in smaller batches:
```python
# Use trigger.once instead of continuous
.trigger(once=True)
```

---

## Configuration Issues

### Issue: Unity Catalog Not Found

**Symptoms:**
- "Catalog 'student_data' not found"

**Fix:**
```sql
-- Create catalog
CREATE CATALOG IF NOT EXISTS student_data;

-- Grant permissions
GRANT USE CATALOG ON CATALOG student_data TO `your-group`;
GRANT CREATE SCHEMA ON CATALOG student_data TO `your-group`;
```

---

### Issue: Mount Point Errors

**Symptoms:**
- "Path does not exist: /mnt/student-data/"

**Fix:**
```python
# List existing mounts
display(dbutils.fs.mounts())

# Create mount if missing
dbutils.fs.mount(
  source = "s3a://your-bucket/",
  mount_point = "/mnt/student-data"
)
```

---

## Deployment Issues

### Issue: Delta Live Tables Pipeline Not Found

**Symptoms:**
- "Pipeline does not exist"

**Fix:**

Create pipeline via UI or:
```bash
databricks pipelines create --settings pipeline_config.json
```

---

### Issue: Notebook Not Found

**Symptoms:**
- "Cannot find notebook at path"

**Fix:**

Verify notebook path:
```bash
databricks workspace list /Workspace/student-data-quality/
```

Import if missing:
```bash
databricks workspace import_dir . /Workspace/student-data-quality/
```

---

## Getting Help

If you encounter issues not covered here:

1. **Check Logs:**
   - Pipeline event log
   - Spark UI
   - Driver logs

2. **Search Issues:**
   - [GitHub Issues](https://github.com/yourusername/student-data-quality-framework/issues)

3. **Create Issue:**
   - Provide error message
   - Share relevant code
   - Include environment details

4. **Contact Support:**
   - Email: support@datamindai.com
   - LinkedIn: [@ahmed](https://linkedin.com/in/yourprofile)

---

**Author**: Ahmed | DataMindAI  
**Last Updated**: January 2026
