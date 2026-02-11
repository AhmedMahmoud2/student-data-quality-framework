# Implementation Guide

## Student Data Quality & Validation Framework

This guide provides step-by-step instructions for implementing the data quality framework in your Databricks environment.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Deployment](#deployment)
5. [Validation](#validation)
6. [Monitoring](#monitoring)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Databricks Environment
- **Databricks Runtime**: 13.3 LTS or higher
- **Cluster Configuration**: 
  - Mode: Single node or multi-node
  - Instance type: Minimum 8 GB RAM
  - Autoscaling: Recommended
- **Unity Catalog**: Enabled (recommended but optional)

### Permissions Required
- Create catalogs and schemas
- Create tables and views
- Read/write access to cloud storage
- Execute Delta Live Tables pipelines

### Cloud Storage
- S3 bucket (AWS) / ADLS Gen2 (Azure) / GCS bucket (GCP)
- Service principal with read/write permissions
- Mount point configured in Databricks

---

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/student-data-quality-framework.git
cd student-data-quality-framework
```

### Step 2: Upload to Databricks

#### Option A: Using Databricks CLI

```bash
# Install Databricks CLI if not already installed
pip install databricks-cli

# Configure authentication
databricks configure --token

# Upload the entire directory
databricks workspace import_dir \
  . \
  /Workspace/student-data-quality \
  --overwrite
```

#### Option B: Using Databricks UI

1. Open Databricks workspace
2. Navigate to **Workspace** → **Users** → your username
3. Right-click → **Import**
4. Select **Directory**
5. Choose the cloned repository folder

### Step 3: Create Environment

```sql
-- Create catalog (skip if using default catalog)
CREATE CATALOG IF NOT EXISTS student_data
COMMENT 'Student enrollment data with quality framework';

USE CATALOG student_data;

-- Create schemas
CREATE SCHEMA IF NOT EXISTS bronze
COMMENT 'Raw ingested data with technical validation';

CREATE SCHEMA IF NOT EXISTS silver
COMMENT 'Validated and cleansed data';

CREATE SCHEMA IF NOT EXISTS gold
COMMENT 'Business-ready data for analytics and reporting';

CREATE SCHEMA IF NOT EXISTS quarantine
COMMENT 'Records requiring manual review';
```

---

## Configuration

### Step 1: Update Storage Paths

Edit `config/quality_thresholds.yaml`:

```yaml
storage:
  source_path: "/mnt/student-data/raw/enrollments/"
  checkpoint_path: "/mnt/checkpoint/student-quality"
  
catalogs:
  catalog_name: "student_data"
  bronze_schema: "bronze"
  silver_schema: "silver"
  gold_schema: "gold"
  quarantine_schema: "quarantine"
```

### Step 2: Configure Quality Thresholds

Adjust SLA thresholds in `config/quality_thresholds.yaml`:

```yaml
quality_sla:
  bronze_pass_rate: 100    # All records ingested
  silver_pass_rate: 95     # 95% structurally valid
  gold_pass_rate: 98       # 98% business-ready
  max_data_loss_pct: 5     # Maximum 5% data loss bronze→gold

expectations:
  warn_threshold: 90       # Warn if below 90%
  fail_threshold: 80       # Fail pipeline if below 80%
```

### Step 3: Configure Data Source

Update storage mount point:

```python
# If using cloud storage
dbutils.fs.mount(
  source = "s3a://your-bucket/student-data/",  # Or wasbs:// or gs://
  mount_point = "/mnt/student-data",
  extra_configs = {
    "fs.s3a.access.key": dbutils.secrets.get("scope", "aws-access-key"),
    "fs.s3a.secret.key": dbutils.secrets.get("scope", "aws-secret-key")
  }
)
```

---

## Deployment

### Step 1: Generate Sample Data (Optional)

For testing purposes, generate sample data:

```python
%run /Workspace/student-data-quality/data/sample_data_generator

generate_sample_data(
    num_records=10000,
    issue_rate=0.05,
    output_path="/mnt/student-data/raw/enrollments/"
)
```

### Step 2: Create Delta Live Tables Pipeline

#### Option A: Using Databricks UI

1. Navigate to **Workflows** → **Delta Live Tables**
2. Click **Create Pipeline**
3. Configure:
   - **Pipeline Name**: `student-data-quality-pipeline`
   - **Product Edition**: Advanced
   - **Notebook Libraries**: 
     - `/Workspace/student-data-quality/src/bronze/ingest_student_data`
     - `/Workspace/student-data-quality/src/silver/validate_student_data`
     - `/Workspace/student-data-quality/src/gold/business_ready_data`
   - **Target**: `student_data`
   - **Storage Location**: `/mnt/checkpoint/student-quality`
   - **Cluster Mode**: Fixed size or Legacy
4. Click **Create**

#### Option B: Using JSON Configuration

Create `pipeline_config.json`:

```json
{
  "name": "student-data-quality-pipeline",
  "storage": "/mnt/checkpoint/student-quality",
  "target": "student_data",
  "libraries": [
    {
      "notebook": {
        "path": "/Workspace/student-data-quality/src/bronze/ingest_student_data"
      }
    },
    {
      "notebook": {
        "path": "/Workspace/student-data-quality/src/silver/validate_student_data"
      }
    },
    {
      "notebook": {
        "path": "/Workspace/student-data-quality/src/gold/business_ready_data"
      }
    }
  ],
  "clusters": [
    {
      "label": "default",
      "num_workers": 2
    }
  ],
  "development": true,
  "continuous": false,
  "channel": "PREVIEW"
}
```

Deploy using CLI:

```bash
databricks pipelines create --settings pipeline_config.json
```

### Step 3: Run the Pipeline

```bash
# Get pipeline ID
PIPELINE_ID=$(databricks pipelines list | grep student-data-quality | cut -d' ' -f1)

# Start pipeline
databricks pipelines start --pipeline-id $PIPELINE_ID
```

---

## Validation

### Step 1: Verify Data Flow

```sql
-- Check record counts
SELECT 
    'Bronze' as layer,
    COUNT(*) as records
FROM student_data.bronze.enrollments

UNION ALL

SELECT 
    'Silver' as layer,
    COUNT(*) as records
FROM student_data.silver.enrollments

UNION ALL

SELECT 
    'Gold' as layer,
    COUNT(*) as records
FROM student_data.gold.enrollments

UNION ALL

SELECT 
    'Quarantine' as layer,
    COUNT(*) as records
FROM student_data.quarantine.enrollments

ORDER BY 
    CASE layer 
        WHEN 'Bronze' THEN 1
        WHEN 'Silver' THEN 2
        WHEN 'Gold' THEN 3
        WHEN 'Quarantine' THEN 4
    END;
```

### Step 2: Check Quality Metrics

```sql
-- Pass rates by layer
WITH counts AS (
    SELECT 
        (SELECT COUNT(*) FROM student_data.bronze.enrollments) as bronze,
        (SELECT COUNT(*) FROM student_data.silver.enrollments) as silver,
        (SELECT COUNT(*) FROM student_data.gold.enrollments) as gold
)
SELECT 
    'Bronze → Silver' as transition,
    ROUND(silver * 100.0 / bronze, 2) as pass_rate_pct
FROM counts

UNION ALL

SELECT 
    'Silver → Gold' as transition,
    ROUND(gold * 100.0 / silver, 2) as pass_rate_pct
FROM counts;
```

### Step 3: Review Quarantined Records

```sql
SELECT 
    student_id,
    email,
    course_code,
    fee_status,
    country_code,
    tuition_fee,
    quality_check_timestamp
FROM student_data.quarantine.enrollments
ORDER BY quality_check_timestamp DESC
LIMIT 100;
```

---

## Monitoring

### Set Up Alerts

Create SQL alerts in Databricks:

#### Alert 1: Low Pass Rate

```sql
WITH pass_rate AS (
    SELECT 
        ROUND(
            (SELECT COUNT(*) FROM student_data.gold.enrollments) * 100.0 / 
            (SELECT COUNT(*) FROM student_data.bronze.enrollments), 
            2
        ) as rate
)
SELECT 
    rate,
    CASE 
        WHEN rate < 95 THEN 'CRITICAL: Pass rate below SLA'
        ELSE 'OK'
    END as status
FROM pass_rate
WHERE rate < 95;
```

#### Alert 2: High Quarantine Rate

```sql
WITH quarantine_rate AS (
    SELECT 
        ROUND(
            (SELECT COUNT(*) FROM student_data.quarantine.enrollments) * 100.0 / 
            (SELECT COUNT(*) FROM student_data.silver.enrollments), 
            2
        ) as rate
)
SELECT 
    rate,
    CASE 
        WHEN rate > 5 THEN 'WARNING: High quarantine rate'
        ELSE 'OK'
    END as status
FROM quarantine_rate
WHERE rate > 5;
```

### Create Quality Dashboard

```sql
-- Comprehensive quality dashboard
SELECT 
    'Bronze Records' as metric,
    COUNT(*) as value
FROM student_data.bronze.enrollments

UNION ALL

SELECT 
    'Silver Records' as metric,
    COUNT(*) as value
FROM student_data.silver.enrollments

UNION ALL

SELECT 
    'Gold Records' as metric,
    COUNT(*) as value
FROM student_data.gold.enrollments

UNION ALL

SELECT 
    'Quarantined Records' as metric,
    COUNT(*) as value
FROM student_data.quarantine.enrollments

UNION ALL

SELECT 
    'Bronze→Gold Pass Rate %' as metric,
    ROUND(
        (SELECT COUNT(*) FROM student_data.gold.enrollments) * 100.0 / 
        (SELECT COUNT(*) FROM student_data.bronze.enrollments), 
        2
    ) as value;
```

---

## Troubleshooting

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for common issues and solutions.

### Quick Fixes

**Issue**: Pipeline fails at silver layer
**Solution**: Check `silver_quality_issues` view for specific validation errors

**Issue**: High quarantine rate
**Solution**: Review business rules in `utils/quality_rules.py` - may need adjustment

**Issue**: No data in bronze layer
**Solution**: Verify source path and cloud storage permissions

---

## Next Steps

1. **Customize Rules**: Edit `src/utils/quality_rules.py` for your specific requirements
2. **Add More Layers**: Extend with additional transformations
3. **Enable CDC**: Turn on Change Data Feed for downstream consumers
4. **Schedule Pipeline**: Set up scheduled runs for production
5. **Integrate BI**: Connect Tableau/Power BI to gold layer

---

## Support

- **GitHub Issues**: Report bugs or request features
- **Documentation**: See `/docs` folder for detailed guides
- **Email**: support@datamindai.com

---

**Author**: Ahmed | DataMindAI  
**Last Updated**: January 2026
