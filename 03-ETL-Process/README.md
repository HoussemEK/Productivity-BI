# ETL Process - Python

## Tool Choice: Python with Pandas

Python was selected as the ETL tool for this project.

---

## Directory Structure

```
03-ETL-Process/
├── README.md                 # This file
├── ETL-Architecture.md       # Architecture documentation
├── requirements.txt          # Python dependencies
├── etl-scripts/              # All ETL Python scripts
│   ├── config.py             # Configuration and DB connections
│   ├── extract_*.py          # Extraction scripts
│   ├── transform_*.py        # Transformation scripts
│   ├── load_*.py             # Loading scripts
│   └── run_etl_pipeline.py   # Master orchestration script
├── staging/                  # Intermediate CSV files
├── logs/                     # Execution logs
└── quality-reports/          # Data quality reports
```

## Quick Start

```bash
# 1. Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the ETL pipeline
python etl-scripts/run_etl_pipeline.py
```

## Environment Variables

Create a `.env` file in the `etl-scripts` folder:

```env
MONGODB_URI=mongodb://localhost:27017/direction
DW_PATH=../04-Data-Warehouse/direction_dw.db
```
