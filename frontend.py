
import streamlit as st
import requests
from datetime import datetime, time


# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="Task Manager",
    page_icon="📝",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"


# --------------------------------
# API HELPER FUNCTIONS
# --------------------------------

def get_all_tasks():

    response = requests.get(f"{API_URL}/tasks", timeout=10)
    response.raise_for_status()

    return response.json()


def get_single_task(task_id):

    response = requests.get(
        f"{API_URL}/tasks/{task_id}",
        timeout=10
    )
    response.raise_for_status()

    return response.json()


def create_task(task_data):

    response = requests.post(
        f"{API_URL}/add_task",
        json=task_data,
        timeout=10
    )
    response.raise_for_status()

    return response.json()


def update_task(task_id, task_data):

    response = requests.patch(
        f"{API_URL}/update_partially/{task_id}",
        json=task_data,
        timeout=10
    )
    response.raise_for_status()

    return response.json()


def delete_task(task_id):

    response = requests.delete(
        f"{API_URL}/delete/{task_id}",
        timeout=10
    )
    response.raise_for_status()

    return response.json()


def get_tasks_by_priority(priority):

    response = requests.get(
        f"{API_URL}/search/{priority}",
        timeout=10
    )
    response.raise_for_status()

    return response.json()


def get_sorted_tasks():

    response = requests.get(
        f"{API_URL}/sort/priority",
        timeout=10
    )
    response.raise_for_status()

    return response.json()


# --------------------------------
# SIDEBAR
# --------------------------------

st.sidebar.title("📝 Task Manager")

page = st.sidebar.radio(
    "Navigation",
    [
        "Create Task",
        "View Tasks",
        "Update Task",
        "Delete Task"
    ]
)


# --------------------------------
# HELPER: DISPLAY TASKS
# --------------------------------

def display_tasks(tasks):

    if not tasks:
        st.info("No tasks found.")
        return

    for task in tasks:

        with st.expander(
            f"#{task['task_id']} - {task['task_name']}"
        ):

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Description:**", task["description"])
                st.write("**Status:**", task["status"])
                st.write("**Priority:**", task["priority"])

            with col2:
                st.write("**Category:**", task["category"] or "None")
                st.write("**Due Date:**", task["due_date"] or "None")
                st.write("**Created At:**", task["created_at"])


# --------------------------------
# CREATE TASK
# --------------------------------

if page == "Create Task":

    st.title("➕ Create New Task")

    with st.form("create_task_form"):

        task_name = st.text_input("Task Name")

        description = st.text_area("Description")

        col1, col2 = st.columns(2)

        with col1:
            status = st.selectbox(
                "Status",
                ["incomplete", "complete"]
            )

        with col2:
            priority = st.selectbox(
                "Priority",
                ["low", "medium", "high", "urgent"]
            )

        category = st.text_input("Category")

        due_date = st.date_input(
            "Due Date",
            value=None
        )

        submit = st.form_submit_button(
            "Create Task",
            use_container_width=True
        )

        if submit:

            if len(task_name.strip()) < 3:
                st.error("Task name must contain at least 3 characters.")

            else:

                task_data = {
                    "task_name": task_name,
                    "description": description,
                    "status": status,
                    "priority": priority,
                    "category": category or None,
                    "due_date": (
                        datetime.combine(due_date, time.min).isoformat()
                        if due_date else None
                    )
                }

                try:

                    create_task(task_data)

                    st.success("Task created successfully!")

                    st.rerun()

                except requests.exceptions.RequestException as e:

                    st.error(f"Error creating task: {e}")


# --------------------------------
# VIEW TASKS
# --------------------------------

elif page == "View Tasks":

    st.title("📋 All Tasks")

    col1, col2 = st.columns(2)

    with col1:

        filter_priority = st.selectbox(
            "Filter by Priority",
            ["All", "urgent", "high", "medium", "low"]
        )

    with col2:

        sort_priority = st.checkbox(
            "Sort by Priority"
        )

    try:

        # Get tasks from FastAPI

        if filter_priority != "All":

            tasks = get_tasks_by_priority(filter_priority)

        elif sort_priority:

            tasks = get_sorted_tasks()

        else:

            tasks = get_all_tasks()

        st.write(f"Total Tasks: {len(tasks)}")

        display_tasks(tasks)

    except requests.exceptions.RequestException as e:

        st.error(f"Unable to fetch tasks: {e}")


# --------------------------------
# UPDATE TASK
# --------------------------------

elif page == "Update Task":

    st.title("✏️ Update Task")

    task_id = st.number_input(
        "Enter Task ID",
        min_value=1,
        step=1
    )

    if st.button("Find Task"):

        try:

            task = get_single_task(task_id)

            st.session_state["edit_task"] = task

        except requests.exceptions.RequestException:

            st.error("Task not found or API is unavailable.")

    # Show update form after finding task

    if "edit_task" in st.session_state:

        task = st.session_state["edit_task"]

        st.subheader(f"Editing Task #{task['task_id']}")

        with st.form("update_task_form"):

            task_name = st.text_input(
                "Task Name",
                value=task["task_name"]
            )

            description = st.text_area(
                "Description",
                value=task["description"] or ""
            )

            col1, col2 = st.columns(2)

            with col1:

                status = st.selectbox(
                    "Status",
                    ["incomplete", "complete"],
                    index=["incomplete", "complete"].index(
                        task["status"]
                    )
                )

            with col2:

                priority = st.selectbox(
                    "Priority",
                    ["low", "medium", "high", "urgent"],
                    index=["low", "medium", "high", "urgent"].index(
                        task["priority"]
                    )
                )

            category = st.text_input(
                "Category",
                value=task["category"] or ""
            )

            current_due_date = task["due_date"]

            default_date = (
                datetime.fromisoformat(current_due_date).date()
                if current_due_date else None
            )

            due_date = st.date_input(
                "Due Date",
                value=default_date
            )

            update_button = st.form_submit_button(
                "Update Task",
                use_container_width=True
            )

            if update_button:

                if len(task_name.strip()) < 3:
                    st.error("Task name must contain at least 3 characters.")

                else:

                    update_data = {
                        "task_name": task_name,
                        "description": description,
                        "status": status,
                        "priority": priority,
                        "category": category or None
                    }

                    if due_date:
                        update_data["due_date"] = datetime.combine(
                            due_date, time.min
                        ).isoformat()

                    try:

                        update_task(task["task_id"], update_data)

                        st.success("Task updated successfully!")

                        del st.session_state["edit_task"]

                        st.rerun()

                    except requests.exceptions.RequestException as e:

                        st.error(f"Update failed: {e}")


# --------------------------------
# DELETE TASK
# --------------------------------

elif page == "Delete Task":

    st.title("🗑️ Delete Task")

    task_id = st.number_input(
        "Enter Task ID",
        min_value=1,
        step=1
    )

    if st.button("Find Task"):

        try:

            task = get_single_task(task_id)

            st.session_state["delete_task"] = task

        except requests.exceptions.RequestException:

            st.error("Task not found or API is unavailable.")

    if "delete_task" in st.session_state:

        task = st.session_state["delete_task"]

        st.warning(
            f"Are you sure you want to delete "
            f"'{task['task_name']}'?"
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button("Yes, Delete", type="primary"):

                try:

                    delete_task(task["task_id"])

                    st.success("Task deleted successfully!")

                    del st.session_state["delete_task"]

                    st.rerun()

                except requests.exceptions.RequestException as e:

                    st.error(f"Delete failed: {e}")

        with col2:

            if st.button("Cancel"):

                del st.session_state["delete_task"]

                st.rerun()
