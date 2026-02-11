# Data Quality Visualization - Quick Reference

## Essential SQL Queries for Presentations

Copy-paste ready queries for Databricks SQL dashboards and presentations.

---

## 1. Executive Summary - Single Number KPIs

### Overall Quality Score
```sql
SELECT 
    ROUND(
        (SELECT COUNT(*) FROM student_data.gold.enrollments) * 100.0 / 
        (SELECT COUNT(*) FROM student_data.bronze.enrollments), 
        1
    ) as quality_score_pct;
```
**Use:** Large number display, gauge chart

### Revenue at Risk
```sql
SELECT 
    CONCAT('£', ROUND(SUM(tuition_fee) / 1000000, 2), 'M') as revenue_at_risk
FROM student_data.quarantine.enrollments;
```
**Use:** KPI card, alert indicator

### Records Requiring Attention
```sql
SELECT COUNT(*) as quarantine_count
FROM student_data.quarantine.enrollments;
```
**Use:** Alert counter

---

## 2. Quality Gate Performance

### Pass Rates by Gate
```sql
SELECT 
    'Bronze → Silver' as gate,
    ROUND((SELECT COUNT(*) FROM student_data.silver.enrollments) * 100.0 / 
          (SELECT COUNT(*) FROM student_data.bronze.enrollments), 1) as pass_rate,
    95 as sla_target
    
UNION ALL

SELECT 
    'Silver → Gold' as gate,
    ROUND((SELECT COUNT(*) FROM student_data.gold.enrollments) * 100.0 / 
          (SELECT COUNT(*) FROM student_data.silver.enrollments), 1) as pass_rate,
    98 as sla_target;
```
**Use:** Horizontal bar chart with SLA reference line

---

## 3. Data Flow Funnel

### Records by Layer
```sql
SELECT 
    'Bronze' as layer,
    COUNT(*) as records,
    100.0 as percentage,
    1 as sort_order
FROM student_data.bronze.enrollments

UNION ALL

SELECT 
    'Silver' as layer,
    COUNT(*) as records,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM student_data.bronze.enrollments), 1) as percentage,
    2 as sort_order
FROM student_data.silver.enrollments

UNION ALL

SELECT 
    'Gold' as layer,
    COUNT(*) as records,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM student_data.bronze.enrollments), 1) as percentage,
    3 as sort_order
FROM student_data.gold.enrollments

ORDER BY sort_order;
```
**Use:** Funnel chart, stacked bar chart

---

## 4. Top Quality Issues

### Issues Causing Most Failures
```sql
WITH all_issues AS (
    -- Structural issues
    SELECT 
        CASE 
            WHEN email NOT RLIKE '^[A-Za-z0-9._%+-]+@.*' THEN 'Invalid Email Format'
            WHEN student_id NOT RLIKE '^[0-9]{8}$' THEN 'Invalid Student ID'
            WHEN course_code NOT RLIKE '^[A-Z]{4}[0-9]{4}$' THEN 'Invalid Course Code'
            WHEN fee_status NOT IN ('H', 'O', 'I') THEN 'Invalid Fee Status'
            ELSE 'Other Structural'
        END as issue,
        'Structural' as category
    FROM student_data.bronze.enrollments b
    LEFT JOIN student_data.silver.enrollments s ON b.student_id = s.student_id
    WHERE s.student_id IS NULL
    
    UNION ALL
    
    -- Business issues
    SELECT 
        CASE 
            WHEN fee_status = 'H' AND country_code != 'GB' THEN 'Fee/Country Mismatch'
            WHEN tuition_fee > 35000 THEN 'Fee Cap Violation'
            ELSE 'Other Business'
        END as issue,
        'Business' as category
    FROM student_data.quarantine.enrollments
)
SELECT 
    issue,
    category,
    COUNT(*) as count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM all_issues), 1) as percentage
FROM all_issues
GROUP BY issue, category
ORDER BY count DESC
LIMIT 10;
```
**Use:** Horizontal bar chart, color by category

