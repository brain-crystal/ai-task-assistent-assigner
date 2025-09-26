import streamlit as st
import requests
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="jira-assistent", page_icon="🤖")
st.title("jira-assistent")

# Create tabs
tab1, tab2 = st.tabs(["AI Chat", "Employee Management"])

with tab1:
    st.caption("Simple UI to call the AI backend")
    
    # Initialize chat history in session state
    if "messages" not in st.session_state:
        st.session_state["messages"] = []  # list of {role: "user"|"assistant", content: str}

    # Display chat history
    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input for new message
    prompt = st.chat_input("Enter a message")
    if prompt:
        # Show user message immediately and add to history
        st.session_state["messages"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Call backend
        answer = ""
        try:
            resp = requests.post(
                "http://127.0.0.1:8000/invoke", json={"message": prompt}, timeout=30
            )
            if resp.ok:
                answer = resp.json().get("response", "")
            else:
                answer = f"Backend error: {resp.status_code} {resp.text}"
        except Exception as e:
            answer = "Could not reach backend. Is it running at 127.0.0.1:8000?\n" + str(e)

        # Show assistant reply and add to history
        st.session_state["messages"].append({"role": "assistant", "content": answer})
        with st.chat_message("assistant"):
            st.markdown(answer)

with tab2:
    st.header("Employee Management")
    
    # Initialize employee data in session state
    if "employees" not in st.session_state:
        st.session_state["employees"] = []
    
    # Function to fetch employees
    def fetch_employees():
        try:
            resp = requests.get("http://127.0.0.1:8000/employees/")
            if resp.ok:
                st.session_state["employees"] = resp.json()
            else:
                st.error(f"Error fetching employees: {resp.status_code}")
        except Exception as e:
            st.error(f"Could not reach backend: {str(e)}")
    
    # Function to create employee
    def create_employee(employee_data):
        try:
            resp = requests.post("http://127.0.0.1:8000/employees/", json=employee_data)
            if resp.ok:
                st.success("Employee created successfully!")
                fetch_employees()
            else:
                st.error(f"Error creating employee: {resp.text}")
        except Exception as e:
            st.error(f"Could not reach backend: {str(e)}")
    
    # Function to update employee
    def update_employee(employee_id, employee_data):
        try:
            resp = requests.put(f"http://127.0.0.1:8000/employees/{employee_id}", json=employee_data)
            if resp.ok:
                st.success("Employee updated successfully!")
                fetch_employees()
            else:
                st.error(f"Error updating employee: {resp.text}")
        except Exception as e:
            st.error(f"Could not reach backend: {str(e)}")
    
    # Function to delete employee
    def delete_employee(employee_id):
        try:
            resp = requests.delete(f"http://127.0.0.1:8000/employees/{employee_id}")
            if resp.ok:
                st.success("Employee deleted successfully!")
                fetch_employees()
            else:
                st.error(f"Error deleting employee: {resp.text}")
        except Exception as e:
            st.error(f"Could not reach backend: {str(e)}")
    
    # Search and filter
    col1, col2 = st.columns([3, 1])
    with col1:
        search_term = st.text_input("Search employees", placeholder="Search by name, email, or department")
    with col2:
        if st.button("Search"):
            if search_term:
                try:
                    resp = requests.get(f"http://127.0.0.1:8000/employees/?search={search_term}")
                    if resp.ok:
                        st.session_state["employees"] = resp.json()
                    else:
                        st.error(f"Search error: {resp.status_code}")
                except Exception as e:
                    st.error(f"Search error: {str(e)}")
            else:
                fetch_employees()
    
    # Refresh button
    if st.button("Refresh"):
        fetch_employees()
    
    # Employee form
    with st.expander("Add New Employee", expanded=False):
        with st.form("employee_form"):
            col1, col2 = st.columns(2)
            with col1:
                first_name = st.text_input("First Name", key="create_first_name")
                last_name = st.text_input("Last Name", key="create_last_name")
                email = st.text_input("Email", key="create_email")
            with col2:
                department = st.text_input("Department", key="create_department")
                position = st.text_input("Position", key="create_position")
                phone = st.text_input("Phone", key="create_phone")
            
            is_active = st.checkbox("Active", value=True, key="create_is_active")
            
            if st.form_submit_button("Create Employee"):
                if first_name and last_name and email:
                    employee_data = {
                        "first_name": first_name,
                        "last_name": last_name,
                        "email": email,
                        "department": department if department else None,
                        "position": position if position else None,
                        "phone": phone if phone else None,
                        "is_active": is_active
                    }
                    create_employee(employee_data)
                else:
                    st.error("Please fill in required fields (First Name, Last Name, Email)")
    
    # Display employees
    if st.session_state["employees"]:
        df = pd.DataFrame(st.session_state["employees"])
        
        # Format datetime columns
        if 'created_at' in df.columns:
            df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%Y-%m-%d %H:%M')
        if 'updated_at' in df.columns:
            df['updated_at'] = pd.to_datetime(df['updated_at']).dt.strftime('%Y-%m-%d %H:%M')
        
        # Display table
        st.dataframe(df, use_container_width=True)
        
        # Edit/Delete functionality
        st.subheader("Edit/Delete Employee")
        employee_ids = [str(emp['id']) for emp in st.session_state["employees"]]
        selected_id = st.selectbox("Select Employee to Edit/Delete", employee_ids)
        
        if selected_id:
            selected_employee = next(emp for emp in st.session_state["employees"] if str(emp['id']) == selected_id)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Edit Employee"):
                    st.session_state["editing_employee"] = selected_employee
                    st.session_state["show_edit_form"] = True
            
            with col2:
                if st.button("Delete Employee", type="secondary"):
                    delete_employee(int(selected_id))
        
        # Edit form
        if st.session_state.get("show_edit_form", False) and st.session_state.get("editing_employee"):
            employee = st.session_state["editing_employee"]
            st.subheader(f"Edit Employee: {employee['first_name']} {employee['last_name']}")
            
            with st.form("edit_employee_form"):
                col1, col2 = st.columns(2)
                with col1:
                    edit_first_name = st.text_input("First Name", value=employee['first_name'], key="edit_first_name")
                    edit_last_name = st.text_input("Last Name", value=employee['last_name'], key="edit_last_name")
                    edit_email = st.text_input("Email", value=employee['email'], key="edit_email")
                with col2:
                    edit_department = st.text_input("Department", value=employee.get('department', ''), key="edit_department")
                    edit_position = st.text_input("Position", value=employee.get('position', ''), key="edit_position")
                    edit_phone = st.text_input("Phone", value=employee.get('phone', ''), key="edit_phone")
                
                edit_is_active = st.checkbox("Active", value=employee.get('is_active', True), key="edit_is_active")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.form_submit_button("Update Employee"):
                        employee_data = {
                            "first_name": edit_first_name,
                            "last_name": edit_last_name,
                            "email": edit_email,
                            "department": edit_department if edit_department else None,
                            "position": edit_position if edit_position else None,
                            "phone": edit_phone if edit_phone else None,
                            "is_active": edit_is_active
                        }
                        update_employee(employee['id'], employee_data)
                        st.session_state["show_edit_form"] = False
                        st.session_state["editing_employee"] = None
                
                with col2:
                    if st.form_submit_button("Cancel"):
                        st.session_state["show_edit_form"] = False
                        st.session_state["editing_employee"] = None
    else:
        st.info("No employees found. Click 'Refresh' to load employees or add a new employee.")


