# Student Data Quality & Validation Framework for Databricks

A production-ready data quality framework for student enrollment data in Databricks, implementing the Medallion Architecture (Bronze → Silver → Gold) with comprehensive quality gates and expectations.

![Databricks](https://img.shields.io/badge/Databricks-FF3621?style=flat&logo=databricks&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat&logo=python&logoColor=white)
![Delta Lake](https://img.shields.io/badge/Delta_Lake-003366?style=flat)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 🎯 Overview

This framework demonstrates best practices for data quality and validation in higher education student data systems, with special focus on UK universities and HESA compliance. It can be adapted for any student information system.

### Key Features

- ✅ **Three Quality Gates**: Progressive validation from Bronze → Silver → Gold
- ✅ **Six Quality Dimensions**: Accuracy, Completeness, Consistency, Timeliness, Validity, Uniqueness
- ✅ **Data Contracts**: Explicit agreements between producers and consumers
- ✅ **Quarantine Pattern**: Isolate invalid records without data loss
- ✅ **Centralized Rules**: Reusable quality rules catalog
- ✅ **Metrics Dashboard**: Real-time quality monitoring
- ✅ **HESA Compliance**: UK higher education reporting standards

## 📁 Project Structure

```
student-data-quality-framework/
├── README.md                           # This file
├── setup/
│   ├── install_requirements.sh         # Setup script for Databricks
│   └── databricks_config.yaml          # Pipeline configuration
├── src/
│   ├── bronze/
│   │   └── ingest_student_data.py     # Bronze layer: Raw ingestion
│   ├── silver/
│   │   └── validate_student_data.py   # Silver layer: Structural validation
│   ├── gold/
│   │   └── business_ready_data.py     # Gold layer: Business validation
│   └── utils/
│       ├── quality_rules.py            # Centralized quality rules
│       └── expectations_helper.py      # Helper functions
├── data/
│   └── sample_data_generator.py        # Generate sample student data
├── tests/
│   └── test_quality_rules.py          # Unit tests
├── docs/
│   ├── IMPLEMENTATION_GUIDE.md         # Step-by-step guide
│   ├── QUALITY_DIMENSIONS.md           # Quality dimensions explained
│   └── TROUBLESHOOTING.md              # Common issues and solutions
├── notebooks/
│   └── demo_pipeline.py                # Interactive demo notebook
└── config/
    └── quality_thresholds.yaml         # Quality SLA configuration
```

## 🚀 Quick Start

### Prerequisites

- Databricks workspace (DBR 13.3 LTS or higher)
- Unity Catalog enabled (recommended)
- Python 3.9+
- Access to create catalogs/schemas

### Installation

1. **Clone the repository**:
```bash
git clone https://github.com/yourusername/student-data-quality-framework.git
cd student-data-quality-framework
```

2. **Upload to Databricks**:
   - Using Databricks CLI:
     ```bash
     databricks workspace import_dir . /Workspace/student-data-quality
     ```
   - Or use the Databricks UI: Workspace → Import → Directory

3. **Create required catalog and schemas**:
```sql
CREATE CATALOG IF NOT EXISTS student_data;
CREATE SCHEMA IF NOT EXISTS student_data.bronze;
CREATE SCHEMA IF NOT EXISTS student_data.silver;
CREATE SCHEMA IF NOT EXISTS student_data.gold;
CREATE SCHEMA IF NOT EXISTS student_data.quarantine;
```

4. **Generate sample data**:
```python
%run ./data/sample_data_generator
```

5. **Run the demo pipeline**:
```python
%run ./notebooks/demo_pipeline
```

## 📊 Data Quality Framework

### Quality Gates Architecture

```
SOURCE → [Gate 1] → BRONZE → [Gate 2] → SILVER → [Gate 3] → GOLD
         Technical          Structural         Business
```

| Gate | Layer Transition | Focus | Action | Pass Rate SLA |
|------|-----------------|-------|--------|---------------|
| **Gate 1** | Source → Bronze | Can we read it? | WARN | 100% |
| **Gate 2** | Bronze → Silver | Right shape? | DROP | 95% |
| **Gate 3** | Silver → Gold | Makes business sense? | FAIL | 98% |

### Quality Dimensions

1. **Accuracy**: Data correctly represents reality
2. **Completeness**: All required fields are populated
3. **Consistency**: Data is uniform across systems
4. **Timeliness**: Data is current and available when needed
5. **Validity**: Data conforms to defined formats and rules
6. **Uniqueness**: No unintended duplicates

## 💡 Usage Examples

### Example 1: Bronze Layer - Technical Validation

```python
from pyspark import pipelines as dp
from src.utils.quality_rules import TechnicalValidationRules

@dp.table(name="bronze_student_enrollments")
@dp.expect_all(TechnicalValidationRules.get_rules())
def bronze_layer():
    return (
        spark.readStream
            .format("cloudFiles")
            .option("cloudFiles.format", "json")
            .load("/mnt/student-data/raw/")
    )
```

### Example 2: Silver Layer - Structural Validation

```python
from src.utils.quality_rules import StructuralValidationRules

@dp.table(name="silver_student_enrollments")
@dp.expect_all_or_drop(StructuralValidationRules.get_rules())
def silver_layer():
    return spark.read.table("bronze_student_enrollments")
```

### Example 3: Gold Layer - Business Validation with Quarantine

```python
from src.utils.quality_rules import BusinessValidationRules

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

@dp.table(name="quarantine_enrollments")
def quarantine_layer():
    return spark.read.table("gold_staged").filter("quality_passed = false")
```

## 📈 Quality Monitoring

Query quality metrics from the event log:

```python
quality_metrics = spark.sql("""
    SELECT 
        dataset_name,
        expectation_name,
        SUM(passed_records) as passed,
        SUM(failed_records) as failed,
        ROUND(SUM(passed_records) * 100.0 / 
              (SUM(passed_records) + SUM(failed_records)), 2) as pass_rate
    FROM event_log
    WHERE dataset_name LIKE '%student%'
    GROUP BY dataset_name, expectation_name
    ORDER BY pass_rate ASC
""")
display(quality_metrics)
```

## 🔧 Configuration

Edit `config/quality_thresholds.yaml` to adjust quality SLAs:

```yaml
quality_sla:
  bronze_pass_rate: 100  # All records ingested
  silver_pass_rate: 95   # 95% structurally valid
  gold_pass_rate: 98     # 98% business-ready

expectations:
  warn_threshold: 90     # Warn if below 90%
  fail_threshold: 80     # Fail pipeline if below 80%
```

## 🎓 Use Cases

### UK Universities (HESA Reporting)
- Student enrollment data validation
- Fee status verification (Home/Overseas/Islands)
- Mode of study compliance (Full-time/Part-time/Sandwich)
- UCAS data integration

### US Colleges (IPEDS Reporting)
- Student enrollment validation
- Financial aid data quality
- Degree completion tracking

### General Student Information Systems
- Admissions data quality
- Course enrollment validation
- Grade data integrity
- Student records management

## 📚 Documentation

- [Implementation Guide](docs/IMPLEMENTATION_GUIDE.md) - Step-by-step setup
- [Quality Dimensions](docs/QUALITY_DIMENSIONS.md) - Detailed explanation
- [Troubleshooting](docs/TROUBLESHOOTING.md) - Common issues

## 🧪 Testing

Run unit tests:

```python
%run ./tests/test_quality_rules
```

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Ahmed | DataMindAI**
- Website: [datamindaiwithhmed.com](https://datamindaiwithhmed.com)
- LinkedIn: [@ahmed](https://linkedin.com/in/yourprofile)
- YouTube: [@DataMindAI](https://youtube.com/@DataMindAI)

## 🙏 Acknowledgments

- Databricks documentation on Delta Live Tables expectations
- UK HESA data standards
- Higher education data quality best practices

## 📞 Support

For questions or issues:
- Open an issue on GitHub
- Email: support@datamindai.com
- LinkedIn: Message me directly

---

**⭐ If you find this framework useful, please star the repository!**