---

## 5. KPI Impact - Revenue

### Revenue Analysis
```sql
SELECT 
    'Realized Revenue' as metric,
    SUM(tuition_fee) as amount,
    COUNT(*) as students,
    ROUND(SUM(tuition_fee) / 1000000, 2) as amount_millions
FROM student_data.gold.enrollments

UNION ALL

SELECT 
    'Revenue at Risk' as metric,
    SUM(tuition_fee) as amount,
    COUNT(*) as students,
    ROUND(SUM(tuition_fee) / 1000000, 2) as amount_millions
FROM student_data.quarantine.enrollments

UNION ALL

SELECT 
    'Total Potential' as metric,
    (SELECT SUM(tuition_fee) FROM student_data.gold.enrollments) + 
    (SELECT SUM(tuition_fee) FROM student_data.quarantine.enrollments) as amount,
    (SELECT COUNT(*) FROM student_data.gold.enrollments) + 
    (SELECT COUNT(*) FROM student_data.quarantine.enrollments) as students,
    ROUND(
        ((SELECT SUM(tuition_fee) FROM student_data.gold.enrollments) + 
         (SELECT SUM(tuition_fee) FROM student_data.quarantine.enrollments)) / 1000000, 
        2
    ) as amount_millions;
```
**Use:** Stacked bar chart, KPI cards

---

## 6. HESA Compliance Dashboard

### Complete HESA Metrics
```sql
SELECT 
    -- Overall counts
    COUNT(*) as total_students,
    COUNT(DISTINCT course_code) as total_courses,
    
    -- Fee Status (HESA requirement)
    COUNT(CASE WHEN fee_status = 'H' THEN 1 END) as home_students,
    COUNT(CASE WHEN fee_status = 'O' THEN 1 END) as overseas_students,
    COUNT(CASE WHEN fee_status = 'I' THEN 1 END) as islands_students,
    ROUND(COUNT(CASE WHEN fee_status IN ('H','O','I') THEN 1 END) * 100.0 / COUNT(*), 1) as fee_status_compliance,
    
    -- Mode of Study (HESA requirement)
    COUNT(CASE WHEN mode_of_study = 'FT' THEN 1 END) as fulltime,
    COUNT(CASE WHEN mode_of_study = 'PT' THEN 1 END) as parttime,
    COUNT(CASE WHEN mode_of_study = 'SW' THEN 1 END) as sandwich,
    ROUND(COUNT(CASE WHEN mode_of_study IN ('FT','PT','SW') THEN 1 END) * 100.0 / COUNT(*), 1) as study_mode_compliance,
    
    -- Financial metrics
    ROUND(SUM(tuition_fee) / 1000000, 2) as total_revenue_millions,
    ROUND(AVG(tuition_fee), 0) as avg_tuition_fee,
    
    -- Data Quality
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM student_data.bronze.enrollments), 1) as data_quality_score
    
FROM student_data.gold.enrollments;
```
**Use:** Table visualization, KPI cards

---

## 7. Quality Trends (Last 30 Days)

### Daily Quality Metrics
```sql
WITH daily_stats AS (
    SELECT 
        DATE(ingestion_timestamp) as report_date,
        COUNT(*) as bronze_records,
        (SELECT COUNT(*) 
         FROM student_data.silver.enrollments s 
         WHERE DATE(s.ingestion_timestamp) = DATE(b.ingestion_timestamp)) as silver_records,
        (SELECT COUNT(*) 
         FROM student_data.gold.enrollments g 
         WHERE DATE(g.ingestion_timestamp) = DATE(b.ingestion_timestamp)) as gold_records
    FROM student_data.bronze.enrollments b
    WHERE ingestion_timestamp >= CURRENT_DATE() - INTERVAL 30 DAYS
    GROUP BY DATE(ingestion_timestamp)
)
SELECT 
    report_date,
    bronze_records,
    silver_records,
    gold_records,
    ROUND(silver_records * 100.0 / bronze_records, 1) as bronze_to_silver_pct,
    ROUND(gold_records * 100.0 / bronze_records, 1) as overall_quality_pct
FROM daily_stats
ORDER BY report_date;
```
**Use:** Line chart, area chart

