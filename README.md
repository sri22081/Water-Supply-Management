# Water Supply Management System
### Oracle XE 10g + Flask + React.js  
**Duration:** February 2025 – May 2025

---

## Overview
The **Water Supply Management System** is a full-stack web application designed to automate and digitize the operations of a municipal water supply department.  
It integrates a powerful **Oracle XE 10g** relational database with a **Flask (Python)** backend and a **React.js** frontend to manage customer records, connection requests, water usage, billing, and payments efficiently.

The system ensures accuracy, transparency, and automation through PL/SQL triggers, relational views, and RESTful API endpoints.

---

## Key Features

### Admin Portal
- Manage customers, connections, water sources, and billing.
- View dashboards showing payments, pending requests, and consumption analytics.
- Approve or reject new connection requests.

### Customer Portal
- Apply for new water connections.
- View bills, make payments, and track billing history.
- Monitor connection and meter details.
- Get real-time payment and billing updates.

---

## Modules Overview

| Module | Description |
|---------|--------------|
| **Customer Management** | Add, update, and view customer data |
| **Connection Requests** | Handle new requests, approval, and connection activation |
| **Water Sources & Distribution** | Manage city zones and water sources |
| **Billing** | Generate monthly bills based on consumption |
| **Payments** | Process and track online/offline payments |
| **Dashboard** | Summaries of unpaid bills, payments, and usage trends |

---

## Technology Stack

| Layer | Technology |
|--------|-------------|
| **Frontend** | React.js |
| **Backend API** | Flask (Python) |
| **Database** | Oracle Database Express Edition 10g |
| **Data Connector** | cx_Oracle |
| **Language** | PL/SQL, Python, JavaScript |
| **Deployment** | Oracle APEX / Localhost (Flask + React) |

---

## Core Functionalities

- Automated billing and payment updates via **PL/SQL triggers**
- Dynamic summaries using **Oracle views**
- Prevent duplicate payments or meter duplication through trigger logic
- REST APIs for CRUD operations (Flask)
- Interactive dashboard using React + Axios

---

## Workflow Summary

1. Customer applies for a new connection → record stored in `CONNECTION_REQUEST`.  
2. Admin approves → a new `WATER_CONNECTION` and `WATER_METER` record is generated.  
3. Meter readings → added to `BILLING`, with automatic amount calculation.  
4. When a customer pays → `PAYMENT` record inserted → trigger auto-updates `BILLING_STATUS` to *Paid*.  
5. React dashboard updates in real time via Flask API and Oracle views.

---

## Database Highlights

- **8 Tables:** customer, connection_request, water_source, distribution_unit, water_connection, water_meter, billing, payment  
- **8 Views:** for summaries, unpaid bills, and water distribution  
- **5 Triggers:** for billing automation, validation, and constraints  
- **Sample Data:** 10 records per table for testing

---

## Example SQL Logic

**Auto-Calculate Billing Amount:**
```sql
CREATE OR REPLACE TRIGGER trg_calculate_bill_amount
BEFORE INSERT ON billing
FOR EACH ROW
BEGIN
  :NEW.amount := :NEW.consumption * 10;
END;
/
```

**Prevent Double Payment:**
```sql
CREATE OR REPLACE TRIGGER trg_prevent_double_payment
BEFORE INSERT ON payment
FOR EACH ROW
DECLARE
  v_status VARCHAR2(20);
BEGIN
  SELECT billing_status INTO v_status
  FROM billing
  WHERE bill_id = :NEW.bill_id;
  IF v_status = 'Paid' THEN
    RAISE_APPLICATION_ERROR(-20002, 'This bill is already paid.');
  END IF;
END;
/
```

---

## Example APEX/Frontend Pages

- **Admin Dashboard:** Analytics of customers, bills, and payments  
- **Admin Billing:** Review and modify bill records  
- **User Dashboard:** Personalized data view  
- **User Pay Bill:** Secure payment interface  
- **User Request Connection:** Form for new service requests  

---

## Project Outcomes

Seamless integration between database, backend, and UI.  
Real-time updates via PL/SQL triggers and Flask APIs.  
Enhanced transparency and automation for water management systems.

---
