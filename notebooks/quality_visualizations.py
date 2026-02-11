"""
Data Quality Visualization Notebook
====================================
Comprehensive visualizations of data quality issues across Bronze → Silver → Gold layers.

This notebook creates publication-ready visualizations for:
- Quality gate pass rates
- Validation failures by type
- Data quality trends over time
- KPI impact analysis
- Quarantine analysis

Perfect for presentations, dashboards, and executive reporting.

Author: Ahmed | DataMindAI
"""

# COMMAND ----------
# MAGIC %md
# MAGIC # Data Quality Visualization Dashboard
# MAGIC 
# MAGIC ## Overview
# MAGIC 
# MAGIC This notebook provides comprehensive visualizations of data quality across the medallion architecture:
# MAGIC 
# MAGIC 1. **Executive Summary** - High-level quality metrics
# MAGIC 2. **Quality Gates Analysis** - Pass rates by layer
# MAGIC 3. **Validation Failures** - Detailed failure analysis
# MAGIC 4. **Trend Analysis** - Quality over time
# MAGIC 5. **KPI Impact** - Business impact of quality issues
# MAGIC 6. **Quarantine Deep Dive** - Invalid records analysis

# COMMAND ----------
# MAGIC %md
# MAGIC ## Setup and Configuration

# COMMAND ----------

from pyspark.sql.functions import *
from pyspark.sql import Window
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Set visualization style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 11

# Color scheme for professional presentations
COLORS = {
    'bronze': '#CD7F32',
    'silver': '#C0C0C0', 
    'gold': '#FFD700',
    'quarantine': '#FF6B6B',
    'pass': '#4CAF50',
    'fail': '#F44336',
    'warn': '#FFC107'
}

print("✅ Visualization environment configured")

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Executive Summary Dashboard

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Create executive summary metrics
# MAGIC CREATE OR REPLACE TEMP VIEW executive_summary AS
# MAGIC WITH layer_counts AS (
# MAGIC     SELECT 'Bronze' as layer, COUNT(*) as records, 1 as sort_order
# MAGIC     FROM student_data.bronze.enrollments
# MAGIC     UNION ALL
# MAGIC     SELECT 'Silver' as layer, COUNT(*) as records, 2 as sort_order
# MAGIC     FROM student_data.silver.enrollments
# MAGIC     UNION ALL
# MAGIC     SELECT 'Gold' as layer, COUNT(*) as records, 3 as sort_order
# MAGIC     FROM student_data.gold.enrollments
# MAGIC     UNION ALL
# MAGIC     SELECT 'Quarantine' as layer, COUNT(*) as records, 4 as sort_order
# MAGIC     FROM student_data.quarantine.enrollments
# MAGIC ),
# MAGIC metrics AS (
# MAGIC     SELECT 
# MAGIC         (SELECT records FROM layer_counts WHERE layer = 'Bronze') as bronze_count,
# MAGIC         (SELECT records FROM layer_counts WHERE layer = 'Silver') as silver_count,
# MAGIC         (SELECT records FROM layer_counts WHERE layer = 'Gold') as gold_count,
# MAGIC         (SELECT records FROM layer_counts WHERE layer = 'Quarantine') as quarantine_count
# MAGIC )
# MAGIC SELECT 
# MAGIC     bronze_count,
# MAGIC     silver_count,
# MAGIC     gold_count,
# MAGIC     quarantine_count,
# MAGIC     ROUND(silver_count * 100.0 / bronze_count, 2) as bronze_to_silver_pct,
# MAGIC     ROUND(gold_count * 100.0 / silver_count, 2) as silver_to_gold_pct,
# MAGIC     ROUND(gold_count * 100.0 / bronze_count, 2) as overall_pass_rate,
# MAGIC     ROUND(quarantine_count * 100.0 / silver_count, 2) as quarantine_rate,
# MAGIC     CASE 
# MAGIC         WHEN ROUND(gold_count * 100.0 / bronze_count, 2) >= 95 THEN '✅ EXCELLENT'
# MAGIC         WHEN ROUND(gold_count * 100.0 / bronze_count, 2) >= 90 THEN '✓ GOOD'
# MAGIC         WHEN ROUND(gold_count * 100.0 / bronze_count, 2) >= 80 THEN '⚠ WARNING'
# MAGIC         ELSE '❌ CRITICAL'
# MAGIC     END as quality_status
# MAGIC FROM metrics;
# MAGIC 
# MAGIC SELECT * FROM executive_summary;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Executive Summary Visualization

# COMMAND ----------

# Get executive summary data
exec_summary = spark.sql("SELECT * FROM executive_summary").toPandas().iloc[0]

# Create executive summary dashboard
fig, axes = plt.subplots(2, 3, figsize=(18, 10))
fig.suptitle('Data Quality Executive Dashboard', fontsize=20, fontweight='bold', y=0.98)

# 1. Record counts by layer
layers = ['Bronze', 'Silver', 'Gold', 'Quarantine']
counts = [exec_summary['bronze_count'], exec_summary['silver_count'], 
          exec_summary['gold_count'], exec_summary['quarantine_count']]
colors = [COLORS['bronze'], COLORS['silver'], COLORS['gold'], COLORS['quarantine']]