---

## 8. Quarantine Analysis

### Quarantine Breakdown
```sql
SELECT 
    CASE 
        WHEN fee_status = 'H' AND country_code != 'GB' THEN 'Fee/Country Mismatch'
        WHEN course_code LIKE 'UG%' AND tuition_fee > 9250 THEN 'UG Fee Cap Violation'
        WHEN course_code LIKE 'PG%' AND tuition_fee > 35000 THEN 'PG Fee Cap Violation'
        WHEN enrollment_date >= COALESCE(graduation_date, '9999-12-31') THEN 'Date Logic Error'
        ELSE 'Other Business Rule'
    END as quarantine_reason,
    
    CASE 
        WHEN tuition_fee > 50000 THEN 'Critical'
        WHEN fee_status = 'H' AND country_code != 'GB' THEN 'High'
        ELSE 'Medium'
    END as severity,
    
    COUNT(*) as record_count,
    ROUND(SUM(tuition_fee) / 1000, 1) as revenue_impact_thousands,
    
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM student_data.quarantine.enrollments), 1) as percentage
    
FROM student_data.quarantine.enrollments
GROUP BY 
    CASE 
        WHEN fee_status = 'H' AND country_code != 'GB' THEN 'Fee/Country Mismatch'
        WHEN course_code LIKE 'UG%' AND tuition_fee > 9250 THEN 'UG Fee Cap Violation'
        WHEN course_code LIKE 'PG%' AND tuition_fee > 35000 THEN 'PG Fee Cap Violation'
        WHEN enrollment_date >= COALESCE(graduation_date, '9999-12-31') THEN 'Date Logic Error'
        ELSE 'Other Business Rule'
    END,
    CASE 
        WHEN tuition_fee > 50000 THEN 'Critical'
        WHEN fee_status = 'H' AND country_code != 'GB' THEN 'High'
        ELSE 'Medium'
    END
ORDER BY record_count DESC;
```
**Use:** Horizontal bar chart, heatmap

---

## 9. Student Demographics (for context)

### Student Distribution
```sql
SELECT 
    -- Geographic
    country_code,
    COUNT(*) as student_count,
    ROUND(AVG(age), 1) as avg_age,
    
    -- Fee status
    fee_status,
    
    -- Study mode
    mode_of_study,
    
    -- Financial
    ROUND(AVG(tuition_fee), 0) as avg_fee,
    ROUND(SUM(tuition_fee) / 1000, 1) as total_revenue_thousands
    
FROM student_data.gold.enrollments
GROUP BY country_code, fee_status, mode_of_study
ORDER BY student_count DESC
LIMIT 20;
```
**Use:** Table, grouped bar chart

---

## 10. Data Quality Scorecard

