# System Architecture – Water Supply Management System

This document explains the **backend** and **frontend architecture** of the project in detail, covering component design, data flow, and interaction between layers.

---

## Overview

The **Water Supply Management System** follows a **3-tier architecture**:

```
React.js (Frontend)
        ↓
Flask REST API (Backend)
        ↓
Oracle XE 10g (Database)
```

Each layer is modular, communicating via secure API calls and database queries.

---

## Backend Architecture (Flask + Oracle)

### Components
| Component | Description |
|------------|-------------|
| **Flask App** | Main Python backend responsible for routing and business logic |
| **cx_Oracle Connector** | Establishes communication between Flask and Oracle |
| **PL/SQL Logic** | Triggers, functions, and views handle data automation |
| **API Endpoints** | Serve JSON responses to the frontend |

---

### Data Flow (Backend)

1. **Flask** receives a request from the frontend (React).  
2. The request is routed to a corresponding endpoint.  
3. Flask executes a **SQL query** or calls a **stored PL/SQL function** using `cx_Oracle`.  
4. Oracle triggers ensure data integrity automatically (e.g., when payments are inserted).  
5. Flask formats results into JSON and returns it to React.

---

### Example Backend Routes

| Endpoint | Method | Description |
|-----------|---------|-------------|
| `/api/customers` | GET | Retrieve all customers |
| `/api/connections` | GET | List all active connections |
| `/api/billing/<customer_id>` | GET | Retrieve bills for a customer |
| `/api/payment` | POST | Record payment (auto updates billing) |
| `/api/unpaid_bills` | GET | Fetch unpaid bills from view |
| `/api/dashboard` | GET | Admin dashboard statistics |

---

### Backend Logic (Oracle)
| Feature | Implemented Using |
|----------|-------------------|
| Bill auto-calculation | `trg_calculate_bill_amount` |
| Default billing status | `trg_set_default_bill_status` |
| Prevent double payment | `trg_prevent_double_payment` |
| Auto-update billing after payment | `trg_update_bill_status` |
| Restrict one meter per connection | `trg_unique_meter` |
| Admin dashboard data | Views: `billing_status_summary`, `distribution_supply_summary` |
| Customer dashboard data | Views: `customer_billing_summary`, `unpaid_bills` |

---

## Frontend Architecture (React.js)

### Structure
```
src/
├── components/
│   ├── AdminDashboard.jsx
│   ├── UserDashboard.jsx
│   ├── BillingTable.jsx
│   ├── PaymentForm.jsx
│   └── ConnectionRequestForm.jsx
├── services/
│   └── api.js  (Axios configuration)
├── pages/
│   ├── Login.jsx
│   ├── Register.jsx
│   ├── AdminHome.jsx
│   ├── UserHome.jsx
│   └── Reports.jsx
└── App.js
```

### Data Flow (Frontend)
1. **React Components** send API requests via Axios.  
2. **Flask API** sends JSON data back to React.  
3. **React State Hooks (useState, useEffect)** update UI dynamically.  
4. **Conditional Rendering** shows dashboards or tables based on login type (Admin/User).

---

### Sample Axios Integration

```js
useEffect(() => {
  axios.get("http://localhost:5000/api/unpaid_bills")
    .then(res => setBills(res.data))
    .catch(err => console.error(err));
}, []);
```

---

## Authentication & Security

- **Login System:** Token-based (JWT or session cookie)  
- **Role-Based Access:** Admin vs Customer  
- **Oracle User Validation:** Cross-checked via Flask before session creation  

---

## Deployment Overview

| Layer | Deployment |
|--------|-------------|
| **Database** | Oracle XE 10g |
| **Backend** | Flask (local or server) |
| **Frontend** | React (served via npm build or APEX iframe) |

---

## Key Design Principles
- Modular architecture (independent backend and frontend)  
- Trigger-driven automation at database level  
- REST API standardization for scalability  
- Reactive frontend for real-time updates  

---

## Summary

| Layer | Technology | Function |
|--------|-------------|----------|
| **Frontend** | React.js | UI for Admin and Users |
| **Backend** | Flask (Python) | Handles requests and database logic |
| **Database** | Oracle XE 10g | Stores data, enforces constraints, triggers automation |

---

## Result
The architecture provides:
- High reliability through Oracle triggers  
- Real-time UI responsiveness  
- Modular design for scalability and maintenance  
- Complete automation for billing and payment operations  

---
