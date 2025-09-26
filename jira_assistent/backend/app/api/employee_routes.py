from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from jira_assistent.backend.app.database import get_db
from jira_assistent.backend.app.schemas import Employee, EmployeeCreate, EmployeeUpdate
from jira_assistent.backend.app.services.employee_service import EmployeeService

router = APIRouter(prefix="/employees", tags=["employees"])

@router.post("/", response_model=Employee)
def create_employee(employee: EmployeeCreate, db: Session = Depends(get_db)):
    """Create a new employee"""
    service = EmployeeService(db)
    
    # Check if email already exists
    existing_employee = service.get_employee_by_email(employee.email)
    if existing_employee:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    return service.create_employee(employee)

@router.get("/", response_model=List[Employee])
def get_employees(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: str = Query(None, description="Search by name, email, or department"),
    db: Session = Depends(get_db)
):
    """Get all employees with optional search and pagination"""
    service = EmployeeService(db)
    
    if search:
        return service.search_employees(search)
    return service.get_employees(skip=skip, limit=limit)

@router.get("/{employee_id}", response_model=Employee)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    """Get employee by ID"""
    service = EmployeeService(db)
    employee = service.get_employee(employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee

@router.put("/{employee_id}", response_model=Employee)
def update_employee(
    employee_id: int, 
    employee_update: EmployeeUpdate, 
    db: Session = Depends(get_db)
):
    """Update employee"""
    service = EmployeeService(db)
    
    # Check if email is being updated and if it already exists
    if employee_update.email:
        existing_employee = service.get_employee_by_email(employee_update.email)
        if existing_employee and existing_employee.id != employee_id:
            raise HTTPException(status_code=400, detail="Email already registered")
    
    employee = service.update_employee(employee_id, employee_update)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee

@router.delete("/{employee_id}")
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    """Delete employee"""
    service = EmployeeService(db)
    success = service.delete_employee(employee_id)
    if not success:
        raise HTTPException(status_code=404, detail="Employee not found")
    return {"message": "Employee deleted successfully"}