### Comprehensive Quality Score
```sql
WITH quality_dimensions AS (
    SELECT 
        -- Accuracy (age is valid)
        ROUND(COUNT(CASE WHEN age BETWEEN 16 AND 100 THEN 1 END) * 100.0 / COUNT(*), 1) as accuracy_score,
        
        -- Completeness (required fields present)
        ROUND(COUNT(CASE WHEN student_id IS NOT NULL AND email IS NOT NULL 
                              AND course_code IS NOT NULL THEN 1 END) * 100.0 / COUNT(*), 1) as completeness_score,
        
        -- Validity (codes are valid)
        ROUND(COUNT(CASE WHEN fee_status IN ('H','O','I') 
                              AND mode_of_study IN ('FT','PT','SW') THEN 1 END) * 100.0 / COUNT(*), 1) as validity_score,
        
        -- Consistency (business rules)
        ROUND(COUNT(CASE WHEN NOT (fee_status = 'H' AND country_code != 'GB') THEN 1 END) * 100.0 / COUNT(*), 1) as consistency_score,
        
        -- Timeliness (data is recent)
        ROUND(COUNT(CASE WHEN ingestion_timestamp >= CURRENT_DATE() - INTERVAL 1 DAY THEN 1 END) * 100.0 / COUNT(*), 1) as timeliness_score
        
    FROM student_data.gold.enrollments
)
SELECT 
    accuracy_score as "Accuracy %",
    completeness_score as "Completeness %",
    validity_score as "Validity %",
    consistency_score as "Consistency %",
    timeliness_score as "Timeliness %",
    ROUND((accuracy_score + completeness_score + validity_score + consistency_score + timeliness_score) / 5, 1) as "Overall Score %"
FROM quality_dimensions;
```
**Use:** Radar/spider chart, gauge chart

---

## Quick Dashboard Setup

### Step-by-Step for Databricks SQL

1. **Navigate to SQL** → **Queries** → **Create Query**
2. **Copy-paste** one of the queries above
3. **Name the query** (e.g., "Executive Summary")
4. **Run** to verify results
5. **Click** "Add Visualization" button
6. **Select chart type** (bar, line, pie, etc.)
7. **Configure** X and Y axes
8. **Save** the visualization

### Recommended Dashboard Layout

```
+------------------------+------------------------+
|  Quality Score (Gauge) | Revenue Risk (Counter) |
+------------------------+------------------------+
|  Quality Gates (Bar)    | Top Issues (H-Bar)    |
+------------------------+------------------------+
|  HESA Compliance (Table - Full Width)          |
+------------------------------------------------+
|  Trends (Line Chart - Full Width)              |
+------------------------------------------------+
```

---

## Visualization Cheat Sheet

| Query Purpose | Best Chart Type | Key Metrics |
|--------------|----------------|-------------|
| **Overall Status** | Counter/Gauge | Quality %, Revenue £, Count |
| **Gate Performance** | Horizontal Bar | Pass rates by gate |
| **Data Flow** | Funnel | Records by layer |
| **Issues** | Horizontal Bar | Issue count, % |
| **Trends** | Line/Area Chart | Daily/weekly metrics |
| **KPIs** | KPI Cards | Revenue, students, compliance |
| **Comparisons** | Grouped Bar | Side-by-side metrics |
| **Distribution** | Pie/Donut | Percentages of whole |
| **Detailed Data** | Table | Multiple dimensions |
| **Correlations** | Scatter | Relationship between metrics |
| **Heatmap** | Matrix | Severity × Reason |

---

## Color Coding Standards

**For Pass Rates:**
- 🟢 Green: ≥ 95% (Excellent)
- 🟡 Yellow: 90-95% (Acceptable)
- 🔴 Red: < 90% (Needs Attention)

**For Severity:**
- 🔴 Red: Critical (Immediate action)
- 🟠 Orange: High (Review soon)
- 🟡 Yellow: Medium (Monitor)
- 🟢 Green: Low (Informational)

**For Layers:**
- 🟤 Bronze: #CD7F32
- ⚪ Silver: #C0C0C0
- 🟡 Gold: #FFD700
- 🔴 Quarantine: #FF6B6B

---

## Tips for Presentations

### Do's ✅
- Use large fonts (≥18pt)
- Keep 1-2 key metrics per slide
- Show trends with arrows (↑ ↓)
- Use icons for quick understanding
- Add context with annotations
- Compare against SLA/targets

### Don'ts ❌
- Overcrowd with too many metrics
- Use 3D charts (hard to read)
- Show raw numbers without context
- Use more than 5 colors
- Skip axis labels
- Forget to cite data source

---

**Author**: Ahmed | DataMindAI  
**Last Updated**: January 2026
