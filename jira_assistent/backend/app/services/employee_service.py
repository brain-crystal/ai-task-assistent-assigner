from sqlalchemy.orm import Session
from typing import List, Optional
from jira_assistent.backend.app.models import Employee
from jira_assistent.backend.app.schemas import EmployeeCreate, EmployeeUpdate

class EmployeeService:
    def __init__(self, db: Session):
        self.db = db

    def create_employee(self, employee: EmployeeCreate) -> Employee:
        """Create a new employee"""
        db_employee = Employee(**employee.dict())
        self.db.add(db_employee)
        self.db.commit()
        self.db.refresh(db_employee)
        return db_employee

    def get_employee(self, employee_id: int) -> Optional[Employee]:
        """Get employee by ID"""
        return self.db.query(Employee).filter(Employee.id == employee_id).first()

    def get_employees(self, skip: int = 0, limit: int = 100) -> List[Employee]:
        """Get all employees with pagination"""
        return self.db.query(Employee).offset(skip).limit(limit).all()

    def get_employee_by_email(self, email: str) -> Optional[Employee]:
        """Get employee by email"""
        return self.db.query(Employee).filter(Employee.email == email).first()

    def update_employee(self, employee_id: int, employee_update: EmployeeUpdate) -> Optional[Employee]:
        """Update employee"""
        db_employee = self.get_employee(employee_id)
        if not db_employee:
            return None
        
        update_data = employee_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_employee, field, value)
        
        self.db.commit()
        self.db.refresh(db_employee)
        return db_employee

    def delete_employee(self, employee_id: int) -> bool:
        """Delete employee"""
        db_employee = self.get_employee(employee_id)
        if not db_employee:
            return False
        
        self.db.delete(db_employee)
        self.db.commit()
        return True

    def search_employees(self, search_term: str) -> List[Employee]:
        """Search employees by name, email, or department"""
        return self.db.query(Employee).filter(
            (Employee.first_name.contains(search_term)) |
            (Employee.last_name.contains(search_term)) |
            (Employee.email.contains(search_term)) |
            (Employee.department.contains(search_term))
        ).all()
