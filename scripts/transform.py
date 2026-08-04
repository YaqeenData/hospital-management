#!/usr/bin/env python3
from sqlalchemy import create_engine, text

DB_URI = "postgresql+psycopg2://admin:adminpass@localhost:5432/hospital_dw"
engine = create_engine(DB_URI)

def run_transformations():
    """
    Executes SQL transformations to build the Kimball Star Schema 
    from staging tables into the public schema.
    """
    
    transformation_sql = """
    -- 1. Dim_Doctor
    DROP TABLE IF EXISTS public."Dim_Doctor" CASCADE;
    CREATE TABLE public."Dim_Doctor" AS
    SELECT DISTINCT
        doctor_id,
        first_name || ' ' || last_name AS full_name,
        specialization,
        hospital_branch,
        years_experience AS year_experience
    FROM staging.stg_doctors;
    ALTER TABLE public."Dim_Doctor" ADD PRIMARY KEY (doctor_id);

    -- 2. Dim_Insurance & Dim_Patients
    DROP TABLE IF EXISTS public."Dim_Insurance" CASCADE;
    CREATE TABLE public."Dim_Insurance" AS
    SELECT DISTINCT
        insurance_number AS insurance_id,
        insurance_provider AS provider_name
    FROM staging.stg_patients
    WHERE insurance_number IS NOT NULL AND insurance_number != '';
    ALTER TABLE public."Dim_Insurance" ADD PRIMARY KEY (insurance_id);

    DROP TABLE IF EXISTS public."Dim_Patients" CASCADE;
    CREATE TABLE public."Dim_Patients" AS
    SELECT DISTINCT
        patient_id,
        first_name || ' ' || last_name AS full_name,
        gender,
        insurance_number AS insurance_id
    FROM staging.stg_patients;
    ALTER TABLE public."Dim_Patients" ADD PRIMARY KEY (patient_id);

    -- 3. Dim_Treatment_Type
    DROP TABLE IF EXISTS public."Dim_Treatment_Type" CASCADE;
    CREATE TABLE public."Dim_Treatment_Type" (
        treatment_type_id SERIAL PRIMARY KEY,
        treatment_type VARCHAR,
        description VARCHAR
    );
    INSERT INTO public."Dim_Treatment_Type" (treatment_type, description)
    SELECT DISTINCT treatment_type, description 
    FROM staging.stg_treatments;

    -- 4. Junk Dimension: Dim_Appointment_Flags
    DROP TABLE IF EXISTS public."Dim_Appointment_Flags" CASCADE;
    CREATE TABLE public."Dim_Appointment_Flags" (
        flag_id SERIAL PRIMARY KEY,
        reason_for_visit VARCHAR,
        status VARCHAR
    );
    INSERT INTO public."Dim_Appointment_Flags" (reason_for_visit, status)
    SELECT DISTINCT reason_for_visit, status 
    FROM staging.stg_appointments;

    -- 5. Junk Dimension: Dim_Billing_Flags
    DROP TABLE IF EXISTS public."Dim_Billing_Flags" CASCADE;
    CREATE TABLE public."Dim_Billing_Flags" (
        flag_id SERIAL PRIMARY KEY,
        payment_method VARCHAR,
        payment_status VARCHAR
    );
    INSERT INTO public."Dim_Billing_Flags" (payment_method, payment_status)
    SELECT DISTINCT payment_method, payment_status 
    FROM staging.stg_billing;

    -- 6. Dim_Date (Conformed Date Dimension)
    DROP TABLE IF EXISTS public."Dim_Date" CASCADE;
    CREATE TABLE public."Dim_Date" AS
    WITH raw_dates AS (
        SELECT CAST(appointment_date AS DATE) AS d_date FROM staging.stg_appointments
        UNION
        SELECT CAST(treatment_date AS DATE) FROM staging.stg_treatments
        UNION
        SELECT CAST(bill_date AS DATE) FROM staging.stg_billing
    )
    SELECT DISTINCT
        CAST(TO_CHAR(d_date, 'YYYYMMDD') AS INTEGER) AS date_id,
        d_date AS full_date,
        EXTRACT(YEAR FROM d_date)::INTEGER AS year,
        EXTRACT(QUARTER FROM d_date)::INTEGER AS quarter,
        EXTRACT(MONTH FROM d_date)::INTEGER AS month,
        TO_CHAR(d_date, 'Month') AS month_name,
        EXTRACT(DAY FROM d_date)::INTEGER AS day,
        TO_CHAR(d_date, 'Day') AS weekday
    FROM raw_dates
    WHERE d_date IS NOT NULL;
    ALTER TABLE public."Dim_Date" ADD PRIMARY KEY (date_id);

    -- 7. Fact_Appointment
    DROP TABLE IF EXISTS public."Fact_Appointment" CASCADE;
    CREATE TABLE public."Fact_Appointment" AS
    SELECT 
        a.appointment_id,
        a.patient_id,
        a.doctor_id,
        CAST(TO_CHAR(CAST(a.appointment_date AS DATE), 'YYYYMMDD') AS INTEGER) AS date_id,
        f.flag_id,
        (a.appointment_date || ' ' || a.appointment_time)::timestamp AS appointment_time
    FROM staging.stg_appointments a
    LEFT JOIN public."Dim_Appointment_Flags" f 
        ON a.reason_for_visit = f.reason_for_visit 
    AND a.status = f.status;

    -- 8. Fact_Treatments
    DROP TABLE IF EXISTS public."Fact_Treatments" CASCADE;
    CREATE TABLE public."Fact_Treatments" AS
    SELECT 
        t.treatment_id,
        t.appointment_id,
        tt.treatment_type_id,
        CAST(TO_CHAR(CAST(t.treatment_date AS DATE), 'YYYYMMDD') AS INTEGER) AS date_id,
        t.cost::double precision
    FROM staging.stg_treatments t
    LEFT JOIN public."Dim_Treatment_Type" tt 
        ON t.treatment_type = tt.treatment_type;

    -- 9. Fact_Billing
    DROP TABLE IF EXISTS public."Fact_Billing" CASCADE;
    CREATE TABLE public."Fact_Billing" AS
    SELECT 
        b.bill_id,
        b.treatment_id,
        b.patient_id,
        CAST(TO_CHAR(CAST(b.bill_date AS DATE), 'YYYYMMDD') AS INTEGER) AS date_id,
        bf.flag_id,
        b.amount::double precision
    FROM staging.stg_billing b
    LEFT JOIN public."Dim_Billing_Flags" bf 
        ON b.payment_method = bf.payment_method 
    AND b.payment_status = bf.payment_status;
    """

    with engine.begin() as connection:
        print("Executing DW SQL Transformations...")
        connection.execute(text(transformation_sql))
        print("Transformations completed successfully! Star Schema tables created.")

if __name__ == "__main__":
    run_transformations()