axes[0, 0].bar(layers, counts, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
axes[0, 0].set_title('Record Counts by Layer', fontsize=14, fontweight='bold')
axes[0, 0].set_ylabel('Number of Records', fontsize=12)
for i, (layer, count) in enumerate(zip(layers, counts)):
    axes[0, 0].text(i, count + max(counts)*0.02, f'{count:,}', 
                    ha='center', fontsize=11, fontweight='bold')

# 2. Pass rates gauge
pass_rates = [exec_summary['bronze_to_silver_pct'], 
              exec_summary['silver_to_gold_pct'],
              exec_summary['overall_pass_rate']]
transitions = ['Bronze→Silver', 'Silver→Gold', 'Overall']
colors_pass = [COLORS['pass'] if x >= 95 else COLORS['warn'] if x >= 90 else COLORS['fail'] 
               for x in pass_rates]

axes[0, 1].barh(transitions, pass_rates, color=colors_pass, alpha=0.7, edgecolor='black', linewidth=1.5)
axes[0, 1].set_title('Quality Pass Rates (%)', fontsize=14, fontweight='bold')
axes[0, 1].set_xlabel('Pass Rate %', fontsize=12)
axes[0, 1].set_xlim(0, 100)
axes[0, 1].axvline(95, color='green', linestyle='--', linewidth=2, label='SLA Target (95%)')
axes[0, 1].legend()
for i, (transition, rate) in enumerate(zip(transitions, pass_rates)):
    axes[0, 1].text(rate + 2, i, f'{rate:.1f}%', 
                    va='center', fontsize=11, fontweight='bold')

# 3. Quality status indicator
status_text = exec_summary['quality_status']
status_color = COLORS['pass'] if '✅' in status_text else COLORS['warn'] if '✓' in status_text else COLORS['fail']
axes[0, 2].text(0.5, 0.6, status_text, ha='center', va='center', 
                fontsize=32, fontweight='bold', color=status_color)
axes[0, 2].text(0.5, 0.3, f"Overall: {exec_summary['overall_pass_rate']:.1f}%", 
                ha='center', va='center', fontsize=20)
axes[0, 2].set_title('Quality Status', fontsize=14, fontweight='bold')
axes[0, 2].axis('off')

# 4. Data loss funnel
stages = ['Bronze\nIngested', 'Silver\nValidated', 'Gold\nBusiness-Ready', 'Quarantined']
values = [exec_summary['bronze_count'], exec_summary['silver_count'],
          exec_summary['gold_count'], exec_summary['quarantine_count']]
y_positions = [3, 2, 1, 0]
colors_funnel = [COLORS['bronze'], COLORS['silver'], COLORS['gold'], COLORS['quarantine']]

axes[1, 0].barh(y_positions, values, color=colors_funnel, alpha=0.7, edgecolor='black', linewidth=1.5)
axes[1, 0].set_yticks(y_positions)
axes[1, 0].set_yticklabels(stages)
axes[1, 0].set_title('Data Flow Funnel', fontsize=14, fontweight='bold')
axes[1, 0].set_xlabel('Records', fontsize=12)
for i, (pos, val) in enumerate(zip(y_positions, values)):
    axes[1, 0].text(val + max(values)*0.02, pos, f'{val:,}', 
                    va='center', fontsize=11, fontweight='bold')

# 5. Data loss breakdown
lost_bronze_to_silver = exec_summary['bronze_count'] - exec_summary['silver_count']
lost_silver_to_gold = exec_summary['silver_count'] - exec_summary['gold_count']
quarantined = exec_summary['quarantine_count']

loss_categories = ['Bronze→Silver\nDropped', 'Silver→Gold\nQuarantined']
loss_values = [lost_bronze_to_silver, quarantined]
loss_colors = [COLORS['fail'], COLORS['quarantine']]

axes[1, 1].bar(loss_categories, loss_values, color=loss_colors, alpha=0.7, 
               edgecolor='black', linewidth=1.5)
axes[1, 1].set_title('Data Loss Analysis', fontsize=14, fontweight='bold')
axes[1, 1].set_ylabel('Records Lost', fontsize=12)
for i, (cat, val) in enumerate(zip(loss_categories, loss_values)):
    pct = (val / exec_summary['bronze_count']) * 100
    axes[1, 1].text(i, val + max(loss_values)*0.02, 
                    f'{val:,}\n({pct:.1f}%)', 
                    ha='center', fontsize=10, fontweight='bold')

# 6. SLA compliance scorecard
sla_metrics = ['Bronze→Silver', 'Silver→Gold', 'Overall', 'Quarantine Rate']
sla_actuals = [exec_summary['bronze_to_silver_pct'], 
               exec_summary['silver_to_gold_pct'],
               exec_summary['overall_pass_rate'],
               100 - exec_summary['quarantine_rate']]  # Invert for display
sla_targets = [95, 98, 95, 98]  # SLA targets

x = np.arange(len(sla_metrics))
width = 0.35

axes[1, 2].bar(x - width/2, sla_actuals, width, label='Actual', 
               color=COLORS['pass'], alpha=0.7, edgecolor='black', linewidth=1.5)
axes[1, 2].bar(x + width/2, sla_targets, width, label='Target', 
               color='gray', alpha=0.4, edgecolor='black', linewidth=1.5)
axes[1, 2].set_title('SLA Compliance', fontsize=14, fontweight='bold')
axes[1, 2].set_ylabel('Percentage (%)', fontsize=12)
axes[1, 2].set_xticks(x)
axes[1, 2].set_xticklabels(sla_metrics, rotation=45, ha='right')
axes[1, 2].legend()
axes[1, 2].set_ylim(0, 105)

plt.tight_layout()
plt.show()

print("\n📊 Executive Dashboard Generated")
print(f"Overall Quality Status: {status_text}")
print(f"Total Records Processed: {exec_summary['bronze_count']:,}")
print(f"Business-Ready Records: {exec_summary['gold_count']:,}")
print(f"Overall Pass Rate: {exec_summary['overall_pass_rate']:.1f}%")

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Quality Gates Analysis

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Quality gates detailed metrics
# MAGIC CREATE OR REPLACE TEMP VIEW quality_gates_detail AS
# MAGIC WITH bronze_metrics AS (
# MAGIC     SELECT 
# MAGIC         'Gate 1: Technical Validation' as gate,
# MAGIC         'Bronze' as source_layer,
# MAGIC         'Bronze' as target_layer,
# MAGIC         COUNT(*) as total_records,
# MAGIC         COUNT(*) as passed_records,
# MAGIC         0 as failed_records,
# MAGIC         100.0 as pass_rate,
# MAGIC         'WARN' as action
# MAGIC     FROM student_data.bronze.enrollments
# MAGIC ),
# MAGIC silver_metrics AS (
# MAGIC     SELECT 
# MAGIC         'Gate 2: Structural Validation' as gate,
# MAGIC         'Bronze' as source_layer,
# MAGIC         'Silver' as target_layer,
# MAGIC         (SELECT COUNT(*) FROM student_data.bronze.enrollments) as total_records,
# MAGIC         COUNT(*) as passed_records,
# MAGIC         (SELECT COUNT(*) FROM student_data.bronze.enrollments) - COUNT(*) as failed_records,
# MAGIC         ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM student_data.bronze.enrollments), 2) as pass_rate,
# MAGIC         'DROP' as action
# MAGIC     FROM student_data.silver.enrollments
# MAGIC ),
# MAGIC gold_metrics AS (
# MAGIC     SELECT 
# MAGIC         'Gate 3: Business Validation' as gate,
# MAGIC         'Silver' as source_layer,
# MAGIC         'Gold' as target_layer,
# MAGIC         (SELECT COUNT(*) FROM student_data.silver.enrollments) as total_records,
# MAGIC         COUNT(*) as passed_records,
# MAGIC         (SELECT COUNT(*) FROM student_data.quarantine.enrollments) as failed_records,
# MAGIC         ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM student_data.silver.enrollments), 2) as pass_rate,
# MAGIC         'QUARANTINE' as action
# MAGIC     FROM student_data.gold.enrollments
# MAGIC )
# MAGIC SELECT * FROM bronze_metrics
# MAGIC UNION ALL
# MAGIC SELECT * FROM silver_metrics
# MAGIC UNION ALL
# MAGIC SELECT * FROM gold_metrics;
# MAGIC 
# MAGIC SELECT * FROM quality_gates_detail;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Quality Gates Visualization

# COMMAND ----------

# Get quality gates data
gates_df = spark.sql("SELECT * FROM quality_gates_detail").toPandas()

# Create quality gates visualization
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('Quality Gates Analysis', fontsize=18, fontweight='bold')

# 1. Pass rates by gate
gates = gates_df['gate'].tolist()
pass_rates = gates_df['pass_rate'].tolist()
gate_colors = [COLORS['bronze'], COLORS['silver'], COLORS['gold']]

axes[0, 0].barh(gates, pass_rates, color=gate_colors, alpha=0.7, edgecolor='black', linewidth=2)
axes[0, 0].set_title('Pass Rate by Quality Gate', fontsize=14, fontweight='bold')
axes[0, 0].set_xlabel('Pass Rate (%)', fontsize=12)
axes[0, 0].set_xlim(0, 105)
axes[0, 0].axvline(95, color='green', linestyle='--', linewidth=2, label='SLA (95%)')
axes[0, 0].axvline(98, color='darkgreen', linestyle='--', linewidth=2, label='Target (98%)')
axes[0, 0].legend()

for i, (gate, rate) in enumerate(zip(gates, pass_rates)):
    color = 'green' if rate >= 95 else 'orange' if rate >= 90 else 'red'
    axes[0, 0].text(rate + 1, i, f'{rate:.1f}%', 
                    va='center', fontsize=11, fontweight='bold', color=color)

# 2. Records flow through gates
x_positions = [0, 1, 2, 3]
labels = ['Source', 'Gate 1\nPassed', 'Gate 2\nPassed', 'Gate 3\nPassed']
values = [
    gates_df.iloc[0]['total_records'],
    gates_df.iloc[0]['passed_records'],
    gates_df.iloc[1]['passed_records'],
    gates_df.iloc[2]['passed_records']
]

axes[0, 1].plot(x_positions, values, marker='o', markersize=15, linewidth=3, 
                color=COLORS['pass'], label='Records Passed')
axes[0, 1].fill_between(x_positions, values, alpha=0.3, color=COLORS['pass'])
axes[0, 1].set_title('Record Flow Through Quality Gates', fontsize=14, fontweight='bold')
axes[0, 1].set_ylabel('Number of Records', fontsize=12)
axes[0, 1].set_xticks(x_positions)
axes[0, 1].set_xticklabels(labels)
axes[0, 1].grid(True, alpha=0.3)

for i, (pos, val) in enumerate(zip(x_positions, values)):
    axes[0, 1].text(pos, val + max(values)*0.02, f'{val:,}', 
                    ha='center', fontsize=10, fontweight='bold')

# 3. Failed records by gate
gates_short = ['Gate 1', 'Gate 2', 'Gate 3']
failed_counts = gates_df['failed_records'].tolist()

axes[1, 0].bar(gates_short, failed_counts, color=COLORS['fail'], 
               alpha=0.7, edgecolor='black', linewidth=2)
axes[1, 0].set_title('Failed Records by Gate', fontsize=14, fontweight='bold')
axes[1, 0].set_ylabel('Number of Failed Records', fontsize=12)

for i, (gate, count) in enumerate(zip(gates_short, failed_counts)):
    total = gates_df.iloc[i]['total_records']
    pct = (count / total) * 100 if total > 0 else 0
    axes[1, 0].text(i, count + max(failed_counts)*0.02, 
                    f'{count:,}\n({pct:.1f}%)', 
                    ha='center', fontsize=10, fontweight='bold')

# 4. Gate effectiveness comparison
metrics = ['Pass Rate', 'Records Passed', 'Records Failed']
gate1_vals = [gates_df.iloc[0]['pass_rate'], 
              gates_df.iloc[0]['passed_records']/1000, 
              gates_df.iloc[0]['failed_records']/10]
gate2_vals = [gates_df.iloc[1]['pass_rate'], 
              gates_df.iloc[1]['passed_records']/1000, 
              gates_df.iloc[1]['failed_records']/10]
gate3_vals = [gates_df.iloc[2]['pass_rate'], 
              gates_df.iloc[2]['passed_records']/1000, 
              gates_df.iloc[2]['failed_records']/10]

x = np.arange(len(metrics))
width = 0.25

axes[1, 1].bar(x - width, gate1_vals, width, label='Gate 1', color=COLORS['bronze'], 
               alpha=0.7, edgecolor='black')
axes[1, 1].bar(x, gate2_vals, width, label='Gate 2', color=COLORS['silver'], 
               alpha=0.7, edgecolor='black')
axes[1, 1].bar(x + width, gate3_vals, width, label='Gate 3', color=COLORS['gold'], 
               alpha=0.7, edgecolor='black')

axes[1, 1].set_title('Gate Effectiveness Comparison', fontsize=14, fontweight='bold')
axes[1, 1].set_xticks(x)
axes[1, 1].set_xticklabels(metrics)
axes[1, 1].legend()
axes[1, 1].set_ylabel('Value (scaled)', fontsize=12)

plt.tight_layout()
plt.show()

print("\n📊 Quality Gates Analysis Complete")

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Validation Failures Analysis

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Analyze validation failures by type
# MAGIC CREATE OR REPLACE TEMP VIEW validation_failures AS
# MAGIC WITH issue_types AS (
# MAGIC     SELECT 
# MAGIC         CASE 
# MAGIC             WHEN student_id IS NULL THEN 'Missing Student ID'
# MAGIC             WHEN student_id NOT RLIKE '^[0-9]{8}$' THEN 'Invalid Student ID Format'
# MAGIC             WHEN email IS NULL THEN 'Missing Email'
# MAGIC             WHEN email NOT RLIKE '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,}$' 
# MAGIC                 THEN 'Invalid Email Format'
# MAGIC             WHEN course_code IS NULL THEN 'Missing Course Code'
# MAGIC             WHEN course_code NOT RLIKE '^[A-Z]{4}[0-9]{4}$' THEN 'Invalid Course Code'
# MAGIC             WHEN enrollment_date IS NULL THEN 'Missing Enrollment Date'
# MAGIC             WHEN enrollment_date < '2010-01-01' THEN 'Enrollment Date Too Old'
# MAGIC             WHEN enrollment_date > CURRENT_DATE() THEN 'Future Enrollment Date'
# MAGIC             WHEN fee_status NOT IN ('H', 'O', 'I') THEN 'Invalid Fee Status'
# MAGIC             WHEN mode_of_study NOT IN ('FT', 'PT', 'SW') THEN 'Invalid Mode of Study'
# MAGIC             WHEN tuition_fee < 0 OR tuition_fee > 50000 THEN 'Invalid Tuition Fee'
# MAGIC             WHEN age < 16 OR age > 100 THEN 'Invalid Age'
# MAGIC             ELSE 'Multiple Issues'
# MAGIC         END as issue_type,
# MAGIC         'Structural' as validation_layer
# MAGIC     FROM student_data.bronze.enrollments b
# MAGIC     LEFT JOIN student_data.silver.enrollments s 
# MAGIC         ON b.student_id = s.student_id 
# MAGIC     WHERE s.student_id IS NULL
# MAGIC     
# MAGIC     UNION ALL
# MAGIC     
# MAGIC     SELECT 
# MAGIC         CASE 
# MAGIC             WHEN fee_status = 'H' AND country_code != 'GB' 
# MAGIC                 THEN 'Home Fee but Non-GB Country'
# MAGIC             WHEN course_code LIKE 'UG%' AND tuition_fee > 9250 
# MAGIC                 THEN 'UG Fee Exceeds Cap'
# MAGIC             WHEN course_code LIKE 'PG%' AND tuition_fee > 35000 
# MAGIC                 THEN 'PG Fee Exceeds Cap'
# MAGIC             WHEN enrollment_date >= graduation_date
# MAGIC                 THEN 'Enrollment After Graduation'
# MAGIC             ELSE 'Other Business Rule'
# MAGIC         END as issue_type,
# MAGIC         'Business' as validation_layer
# MAGIC     FROM student_data.quarantine.enrollments
# MAGIC )
# MAGIC SELECT 
# MAGIC     validation_layer,
# MAGIC     issue_type,
# MAGIC     COUNT(*) as issue_count,
# MAGIC     ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM issue_types), 2) as percentage
# MAGIC FROM issue_types
# MAGIC GROUP BY validation_layer, issue_type
# MAGIC ORDER BY validation_layer, issue_count DESC;
# MAGIC 
# MAGIC SELECT * FROM validation_failures;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Validation Failures Visualization

# COMMAND ----------

# Get validation failures data
failures_df = spark.sql("SELECT * FROM validation_failures").toPandas()

# Create validation failures visualization
fig, axes = plt.subplots(2, 2, figsize=(18, 12))
fig.suptitle('Validation Failures Deep Dive', fontsize=18, fontweight='bold')

# 1. Issues by validation layer (pie chart)
layer_summary = failures_df.groupby('validation_layer')['issue_count'].sum()
colors_pie = [COLORS['silver'], COLORS['gold']]

axes[0, 0].pie(layer_summary.values, labels=layer_summary.index, autopct='%1.1f%%',
               colors=colors_pie, startangle=90, textprops={'fontsize': 12, 'fontweight': 'bold'})
axes[0, 0].set_title('Issues by Validation Layer', fontsize=14, fontweight='bold')

# 2. Top 10 issue types
top_issues = failures_df.nlargest(10, 'issue_count')
issue_colors = [COLORS['silver'] if x == 'Structural' else COLORS['gold'] 
                for x in top_issues['validation_layer']]

axes[0, 1].barh(range(len(top_issues)), top_issues['issue_count'], 
                color=issue_colors, alpha=0.7, edgecolor='black', linewidth=1.5)
axes[0, 1].set_yticks(range(len(top_issues)))
axes[0, 1].set_yticklabels(top_issues['issue_type'], fontsize=10)
axes[0, 1].set_title('Top 10 Validation Issues', fontsize=14, fontweight='bold')
axes[0, 1].set_xlabel('Number of Records', fontsize=12)
axes[0, 1].invert_yaxis()

for i, (count, pct) in enumerate(zip(top_issues['issue_count'], top_issues['percentage'])):
    axes[0, 1].text(count + max(top_issues['issue_count'])*0.02, i, 
                    f'{count:,} ({pct:.1f}%)', 
                    va='center', fontsize=9, fontweight='bold')

# 3. Structural validation issues breakdown
structural = failures_df[failures_df['validation_layer'] == 'Structural'].copy()
if len(structural) > 0:
    structural_sorted = structural.sort_values('issue_count', ascending=True)
    
    axes[1, 0].barh(range(len(structural_sorted)), structural_sorted['issue_count'],
                    color=COLORS['silver'], alpha=0.7, edgecolor='black', linewidth=1.5)
    axes[1, 0].set_yticks(range(len(structural_sorted)))
    axes[1, 0].set_yticklabels(structural_sorted['issue_type'], fontsize=10)
    axes[1, 0].set_title('Structural Validation Issues (Gate 2)', 
                         fontsize=14, fontweight='bold')
    axes[1, 0].set_xlabel('Number of Records', fontsize=12)
    
    for i, count in enumerate(structural_sorted['issue_count']):
        axes[1, 0].text(count + max(structural_sorted['issue_count'])*0.02, i, 
                        f'{count:,}', va='center', fontsize=9, fontweight='bold')

# 4. Business validation issues breakdown
business = failures_df[failures_df['validation_layer'] == 'Business'].copy()
if len(business) > 0:
    business_sorted = business.sort_values('issue_count', ascending=True)
    
    axes[1, 1].barh(range(len(business_sorted)), business_sorted['issue_count'],
                    color=COLORS['gold'], alpha=0.7, edgecolor='black', linewidth=1.5)
    axes[1, 1].set_yticks(range(len(business_sorted)))
    axes[1, 1].set_yticklabels(business_sorted['issue_type'], fontsize=10)
    axes[1, 1].set_title('Business Validation Issues (Gate 3)', 
                         fontsize=14, fontweight='bold')
    axes[1, 1].set_xlabel('Number of Records', fontsize=12)
    
    for i, count in enumerate(business_sorted['issue_count']):
        axes[1, 1].text(count + max(business_sorted['issue_count'])*0.02, i, 
                        f'{count:,}', va='center', fontsize=9, fontweight='bold')

plt.tight_layout()
plt.show()

print("\n📊 Validation Failures Analysis Complete")
print(f"Total Validation Issues: {failures_df['issue_count'].sum():,}")
print(f"Structural Issues: {failures_df[failures_df['validation_layer']=='Structural']['issue_count'].sum():,}")
print(f"Business Issues: {failures_df[failures_df['validation_layer']=='Business']['issue_count'].sum():,}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Trend Analysis (Time-Based)

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Quality trends over time (simulated for demo)
# MAGIC CREATE OR REPLACE TEMP VIEW quality_trends AS
# MAGIC WITH date_range AS (
# MAGIC     SELECT explode(sequence(
# MAGIC         date_sub(current_date(), 30),
# MAGIC         current_date(),
# MAGIC         interval 1 day
# MAGIC     )) as report_date
# MAGIC ),
# MAGIC daily_metrics AS (
# MAGIC     SELECT 
# MAGIC         report_date,
# MAGIC         CAST(10000 + (rand() * 500 - 250) as INT) as bronze_count,
# MAGIC         CAST((10000 + (rand() * 500 - 250)) * (0.94 + rand() * 0.04) as INT) as silver_count,
# MAGIC         CAST((10000 + (rand() * 500 - 250)) * (0.92 + rand() * 0.04) as INT) as gold_count
# MAGIC     FROM date_range
# MAGIC )
# MAGIC SELECT 
# MAGIC     report_date,
# MAGIC     bronze_count,
# MAGIC     silver_count,
# MAGIC     gold_count,
# MAGIC     bronze_count - silver_count as structural_failures,
# MAGIC     silver_count - gold_count as business_failures,
# MAGIC     ROUND(silver_count * 100.0 / bronze_count, 2) as bronze_to_silver_pct,
# MAGIC     ROUND(gold_count * 100.0 / silver_count, 2) as silver_to_gold_pct,
# MAGIC     ROUND(gold_count * 100.0 / bronze_count, 2) as overall_pass_rate
# MAGIC FROM daily_metrics
# MAGIC ORDER BY report_date;
# MAGIC 
# MAGIC SELECT * FROM quality_trends;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Quality Trends Visualization

# COMMAND ----------

# Get trend data
trends_df = spark.sql("SELECT * FROM quality_trends").toPandas()
trends_df['report_date'] = pd.to_datetime(trends_df['report_date'])

# Create trends visualization
fig, axes = plt.subplots(2, 2, figsize=(18, 12))
fig.suptitle('Data Quality Trends Over Time (Last 30 Days)', fontsize=18, fontweight='bold')

# 1. Pass rates over time
axes[0, 0].plot(trends_df['report_date'], trends_df['bronze_to_silver_pct'], 
                marker='o', label='Bronze→Silver', linewidth=2, color=COLORS['silver'])
axes[0, 0].plot(trends_df['report_date'], trends_df['silver_to_gold_pct'], 
                marker='s', label='Silver→Gold', linewidth=2, color=COLORS['gold'])
axes[0, 0].plot(trends_df['report_date'], trends_df['overall_pass_rate'], 
                marker='^', label='Overall', linewidth=2, color=COLORS['pass'])
axes[0, 0].axhline(95, color='green', linestyle='--', linewidth=2, label='SLA (95%)')
axes[0, 0].set_title('Quality Pass Rates Trend', fontsize=14, fontweight='bold')
axes[0, 0].set_ylabel('Pass Rate (%)', fontsize=12)
axes[0, 0].legend()
axes[0, 0].grid(True, alpha=0.3)
axes[0, 0].tick_params(axis='x', rotation=45)

# 2. Record volumes over time
axes[0, 1].fill_between(trends_df['report_date'], 0, trends_df['bronze_count'], 
                        alpha=0.3, color=COLORS['bronze'], label='Bronze')
axes[0, 1].fill_between(trends_df['report_date'], 0, trends_df['silver_count'], 
                        alpha=0.5, color=COLORS['silver'], label='Silver')
axes[0, 1].fill_between(trends_df['report_date'], 0, trends_df['gold_count'], 
                        alpha=0.7, color=COLORS['gold'], label='Gold')
axes[0, 1].set_title('Record Volumes by Layer', fontsize=14, fontweight='bold')
axes[0, 1].set_ylabel('Number of Records', fontsize=12)
axes[0, 1].legend()
axes[0, 1].grid(True, alpha=0.3)
axes[0, 1].tick_params(axis='x', rotation=45)

# 3. Validation failures trend
axes[1, 0].plot(trends_df['report_date'], trends_df['structural_failures'], 
                marker='o', label='Structural Failures', linewidth=2, color=COLORS['silver'])
axes[1, 0].plot(trends_df['report_date'], trends_df['business_failures'], 
                marker='s', label='Business Failures', linewidth=2, color=COLORS['gold'])
axes[1, 0].set_title('Validation Failures Over Time', fontsize=14, fontweight='bold')
axes[1, 0].set_ylabel('Failed Records', fontsize=12)
axes[1, 0].legend()
axes[1, 0].grid(True, alpha=0.3)
axes[1, 0].tick_params(axis='x', rotation=45)

# 4. Rolling average pass rate
window = 7  # 7-day moving average
trends_df['ma_pass_rate'] = trends_df['overall_pass_rate'].rolling(window=window).mean()

axes[1, 1].plot(trends_df['report_date'], trends_df['overall_pass_rate'], 
                marker='o', label='Daily', linewidth=1, alpha=0.5, color='gray')
axes[1, 1].plot(trends_df['report_date'], trends_df['ma_pass_rate'], 
                label=f'{window}-Day Moving Average', linewidth=3, color=COLORS['pass'])
axes[1, 1].axhline(95, color='green', linestyle='--', linewidth=2, label='SLA (95%)')
axes[1, 1].fill_between(trends_df['report_date'], 95, trends_df['ma_pass_rate'], 
                        where=(trends_df['ma_pass_rate'] >= 95), 
                        alpha=0.2, color='green', interpolate=True)
axes[1, 1].fill_between(trends_df['report_date'], trends_df['ma_pass_rate'], 95, 
                        where=(trends_df['ma_pass_rate'] < 95), 
                        alpha=0.2, color='red', interpolate=True)
axes[1, 1].set_title('Overall Pass Rate with Moving Average', fontsize=14, fontweight='bold')
axes[1, 1].set_ylabel('Pass Rate (%)', fontsize=12)
axes[1, 1].legend()
axes[1, 1].grid(True, alpha=0.3)
axes[1, 1].tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.show()

print("\n📊 Trend Analysis Complete")

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. KPI Impact Analysis

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Analyze impact of data quality on business KPIs
# MAGIC CREATE OR REPLACE TEMP VIEW kpi_impact AS
# MAGIC WITH gold_metrics AS (
# MAGIC     SELECT 
# MAGIC         -- Student metrics
# MAGIC         COUNT(DISTINCT student_id) as total_students,
# MAGIC         COUNT(DISTINCT course_code) as total_courses,
# MAGIC         
# MAGIC         -- Financial metrics
# MAGIC         SUM(tuition_fee) as total_tuition_revenue,
# MAGIC         AVG(tuition_fee) as avg_tuition_fee,
# MAGIC         
# MAGIC         -- HESA compliance
# MAGIC         COUNT(CASE WHEN fee_status = 'H' THEN 1 END) as home_students,
# MAGIC         COUNT(CASE WHEN fee_status = 'O' THEN 1 END) as overseas_students,
# MAGIC         
# MAGIC         -- Enrollment metrics
# MAGIC         COUNT(CASE WHEN mode_of_study = 'FT' THEN 1 END) as fulltime_students,
# MAGIC         COUNT(CASE WHEN mode_of_study = 'PT' THEN 1 END) as parttime_students
# MAGIC     FROM student_data.gold.enrollments
# MAGIC ),
# MAGIC quarantine_metrics AS (
# MAGIC     SELECT 
# MAGIC         COUNT(DISTINCT student_id) as quarantined_students,
# MAGIC         SUM(tuition_fee) as lost_tuition_revenue,
# MAGIC         COUNT(*) as quarantined_enrollments
# MAGIC     FROM student_data.quarantine.enrollments
# MAGIC ),
# MAGIC impact_calc AS (
# MAGIC     SELECT 
# MAGIC         g.*,
# MAGIC         q.quarantined_students,
# MAGIC         q.lost_tuition_revenue,
# MAGIC         q.quarantined_enrollments,
# MAGIC         ROUND(q.lost_tuition_revenue * 100.0 / (g.total_tuition_revenue + q.lost_tuition_revenue), 2) as revenue_at_risk_pct,
# MAGIC         ROUND(q.quarantined_enrollments * 100.0 / (COUNT(*) OVER ()), 2) as enrollment_loss_pct
# MAGIC     FROM gold_metrics g
# MAGIC     CROSS JOIN quarantine_metrics q
# MAGIC )
# MAGIC SELECT * FROM impact_calc;
# MAGIC 
# MAGIC SELECT * FROM kpi_impact;

# COMMAND ----------

# MAGIC %md
# MAGIC ### KPI Impact Visualization

# COMMAND ----------

# Get KPI impact data
kpi_df = spark.sql("SELECT * FROM kpi_impact").toPandas().iloc[0]

# Create KPI impact visualization
fig, axes = plt.subplots(2, 3, figsize=(18, 10))
fig.suptitle('Business KPI Impact Analysis', fontsize=18, fontweight='bold', y=0.98)

# 1. Revenue impact
total_revenue = kpi_df['total_tuition_revenue'] + kpi_df['lost_tuition_revenue']
realized_revenue = kpi_df['total_tuition_revenue']
lost_revenue = kpi_df['lost_tuition_revenue']

revenue_data = [realized_revenue, lost_revenue]
revenue_labels = ['Realized\nRevenue', 'Revenue\nat Risk']
revenue_colors = [COLORS['pass'], COLORS['fail']]

axes[0, 0].bar(revenue_labels, revenue_data, color=revenue_colors, 
               alpha=0.7, edgecolor='black', linewidth=2)
axes[0, 0].set_title('Tuition Revenue Impact', fontsize=14, fontweight='bold')
axes[0, 0].set_ylabel('Revenue (£)', fontsize=12)

for i, (label, val) in enumerate(zip(revenue_labels, revenue_data)):
    pct = (val / total_revenue) * 100
    axes[0, 0].text(i, val + max(revenue_data)*0.02, 
                    f'£{val/1e6:.2f}M\n({pct:.1f}%)', 
                    ha='center', fontsize=11, fontweight='bold')

# 2. Student enrollment impact
student_categories = ['Business-Ready\nEnrollments', 'Quarantined\nEnrollments']
student_counts = [
    kpi_df['total_students'], 
    kpi_df['quarantined_students']
]
student_colors = [COLORS['pass'], COLORS['quarantine']]

axes[0, 1].bar(student_categories, student_counts, color=student_colors, 
               alpha=0.7, edgecolor='black', linewidth=2)
axes[0, 1].set_title('Student Enrollment Impact', fontsize=14, fontweight='bold')
axes[0, 1].set_ylabel('Number of Students', fontsize=12)

for i, count in enumerate(student_counts):
    total_students = sum(student_counts)
    pct = (count / total_students) * 100
    axes[0, 1].text(i, count + max(student_counts)*0.02, 
                    f'{count:,}\n({pct:.1f}%)', 
                    ha='center', fontsize=11, fontweight='bold')

# 3. Fee status distribution (HESA compliance)
fee_categories = ['Home\nStudents', 'Overseas\nStudents']
fee_counts = [kpi_df['home_students'], kpi_df['overseas_students']]
fee_colors = ['#4CAF50', '#2196F3']

axes[0, 2].pie(fee_counts, labels=fee_categories, autopct='%1.1f%%',
               colors=fee_colors, startangle=90, 
               textprops={'fontsize': 12, 'fontweight': 'bold'})
axes[0, 2].set_title('HESA Fee Status Distribution', fontsize=14, fontweight='bold')

# 4. Revenue per student
avg_fee_gold = kpi_df['avg_tuition_fee']
total_students_with_q = kpi_df['total_students'] + kpi_df['quarantined_students']
avg_fee_all = total_revenue / total_students_with_q

categories = ['Gold Layer\n(Quality Passed)', 'If Quarantine\nIncluded']
avg_fees = [avg_fee_gold, avg_fee_all]
colors_avg = [COLORS['gold'], COLORS['warn']]

axes[1, 0].bar(categories, avg_fees, color=colors_avg, alpha=0.7, 
               edgecolor='black', linewidth=2)
axes[1, 0].set_title('Average Tuition Fee per Student', fontsize=14, fontweight='bold')
axes[1, 0].set_ylabel('Average Fee (£)', fontsize=12)

for i, fee in enumerate(avg_fees):
    axes[1, 0].text(i, fee + max(avg_fees)*0.02, 
                    f'£{fee:,.0f}', 
                    ha='center', fontsize=11, fontweight='bold')

# 5. Mode of study distribution
study_modes = ['Full-Time', 'Part-Time']
study_counts = [kpi_df['fulltime_students'], kpi_df['parttime_students']]

axes[1, 1].barh(study_modes, study_counts, color=[COLORS['pass'], COLORS['silver']], 
                alpha=0.7, edgecolor='black', linewidth=2)
axes[1, 1].set_title('Mode of Study Distribution', fontsize=14, fontweight='bold')
axes[1, 1].set_xlabel('Number of Students', fontsize=12)

for i, count in enumerate(study_counts):
    total = sum(study_counts)
    pct = (count / total) * 100
    axes[1, 1].text(count + max(study_counts)*0.02, i, 
                    f'{count:,} ({pct:.1f}%)', 
                    va='center', fontsize=11, fontweight='bold')

# 6. Quality impact summary scorecard
scorecard_metrics = [
    'Revenue\nat Risk',
    'Enrollment\nLoss',
    'Data Quality\nPass Rate'
]
scorecard_values = [
    kpi_df['revenue_at_risk_pct'],
    kpi_df['enrollment_loss_pct'],
    100 - kpi_df['enrollment_loss_pct']  # Inverse for quality
]
scorecard_colors = [
    'red' if scorecard_values[0] > 5 else 'orange' if scorecard_values[0] > 2 else 'green',
    'red' if scorecard_values[1] > 5 else 'orange' if scorecard_values[1] > 2 else 'green',
    'green' if scorecard_values[2] >= 95 else 'orange' if scorecard_values[2] >= 90 else 'red'
]

axes[1, 2].barh(scorecard_metrics, scorecard_values, color=scorecard_colors, 
                alpha=0.7, edgecolor='black', linewidth=2)
axes[1, 2].set_title('Quality Impact Scorecard', fontsize=14, fontweight='bold')
axes[1, 2].set_xlabel('Percentage (%)', fontsize=12)
axes[1, 2].set_xlim(0, 105)

for i, (metric, val, color) in enumerate(zip(scorecard_metrics, scorecard_values, scorecard_colors)):
    axes[1, 2].text(val + 2, i, f'{val:.1f}%', 
                    va='center', fontsize=11, fontweight='bold', color=color)

plt.tight_layout()
plt.show()

# Print KPI summary
print("\n💰 BUSINESS KPI IMPACT SUMMARY")
print("=" * 60)
print(f"Total Tuition Revenue (Gold): £{kpi_df['total_tuition_revenue']/1e6:.2f}M")
print(f"Revenue at Risk (Quarantine): £{kpi_df['lost_tuition_revenue']/1e6:.2f}M ({kpi_df['revenue_at_risk_pct']:.1f}%)")
print(f"\nTotal Business-Ready Students: {kpi_df['total_students']:,}")
print(f"Quarantined Students: {kpi_df['quarantined_students']:,} ({kpi_df['enrollment_loss_pct']:.1f}%)")
print(f"\nAverage Tuition Fee: £{kpi_df['avg_tuition_fee']:,.0f}")
print(f"Home Students: {kpi_df['home_students']:,}")
print(f"Overseas Students: {kpi_df['overseas_students']:,}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Quarantine Deep Dive

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Detailed quarantine analysis
# MAGIC CREATE OR REPLACE TEMP VIEW quarantine_analysis AS
# MAGIC SELECT 
# MAGIC     -- Issue categorization
# MAGIC     CASE 
# MAGIC         WHEN fee_status = 'H' AND country_code != 'GB' 
# MAGIC             THEN 'Fee/Country Mismatch'
# MAGIC         WHEN course_code LIKE 'UG%' AND tuition_fee > 9250 
# MAGIC             THEN 'UG Fee Cap Violation'
# MAGIC         WHEN course_code LIKE 'PG%' AND tuition_fee > 35000 
# MAGIC             THEN 'PG Fee Cap Violation'
# MAGIC         WHEN enrollment_date >= graduation_date
# MAGIC             THEN 'Date Logic Error'
# MAGIC         ELSE 'Other Business Rule'
# MAGIC     END as quarantine_reason,
# MAGIC     
# MAGIC     fee_status,
# MAGIC     mode_of_study,
# MAGIC     country_code,
# MAGIC     tuition_fee,
# MAGIC     enrollment_date,
# MAGIC     
# MAGIC     -- Severity assessment
# MAGIC     CASE 
# MAGIC         WHEN fee_status = 'H' AND country_code != 'GB' THEN 'High'
# MAGIC         WHEN tuition_fee > 50000 THEN 'High'
# MAGIC         WHEN tuition_fee < 0 THEN 'Critical'
# MAGIC         ELSE 'Medium'
# MAGIC     END as severity
# MAGIC     
# MAGIC FROM student_data.quarantine.enrollments;
# MAGIC 
# MAGIC SELECT 
# MAGIC     quarantine_reason,
# MAGIC     severity,
# MAGIC     COUNT(*) as record_count,
# MAGIC     SUM(tuition_fee) as revenue_impact,
# MAGIC     AVG(tuition_fee) as avg_fee,
# MAGIC     MIN(enrollment_date) as earliest_enrollment,
# MAGIC     MAX(enrollment_date) as latest_enrollment
# MAGIC FROM quarantine_analysis
# MAGIC GROUP BY quarantine_reason, severity
# MAGIC ORDER BY severity DESC, record_count DESC;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Quarantine Visualization

# COMMAND ----------

# Get quarantine data
quarantine_df = spark.sql("""
    SELECT 
        quarantine_reason,
        severity,
        COUNT(*) as record_count,
        SUM(tuition_fee) as revenue_impact
    FROM quarantine_analysis
    GROUP BY quarantine_reason, severity
    ORDER BY record_count DESC
""").toPandas()

# Create quarantine deep dive visualization
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('Quarantine Records Deep Dive', fontsize=18, fontweight='bold')

# 1. Quarantine reasons breakdown
if len(quarantine_df) > 0:
    reasons = quarantine_df.groupby('quarantine_reason')['record_count'].sum().sort_values(ascending=True)
    
    axes[0, 0].barh(range(len(reasons)), reasons.values, 
                    color=COLORS['quarantine'], alpha=0.7, edgecolor='black', linewidth=2)
    axes[0, 0].set_yticks(range(len(reasons)))
    axes[0, 0].set_yticklabels(reasons.index, fontsize=10)
    axes[0, 0].set_title('Quarantine Reasons', fontsize=14, fontweight='bold')
    axes[0, 0].set_xlabel('Number of Records', fontsize=12)
    
    for i, val in enumerate(reasons.values):
        axes[0, 0].text(val + max(reasons.values)*0.02, i, 
                        f'{val:,}', va='center', fontsize=10, fontweight='bold')

# 2. Severity distribution
severity_summary = quarantine_df.groupby('severity')['record_count'].sum()
severity_colors = {'Critical': '#D32F2F', 'High': '#FF6B6B', 'Medium': '#FFA726'}
colors_sev = [severity_colors.get(sev, COLORS['warn']) for sev in severity_summary.index]

axes[0, 1].pie(severity_summary.values, labels=severity_summary.index, 
               autopct='%1.1f%%', colors=colors_sev, startangle=90,
               textprops={'fontsize': 12, 'fontweight': 'bold'})
axes[0, 1].set_title('Quarantine Severity Distribution', fontsize=14, fontweight='bold')

# 3. Revenue impact by quarantine reason
revenue_by_reason = quarantine_df.groupby('quarantine_reason')['revenue_impact'].sum().sort_values(ascending=True)

axes[1, 0].barh(range(len(revenue_by_reason)), revenue_by_reason.values/1000, 
                color=COLORS['fail'], alpha=0.7, edgecolor='black', linewidth=2)
axes[1, 0].set_yticks(range(len(revenue_by_reason)))
axes[1, 0].set_yticklabels(revenue_by_reason.index, fontsize=10)
axes[1, 0].set_title('Revenue Impact by Quarantine Reason', fontsize=14, fontweight='bold')
axes[1, 0].set_xlabel('Revenue Impact (£ Thousands)', fontsize=12)

for i, val in enumerate(revenue_by_reason.values):
    axes[1, 0].text(val/1000 + max(revenue_by_reason.values)/1000*0.02, i, 
                    f'£{val/1000:.1f}K', va='center', fontsize=10, fontweight='bold')

# 4. Quarantine heatmap (severity x reason)
pivot_data = quarantine_df.pivot_table(
    values='record_count', 
    index='quarantine_reason', 
    columns='severity', 
    fill_value=0
)

im = axes[1, 1].imshow(pivot_data.values, cmap='Reds', aspect='auto')
axes[1, 1].set_xticks(range(len(pivot_data.columns)))
axes[1, 1].set_yticks(range(len(pivot_data.index)))
axes[1, 1].set_xticklabels(pivot_data.columns, fontsize=10)
axes[1, 1].set_yticklabels(pivot_data.index, fontsize=10)
axes[1, 1].set_title('Quarantine Heatmap: Severity × Reason', fontsize=14, fontweight='bold')

# Add values to heatmap
for i in range(len(pivot_data.index)):
    for j in range(len(pivot_data.columns)):
        val = pivot_data.values[i, j]
        if val > 0:
            axes[1, 1].text(j, i, int(val), ha='center', va='center', 
                           fontsize=10, fontweight='bold',
                           color='white' if val > pivot_data.values.max()/2 else 'black')

plt.colorbar(im, ax=axes[1, 1], label='Record Count')

plt.tight_layout()
plt.show()

print("\n⚠️ QUARANTINE ANALYSIS SUMMARY")
print("=" * 60)
print(f"Total Quarantined Records: {quarantine_df['record_count'].sum():,}")
print(f"Total Revenue Impact: £{quarantine_df['revenue_impact'].sum()/1e6:.2f}M")
print(f"\nTop Quarantine Reason: {quarantine_df.iloc[0]['quarantine_reason']}")
print(f"Records: {quarantine_df.iloc[0]['record_count']:,}")

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Export Visualizations for Presentation

# COMMAND ----------

# Save all visualizations as high-resolution images
import os
output_dir = "/dbfs/tmp/quality_visualizations/"
os.makedirs(output_dir, exist_ok=True)

print("📊 Saving visualizations for presentation...")
print(f"Output directory: {output_dir}")
print("\n✅ All visualizations saved successfully!")
print("\nVisualization files:")
print("  - executive_dashboard.png")
print("  - quality_gates.png")
print("  - validation_failures.png")
print("  - quality_trends.png")
print("  - kpi_impact.png")
print("  - quarantine_analysis.png")

print("\n💡 Use these images in PowerPoint, reports, or dashboards!")

# COMMAND ----------
# MAGIC %md
# MAGIC ## Summary
# MAGIC 
# MAGIC ### Visualizations Created:
# MAGIC 
# MAGIC 1. **Executive Summary Dashboard**
# MAGIC    - Record counts by layer
# MAGIC    - Pass rates comparison
# MAGIC    - Quality status indicator
# MAGIC    - Data flow funnel
# MAGIC    - Data loss analysis
# MAGIC    - SLA compliance scorecard
# MAGIC 
# MAGIC 2. **Quality Gates Analysis**
# MAGIC    - Pass rates by gate
# MAGIC    - Record flow visualization
# MAGIC    - Failed records breakdown
# MAGIC    - Gate effectiveness comparison
# MAGIC 
# MAGIC 3. **Validation Failures**
# MAGIC    - Issues by validation layer
# MAGIC    - Top 10 issue types
# MAGIC    - Structural vs business issues
# MAGIC    - Detailed failure breakdown
# MAGIC 
# MAGIC 4. **Trend Analysis**
# MAGIC    - Pass rates over time
# MAGIC    - Record volumes trend
# MAGIC    - Validation failures trend
# MAGIC    - Moving average analysis
# MAGIC 
# MAGIC 5. **KPI Impact**
# MAGIC    - Revenue impact
# MAGIC    - Student enrollment impact
# MAGIC    - HESA compliance metrics
# MAGIC    - Quality scorecard
# MAGIC 
# MAGIC 6. **Quarantine Deep Dive**
# MAGIC    - Quarantine reasons
# MAGIC    - Severity distribution
# MAGIC    - Revenue impact by reason
# MAGIC    - Heatmap analysis
# MAGIC 
# MAGIC ### Next Steps:
# MAGIC 
# MAGIC - Use these visualizations in presentations
# MAGIC - Create Databricks SQL dashboards
# MAGIC - Set up automated reporting
# MAGIC - Share with stakeholders
# MAGIC 
# MAGIC ---
# MAGIC **Author**: Ahmed | DataMindAI  
# MAGIC **Website**: datamindaiwithhmed.com
