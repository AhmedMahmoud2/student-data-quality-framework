# Quick Start Guide

## Get Started in 5 Minutes

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/student-data-quality-framework.git
cd student-data-quality-framework
```

### 2. Upload to Databricks
```bash
databricks workspace import_dir . /Workspace/student-data-quality
```

### 3. Create Environment
```sql
CREATE CATALOG IF NOT EXISTS student_data;
CREATE SCHEMA IF NOT EXISTS student_data.bronze;
CREATE SCHEMA IF NOT EXISTS student_data.silver;
CREATE SCHEMA IF NOT EXISTS student_data.gold;
CREATE SCHEMA IF NOT EXISTS student_data.quarantine;
```

### 4. Generate Sample Data
```python
%run ./data/sample_data_generator
generate_sample_data(num_records=10000, issue_rate=0.05)
```

### 5. Run Demo
```python
%run ./notebooks/demo_pipeline
```

## That's It! 🎉

You now have a complete data quality framework running with:
- ✅ Bronze layer with technical validation
- ✅ Silver layer with structural validation
- ✅ Gold layer with business validation
- ✅ Quarantine pattern for invalid records
- ✅ Quality metrics and monitoring

## Next Steps

1. **Customize for Your Data**: Edit `src/utils/quality_rules.py`
2. **Adjust Thresholds**: Modify `config/quality_thresholds.yaml`
3. **Deploy to Production**: Create DLT pipeline in Databricks UI
4. **Set Up Monitoring**: Create alerts and dashboards

## Need Help?

- 📖 [Full Implementation Guide](docs/IMPLEMENTATION_GUIDE.md)
- 🔧 [Troubleshooting](docs/TROUBLESHOOTING.md)
- 💬 [GitHub Issues](https://github.com/yourusername/student-data-quality-framework/issues)

---

**Author**: Ahmed | DataMindAI  
**Website**: datamindaiwithhmed.com
