# Project Direction: Business Intelligence (BI) Implementation

## 📌 Project Overview
The **Project Direction BI Module** is a comprehensive analytics solution designed to visualize user productivity, gamification progress, and goal achievement within the "Direction" MERN application. It uses a modern **ELT (Extract, Load, Transform)** architecture to move data from MongoDB to a dedicated Data Warehouse (SQLite) and visualize it in Power BI.

---

## 🎨 Dashboard Preview

<img src="05-PowerBI/visualizations-design/Dashboard.png" width="800" alt="Productivity Dashboard" />

---

## 📂 Project Structure

The project is organized into 5 folders:

### 1. `01-Documentation`
Contains the planning and definition documents.
*   `Data-Dictionary.md`: Detailed definition of every source field and its analytical relevance.
*   `Business-Questions.md`: The key insights this dashboard answers (e.g., "What is the average task completion rate?").

### 2. `02-Data-Sources`
Handles the raw data extraction from the MERN stack.
*   `raw-data/`: Contains CSV exports from MongoDB (Tasks, Users, Tracks).
*   `scripts/`: Analysis scripts to understand the source schema.
*   **Documentation**: See `02-Data-Sources/README.md` for extraction details.

### 3. `03-ETL-Process`
The core engine of the project. A Python-based pipeline that Extracts data, Transforms it (cleaning, calculating metrics), and Loads it into the warehouse.
*   `etl-scripts/`:
    *   `run_etl_pipeline.py`: **Master script** to run the entire flow.
    *   `extract_*.py`: Connects to MongoDB to pull data.
    *   `transform_*.py`: Uses Pandas to create the Star Schema.
    *   `load_*.py`: Inserts clean data into SQLite.
*   `quality-reports/`: Markdown reports generated after each run showing data health.
*   **Documentation**: See `03-ETL-Process/ETL-Process-Documentation.md`.

### 4. `04-Data-Warehouse`
The destination storage for analytical data.
*   `direction_dw.db`: The **SQLite Database** file (Star Schema).
*   `sql-scripts/`: DDL (Data Definition Language) files used to create the schema.
*   `Data-Warehouse-Schema.md`: Detailed documentation of the Fact and Dimension tables.

### 5. `05-PowerBI`
The visualization layer.
*   `Productivity-Dashboard.pbix`: The source Power BI file.
*   `dax-measures/`: Documentation of all calculations (Verification of KPIs).
*   `visualizations-design/`: Wireframes and layout guides.
*   `publishing-guide.md`: Steps to publish the report to the web.

---

## 🚀 How to Run the ETL Pipeline

To refresh the data from the live application to the dashboard:

1.  **Navigate** to the ETL directory:
    ```bash
    cd "03-ETL-Process\etl-scripts"
    ```
2.  **Run** the pipeline:
    ```bash
    python run_etl_pipeline.py
    ```
    *   *Optional arguments*: `--extract`, `--transform`, `--load` (defaults to running all).
3.  **Check** the output:
    *   It will create a new report in `03-ETL-Process/quality-reports/`.

---

## 🌐 MERN Integration

The Power BI dashboard is embedded directly into the React client.

*   **Component**: `client/src/components/BI/BIDashboard.jsx`
*   **Route**: `/analytics`
*   **Configuration**: The embed URL is managed in the component code (pointing to the published Power BI report).

<img src="05-PowerBI/visualizations-design/Dashboard in MERN.png" width="800" alt="Dashboard Integrated in React App" />

---

## 📊 Data Model (Star Schema)

<img src="04-Data-Warehouse/star-schema-diagram.png" width="400" alt="Star Schema Diagram" />
<img src="05-PowerBI/visualizations-design/data-model-diagram.png" width="400" alt="Power BI Data Model" />

*   **Fact Table**: `FactTaskActivity` (One row per task)
*   **Dimensions**:
    *   `DimUser` (Who)
    *   `DimDate` (When)
    *   `DimTrack` (What Project)
    *   `DimPriority` (Importance)

---

## 🛠 Prerequisites

*   **Python 3.x** (with `pandas`, `pymongo`)
*   **Power BI Desktop** (for editing `.pbix`)
*   **SQLite ODBC Driver** (for connecting Power BI to `.db`)
