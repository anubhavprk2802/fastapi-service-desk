# 🎟️ Ticket Management System (FastAPI + Python)

A production-style Ticket Management System built using clean architecture principles, state transitions, JSON persistence, and a FastAPI REST interface.

This project was implemented in multiple structured sprints focusing on:

- Domain modeling
- Centralized transition rules
- JSON persistence
- REST API design
- Test-driven validation using pytest

---

## 🚀 Features

### 🧱 Core Domain
- Ticket creation with auto-generated sequential IDs (T-0001, T-0002, etc.)
- Strict status lifecycle using a centralized transition map
- Controlled state transitions only via transition methods
- Blocked tickets require a non-empty reason
- Comment system with validation
- Name-mangled private attributes for encapsulation

### 🔁 Status Lifecycle

OPEN  
→ start → IN_PROGRESS  
→ block → BLOCKED  
→ resolve → RESOLVED  
→ close → CLOSED  
→ reopen → OPEN  

All invalid transitions raise a custom `InvalidTransitionError`.

---

## 💾 Persistence (Sprint 4)

- All tickets stored in `data/tickets.json`
- Automatic save after mutations
- Full restore from JSON
- Ticket counter automatically syncs with the highest existing ID
- Corrupt JSON raises `InvalidTicketError`

---

## 🌐 REST API (Sprint 5 – FastAPI)

### Root

- RESTful API endpoints for ticket management
- Swagger UI for interactive documentation and testing
- Validation of request payloads using Pydantic models
- Error handling for invalid requests and internal errors
- Rate limiting and authentication support
- Comprehensive test suite for API endpoints

### Transitions

PATCH /tickets/{ticket_id}/start
PATCH /tickets/{ticket_id}/block
PATCH /tickets/{ticket_id}/unblock
PATCH /tickets/{ticket_id}/resolve
PATCH /tickets/{ticket_id}/close
PATCH /tickets/{ticket_id}/reopen

🧪 Testing

Comprehensive pytest suite covering:
Transition rules
Store CRUD operations
JSON persistence
Counter restoration
API endpoint behavior

🛠 Tech Stack

Python 3.10+
FastAPI
Pydantic
Pytest
JSON persistence (no database)


👨‍💻 Author

Anubhav Pareek
Senior Consultant | Backend Engineer
FastAPI | Python | Domain Modeling | Clean Architecture
