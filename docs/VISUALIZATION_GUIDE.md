# Step-by-Step Guide: Data Quality Visualizations in Databricks

## Complete Guide to Creating Impactful Quality Visualizations

Perfect for presentations, AI Summit talks, and executive dashboards.

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Method 1: Python Notebook Visualizations](#method-1-python-notebook-visualizations)
3. [Method 2: Databricks SQL Dashboards](#method-2-databricks-sql-dashboards)
4. [Method 3: Power BI Integration](#method-3-power-bi-integration)
5. [KPI-Linked Visualizations](#kpi-linked-visualizations)
6. [Presentation Best Practices](#presentation-best-practices)

---

## Quick Start

### Prerequisites
- Databricks workspace with data quality pipeline running
- Student data in Bronze, Silver, Gold layers
- Python 3.9+ (for notebook visualizations)
- Access to create SQL dashboards (for SQL method)

### 5-Minute Visualization Setup

```python
# Step 1: Open Databricks workspace
# Step 2: Import visualization notebook
%run /Workspace/student-data-quality/notebooks/quality_visualizations

# Step 3: Run all cells
# Step 4: Save visualizations
# Done! 📊
```

---

## Method 1: Python Notebook Visualizations

### Step 1: Import the Visualization Notebook

**Using Databricks UI:**

1. Navigate to **Workspace** → **student-data-quality** → **notebooks**
2. Click on `quality_visualizations.py`
3. Click **Run All** (▶️ button)

**Using Databricks CLI:**

```bash
databricks workspace import \
  notebooks/quality_visualizations.py \
  /Workspace/student-data-quality/notebooks/quality_visualizations \
  --language PYTHON
```

### Step 2: Generate All Visualizations

The notebook creates 6 comprehensive visualization sets:

#### Visualization 1: Executive Summary Dashboard

**What it shows:**
- Record counts by layer
- Quality pass rates
- SLA compliance status
- Data loss analysis

**Generated charts:**
1. Bar chart: Records by layer
2. Horizontal bar: Pass rates
3. Status indicator: Quality health
4. Funnel: Data flow
5. Bar chart: Data loss breakdown
6. Comparison: SLA compliance

**Use case:**
Perfect for executive presentations and quarterly reviews.

#### Visualization 2: Quality Gates Analysis

**What it shows:**
- Performance of each quality gate
- Pass/fail records by gate
- Trends across gates

**Generated charts:**
1. Horizontal bar: Pass rates by gate
2. Line chart: Record flow through gates
3. Bar chart: Failed records by gate
4. Grouped bar: Gate effectiveness

**Use case:**
Technical deep-dives and process improvement discussions.

#### Visualization 3: Validation Failures

**What it shows:**
- Types of validation failures
- Breakdown by structural vs business
- Top issues

**Generated charts:**
1. Pie chart: Issues by validation layer
2. Horizontal bar: Top 10 issues
3. Breakdown: Structural issues
4. Breakdown: Business issues

**Use case:**
Root cause analysis and quality improvement planning.

#### Visualization 4: Trend Analysis

**What it shows:**
- Quality metrics over time
- Pass rate trends
- Volume trends

**Generated charts:**
1. Line chart: Pass rates over time
2. Area chart: Record volumes
3. Line chart: Validation failures
4. Moving average: Quality trends

**Use case:**
Month-over-month reporting and trend identification.

#### Visualization 5: KPI Impact Analysis

**What it shows:**
- Business impact of quality issues
- Revenue at risk
- Student enrollment impact

**Generated charts:**
1. Bar chart: Revenue impact
2. Bar chart: Student enrollment impact
3. Pie chart: Fee status distribution
4. Comparison: Average fees
5. Horizontal bar: Mode of study
6. Scorecard: Quality impact metrics

**Use case:**
Demonstrating ROI of data quality initiatives.

#### Visualization 6: Quarantine Deep Dive

**What it shows:**
- Detailed analysis of quarantined records
- Reasons for quarantine
- Severity levels

**Generated charts:**
1. Horizontal bar: Quarantine reasons
2. Pie chart: Severity distribution
3. Bar chart: Revenue impact by reason
4. Heatmap: Severity × Reason

**Use case:**
Investigation and remediation planning.

### Step 3: Customize Visualizations

**Edit colors for your brand:**

```python
# In the notebook, modify the COLORS dictionary
COLORS = {
    'bronze': '#YOUR_BRONZE_COLOR',
    'silver': '#YOUR_SILVER_COLOR',
    'gold': '#YOUR_GOLD_COLOR',
    'quarantine': '#YOUR_ALERT_COLOR',
    'pass': '#YOUR_SUCCESS_COLOR',
    'fail': '#YOUR_DANGER_COLOR',
    'warn': '#YOUR_WARNING_COLOR'
}
```

**Adjust chart sizes:**

```python
# Modify figure size
plt.rcParams['figure.figsize'] = (14, 8)  # Width, Height in inches
```

**Change fonts:**

```python
# Set custom font
plt.rcParams['font.size'] = 12
plt.rcParams['font.family'] = 'Arial'
```

### Step 4: Export for Presentations

**Export as PNG (high resolution):**

```python
# At the end of each visualization cell, add:
plt.savefig('/dbfs/tmp/quality_visualizations/executive_dashboard.png', 
            dpi=300, bbox_inches='tight', facecolor='white')
```

**Export as SVG (vector graphics):**

```python
# For PowerPoint editing
plt.savefig('/dbfs/tmp/quality_visualizations/quality_gates.svg', 
            format='svg', bbox_inches='tight')
```

**Download files:**

```python
# Download to local machine
dbutils.fs.cp('/dbfs/tmp/quality_visualizations/', 
              'file:///downloads/quality_viz/', 
              True)
```

---

## Method 2: Databricks SQL Dashboards

### Step 1: Create SQL Queries

Navigate to **SQL** → **Queries** → **Create Query**

#### Query 1: Executive Summary

```sql
-- Name: Executive Summary Metrics
WITH layer_counts AS (
    SELECT 'Bronze' as layer, COUNT(*) as records, 1 as sort_order
    FROM student_data.bronze.enrollments
    UNION ALL
    SELECT 'Silver' as layer, COUNT(*) as records, 2 as sort_order
    FROM student_data.silver.enrollments
    UNION ALL
    SELECT 'Gold' as layer, COUNT(*) as records, 3 as sort_order
    FROM student_data.gold.enrollments
    UNION ALL
    SELECT 'Quarantine' as layer, COUNT(*) as records, 4 as sort_order
    FROM student_data.quarantine.enrollments
),
metrics AS (
    SELECT 
        (SELECT records FROM layer_counts WHERE layer = 'Bronze') as bronze_count,
        (SELECT records FROM layer_counts WHERE layer = 'Silver') as silver_count,
        (SELECT records FROM layer_counts WHERE layer = 'Gold') as gold_count,
        (SELECT records FROM layer_counts WHERE layer = 'Quarantine') as quarantine_count
)
SELECT 
    bronze_count as "Bronze Records",
    silver_count as "Silver Records",
    gold_count as "Gold Records",
    quarantine_count as "Quarantined Records",
    ROUND(silver_count * 100.0 / bronze_count, 2) as "Bronze→Silver %",
    ROUND(gold_count * 100.0 / silver_count, 2) as "Silver→Gold %",
    ROUND(gold_count * 100.0 / bronze_count, 2) as "Overall Pass Rate %",
    CASE 
        WHEN ROUND(gold_count * 100.0 / bronze_count, 2) >= 95 THEN '✅ EXCELLENT'
        WHEN ROUND(gold_count * 100.0 / bronze_count, 2) >= 90 THEN '✓ GOOD'
        ELSE '⚠ NEEDS ATTENTION'
    END as "Quality Status"
FROM metrics;
```

**Save Query** → Click ✓ (checkmark)

#### Query 2: Quality Gate Pass Rates

```sql
-- Name: Quality Gate Pass Rates
SELECT 
    'Gate 1: Bronze→Silver' as gate,
    ROUND(
        (SELECT COUNT(*) FROM student_data.silver.enrollments) * 100.0 / 
        (SELECT COUNT(*) FROM student_data.bronze.enrollments), 
        2
    ) as pass_rate
    
UNION ALL

SELECT 
    'Gate 2: Silver→Gold' as gate,
    ROUND(
        (SELECT COUNT(*) FROM student_data.gold.enrollments) * 100.0 / 
        (SELECT COUNT(*) FROM student_data.silver.enrollments), 
        2
    ) as pass_rate
    
UNION ALL

SELECT 
    'Overall: Bronze→Gold' as gate,
    ROUND(
        (SELECT COUNT(*) FROM student_data.gold.enrollments) * 100.0 / 
        (SELECT COUNT(*) FROM student_data.bronze.enrollments), 
        2
    ) as pass_rate;
```

#### Query 3: Top Validation Issues

```sql
-- Name: Top Validation Issues
WITH structural_issues AS (
    SELECT 
        CASE 
            WHEN student_id IS NULL THEN 'Missing Student ID'
            WHEN student_id NOT RLIKE '^[0-9]{8}$' THEN 'Invalid Student ID'
            WHEN email NOT RLIKE '^[A-Za-z0-9._%+-]+@.*' THEN 'Invalid Email'
            WHEN course_code NOT RLIKE '^[A-Z]{4}[0-9]{4}$' THEN 'Invalid Course Code'
            WHEN fee_status NOT IN ('H', 'O', 'I') THEN 'Invalid Fee Status'
            ELSE 'Other Structural Issue'
        END as issue_type,
        'Structural' as category
    FROM student_data.bronze.enrollments b
    LEFT JOIN student_data.silver.enrollments s ON b.student_id = s.student_id
    WHERE s.student_id IS NULL
    
    UNION ALL
    
    SELECT 
        CASE 
            WHEN fee_status = 'H' AND country_code != 'GB' THEN 'Fee/Country Mismatch'
            WHEN course_code LIKE 'UG%' AND tuition_fee > 9250 THEN 'UG Fee Cap Violation'
            WHEN course_code LIKE 'PG%' AND tuition_fee > 35000 THEN 'PG Fee Cap Violation'
            ELSE 'Other Business Issue'
        END as issue_type,
        'Business' as category
    FROM student_data.quarantine.enrollments
)
SELECT 
    issue_type as "Issue Type",
    category as "Category",
    COUNT(*) as "Count",
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM structural_issues), 2) as "Percentage"
FROM structural_issues
GROUP BY issue_type, category
ORDER BY COUNT(*) DESC
LIMIT 10;
```

#### Query 4: KPI Impact - Revenue

```sql
-- Name: Revenue Impact Analysis
SELECT 
    'Business-Ready Revenue' as metric,
    SUM(tuition_fee) as value,
    COUNT(*) as student_count,
    AVG(tuition_fee) as avg_fee
FROM student_data.gold.enrollments

UNION ALL

SELECT 
    'Revenue at Risk' as metric,
    SUM(tuition_fee) as value,
    COUNT(*) as student_count,
    AVG(tuition_fee) as avg_fee
FROM student_data.quarantine.enrollments

UNION ALL

SELECT 
    'Total Potential Revenue' as metric,
    (SELECT SUM(tuition_fee) FROM student_data.gold.enrollments) + 
    (SELECT SUM(tuition_fee) FROM student_data.quarantine.enrollments) as value,
    (SELECT COUNT(*) FROM student_data.gold.enrollments) + 
    (SELECT COUNT(*) FROM student_data.quarantine.enrollments) as student_count,
    ((SELECT SUM(tuition_fee) FROM student_data.gold.enrollments) + 
     (SELECT SUM(tuition_fee) FROM student_data.quarantine.enrollments)) /
    ((SELECT COUNT(*) FROM student_data.gold.enrollments) + 
     (SELECT COUNT(*) FROM student_data.quarantine.enrollments)) as avg_fee;
```

#### Query 5: HESA Compliance Metrics

```sql
-- Name: HESA Compliance Dashboard
SELECT 
    COUNT(*) as "Total Students",
    
    -- Fee Status
    COUNT(CASE WHEN fee_status = 'H' THEN 1 END) as "Home Students",
    COUNT(CASE WHEN fee_status = 'O' THEN 1 END) as "Overseas Students",
    COUNT(CASE WHEN fee_status = 'I' THEN 1 END) as "Islands Students",
    
    -- Mode of Study
    COUNT(CASE WHEN mode_of_study = 'FT' THEN 1 END) as "Full-Time",
    COUNT(CASE WHEN mode_of_study = 'PT' THEN 1 END) as "Part-Time",
    COUNT(CASE WHEN mode_of_study = 'SW' THEN 1 END) as "Sandwich",
    
    -- Compliance Rates
    ROUND(COUNT(CASE WHEN fee_status IN ('H','O','I') THEN 1 END) * 100.0 / COUNT(*), 2) 
        as "Fee Status Compliance %",
    ROUND(COUNT(CASE WHEN mode_of_study IN ('FT','PT','SW') THEN 1 END) * 100.0 / COUNT(*), 2) 
        as "Study Mode Compliance %",
    
    -- Financial
    SUM(tuition_fee) as "Total Revenue",
    AVG(tuition_fee) as "Average Fee"
    
FROM student_data.gold.enrollments;
```

### Step 2: Create Visualizations from Queries

For each query:

1. Click **Add Visualization** (📊 icon)
2. Choose visualization type:

**Executive Summary → Counter**
- Select metric: "Overall Pass Rate %"
- Set target value: 95
- Choose color scheme: Green (≥95), Yellow (90-95), Red (<90)

**Quality Gate Pass Rates → Bar Chart**
- X-axis: gate
- Y-axis: pass_rate
- Add reference line at 95% (SLA)
- Color: Gradient based on value

**Top Validation Issues → Horizontal Bar**
- X-axis: Count
- Y-axis: Issue Type
- Color by: Category
- Sort: Descending by count

**Revenue Impact → Pie Chart**
- Values: value
- Labels: metric
- Show percentages: Yes

**HESA Compliance → Table**
- Show all columns
- Format currency columns
- Highlight compliance % < 95%

### Step 3: Create Dashboard

1. Navigate to **SQL** → **Dashboards** → **Create Dashboard**
2. Name it: "Student Data Quality Dashboard"
3. Click **Add** → **Visualization**
4. Select each visualization created above
5. Arrange in grid layout:

```
+----------------------+----------------------+
|   Executive Summary  |   Quality Gates     |
+----------------------+----------------------+
|   Top Issues        |   Revenue Impact     |
+----------------------+----------------------+
|   HESA Compliance (full width)            |
+-------------------------------------------+
```

### Step 4: Add Filters (Optional)

Add date range filter:

```sql
-- Add to each query's WHERE clause
WHERE enrollment_date BETWEEN '{{ start_date }}' AND '{{ end_date }}'
```

In dashboard:
1. Click **Add** → **Parameter**
2. Name: start_date, Type: Date
3. Name: end_date, Type: Date

### Step 5: Schedule & Share

**Schedule automatic refresh:**
1. Click **Schedule** (⏰ icon)
2. Set frequency: Daily at 6:00 AM
3. Save schedule

**Share with stakeholders:**
1. Click **Share** (🔗 icon)
2. Add users/groups
3. Set permissions (Can View / Can Edit)
4. Click **Share**

---

## Method 3: Power BI Integration

### Step 1: Export Data from Databricks

```python
# Export quality metrics to CSV
quality_summary = spark.sql("""
    SELECT 
        CURRENT_DATE() as report_date,
        'Bronze' as layer,
        COUNT(*) as record_count
    FROM student_data.bronze.enrollments
    -- Add UNION for other layers
""")

# Save to DBFS
quality_summary.write.mode("overwrite").csv("/mnt/exports/quality_metrics.csv", header=True)

# Or export to Azure Data Lake / S3
quality_summary.write.mode("overwrite").parquet("abfss://container@storage.dfs.core.windows.net/quality_metrics/")
```

### Step 2: Connect Power BI

1. Open **Power BI Desktop**
2. Click **Get Data** → **Azure** → **Azure Databricks**
3. Enter connection details:
   - Server hostname: `your-workspace.cloud.databricks.com`
   - HTTP path: `/sql/1.0/warehouses/your-warehouse-id`
4. Choose **DirectQuery** or **Import**

### Step 3: Create Power BI Visuals

Import pre-built template or create custom:

**Key visuals to create:**
1. KPI Cards: Pass rates, record counts
2. Funnel Chart: Bronze → Silver → Gold flow
3. Stacked Bar: Issues by type and severity
4. Line Chart: Quality trends over time
5. Gauge: Overall quality score vs SLA
6. Matrix: Detailed metrics table

---

## KPI-Linked Visualizations

### Critical KPIs to Visualize

#### 1. Financial KPIs

**Revenue at Risk:**
```sql
SELECT 
    SUM(tuition_fee) as quarantined_revenue,
    (SELECT SUM(tuition_fee) FROM student_data.gold.enrollments) as realized_revenue,
    ROUND(
        SUM(tuition_fee) * 100.0 / 
        ((SELECT SUM(tuition_fee) FROM student_data.gold.enrollments) + SUM(tuition_fee)), 
        2
    ) as revenue_at_risk_pct
FROM student_data.quarantine.enrollments;
```

**Visualization:** Gauge chart with red zone at >5%

#### 2. Operational KPIs

**Data Processing Efficiency:**
```sql
SELECT 
    DATE(ingestion_timestamp) as date,
    COUNT(*) as records_processed,
    SUM(CASE WHEN quality_passed THEN 1 ELSE 0 END) as valid_records,
    ROUND(SUM(CASE WHEN quality_passed THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as efficiency_pct
FROM student_data.gold.enrollments_staged
GROUP BY DATE(ingestion_timestamp)
ORDER BY date DESC;
```

**Visualization:** Line chart with target line at 95%

#### 3. Compliance KPIs

**HESA Submission Readiness:**
```sql
SELECT 
    COUNT(*) as total_records,
    COUNT(CASE WHEN fee_status IN ('H','O','I') 
                AND mode_of_study IN ('FT','PT','SW')
                AND enrollment_date >= '2020-01-01'
           THEN 1 END) as hesa_compliant,
    ROUND(
        COUNT(CASE WHEN fee_status IN ('H','O','I') 
                    AND mode_of_study IN ('FT','PT','SW')
                    AND enrollment_date >= '2020-01-01'
               THEN 1 END) * 100.0 / COUNT(*), 
        2
    ) as compliance_rate
FROM student_data.gold.enrollments;
```

**Visualization:** Progress bar with 98% target

#### 4. Quality KPIs

**Data Quality Score:**
```sql
WITH quality_dimensions AS (
    SELECT 
        -- Accuracy
        COUNT(CASE WHEN age BETWEEN 16 AND 100 THEN 1 END) * 100.0 / COUNT(*) as accuracy,
        -- Completeness  
        COUNT(CASE WHEN student_id IS NOT NULL AND email IS NOT NULL THEN 1 END) * 100.0 / COUNT(*) as completeness,
        -- Validity
        COUNT(CASE WHEN fee_status IN ('H','O','I') THEN 1 END) * 100.0 / COUNT(*) as validity,
        -- Consistency
        COUNT(CASE WHEN NOT (fee_status = 'H' AND country_code != 'GB') THEN 1 END) * 100.0 / COUNT(*) as consistency
    FROM student_data.gold.enrollments
)
SELECT 
    ROUND((accuracy + completeness + validity + consistency) / 4, 2) as composite_quality_score,
    accuracy,
    completeness,
    validity,
    consistency
FROM quality_dimensions;
```

**Visualization:** Spider/Radar chart showing all dimensions

---

## Presentation Best Practices

### For AI Summit / Conference Presentations

**1. Start with Executive Summary**
- Show overall quality status first
- Use color coding (green/yellow/red)
- Keep metrics large and readable

**2. Tell a Story with Data**
- Begin: "We process 10,000 student records daily..."
- Middle: "Here's where quality issues occur..."
- End: "This is the business impact and our improvement plan..."

**3. Use Progressive Disclosure**
- Slide 1: High-level dashboard
- Slide 2: Quality gates breakdown
- Slide 3: Specific issue deep-dive
- Slide 4: KPI impact
- Slide 5: Action plan

**4. Highlight Business Impact**
- Always link quality metrics to £ revenue
- Show student enrollment numbers
- Demonstrate compliance risk
- Quantify time savings

**5. Visual Design Tips**
- Use consistent color scheme
- Keep charts simple (max 5 data series)
- Add annotations for key insights
- Use icons for quick comprehension
- Ensure readability from back of room

### Sample Presentation Flow

**Slide 1: Executive Dashboard**
```
Title: "Student Data Quality: Executive Summary"
- 10,000 records processed
- 94.5% overall pass rate (✅ Above SLA)
- £250K revenue at risk
- 150 records in quarantine
```

**Slide 2: Quality Gate Performance**
```
Title: "Progressive Quality Validation"
- Gate 1: 100% (Technical - all ingested)
- Gate 2: 96% (Structural - format validation)
- Gate 3: 98.4% (Business - HESA compliance)
```

**Slide 3: Top Quality Issues**
```
Title: "Root Cause Analysis"
[Horizontal bar chart of top 5 issues]
- Invalid email format: 2.1%
- Fee/Country mismatch: 1.3%
- UG fee cap violation: 0.8%
```

**Slide 4: Business Impact**
```
Title: "The Cost of Poor Quality"
- Revenue at Risk: £250,000 (2.5%)
- Student Records Affected: 150
- Manual Review Hours: 30 hours/week
- Potential Regulatory Fine: £50,000
```

**Slide 5: Improvement Plan**
```
Title: "Quality Improvement Roadmap"
- Q1: Implement source system validation
- Q2: Automate quarantine resolution
- Q3: Achieve 99% pass rate
- Target: Reduce revenue risk to <1%
```

---

## Troubleshooting

### Issue: Visualizations Not Showing Data

**Solution:**
```python
# Check data exists
spark.sql("SELECT COUNT(*) FROM student_data.bronze.enrollments").show()
spark.sql("SELECT COUNT(*) FROM student_data.silver.enrollments").show()
spark.sql("SELECT COUNT(*) FROM student_data.gold.enrollments").show()
```

### Issue: SQL Dashboard Performance Slow

**Solution:**
```sql
-- Add materialized views for complex queries
CREATE MATERIALIZED VIEW quality_metrics_mv AS
SELECT ... (your complex query)

-- Refresh periodically
REFRESH MATERIALIZED VIEW quality_metrics_mv;
```

### Issue: Charts Too Cluttered

**Solution:**
- Limit to top 10 items
- Use "Other" category for long tail
- Split into multiple charts
- Use drill-down functionality

---

## Next Steps

1. ✅ Run the visualization notebook
2. ✅ Create SQL dashboard
3. ✅ Schedule daily refresh
4. ✅ Share with stakeholders
5. ✅ Present at AI Summit

---

**Author**: Ahmed | DataMindAI  
**Website**: datamindaiwithhmed.com  
**Last Updated**: January 2026
