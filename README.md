# 🏥 Hospital Management
An end-to-end data engineering and analytics solution built to process healthcare operational data. This project extracts, transforms, and loads (ETL) hospital administrative metrics into a local PostgreSQL database running on Docker, and delivers interactive executive dashboards in Tableau to drive operational decision-making.

## Project Architecture



               +----------------------------------+
               |        Raw Hospital CSVs       |
               +----------------------------------+
                                |
                                v
               +----------------------------------+
               |            Python ETL            |
               | (Extract, Transform & Normalize) |
               +----------------------------------+
                                |
                                v
               +----------------------------------+
               |       PostgreSQL (Docker)        |
               |   - Staging Tables               |
               |   - Fact & Dimension Tables      |
               +----------------------------------+
                                |
                                v
               +----------------------------------+
               |        Tableau Dashboards        |
               +----------------------------------+ 
              
---
##  Data Architecture & Modeling

### 1. Relational ERD 
![Schema Data Model](imgs/dataModel.png)

### 2. Data Pipeline Transformation Stages

| Stage | Description | Sample Structure |
| :--- | :--- | :---: |
| **Staging Area** | Raw ingested operational data before cleaning and normalization. | ![Staging Tables](imgs/staging.png) |
| **Dimensional Model** | Analytics-ready Schema featuring Fact tables (`fact_appointments`, `fact_billing`) linked to Dimensions (`dim_patient`, `dim_doctor`). | ![Dim & Fact Tables](imgs/factdim.png) |

## 🛠️ Tech Stack & Tools

- Database & Infrastructure: Docker, Docker Compose PostgreSQL
- ETL Pipeline & Scripting: Python, Pandas, sqlalchemy
- Data Modeling & Analytics: SQL, Relational Schema (Data Model)
- Visualization & BI: Tableau Desktop

---
## Getting Started

To view the dashboards open HospitalManagementProject.twbx in Tableau Reader or follow the steps to view the dashboards on Tableau Desktop.

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- PostgreSQL client (optional)
- Tableau Desktop

### Installation

1. Clone the repository
```bash
git clone https://github.com/yourusername/hospital-management.git
cd hospital-management
```

2. Start PostgreSQL
```bash
docker compose up -d
```

3. Install Python dependencies
```bash
pip install -r requirements.txt
```

4. Run the ETL pipeline
```bash
python3 extract.py
python3 transform.py
```

5. Open the Tableau workbook and connect it to the PostgreSQL database to explore the dashboards.
---

## 📊 Dashboards

| 1. Financial Analytics | 2. Doctor Insights |
| :---: | :---: |
| ![Financial Performance](imgs/dashboards/FinancialPerformance.png) | ![Doctor Insights](imgs/dashboards/DoctorPatientInsights.png) |
