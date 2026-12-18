
# Imports
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, asc, desc

import models
import schemas
from database import engine, get_db

# Create database tables
models.base.metadata.create_all(bind=engine)

# Create FastAPI object
app = FastAPI()


@app.get("/")
def home():
    return {"message": "FastAPI is running"}


# CREATE TASK
@app.post("/add_task", response_model=schemas.ResponseTask)
def add_task(data: schemas.RequestTask, db: Session = Depends(get_db)):

    new_task = models.Task(
        task_name=data.task_name,
        description=data.description,
        status=data.status,
        priority=data.priority,
        category=data.category,
        due_date=data.due_date
    )


    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


# GET ALL TASKS
@app.get("/tasks", response_model=list[schemas.ResponseTask])
def get_all_tasks(db: Session = Depends(get_db)):

    tasks = db.query(models.Task).all()

    return tasks


# GET SINGLE TASK
@app.get("/tasks/{task_id}", response_model=schemas.ResponseTask)
def get_task(task_id: int, db: Session = Depends(get_db)):

    task = db.query(models.Task).filter(
        models.Task.task_id == task_id
    ).first()

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


# UPDATE TASK PARTIALLY
@app.patch("/update_partially/{task_id}", response_model=schemas.ResponseTask)
def update_partially(
    task_id: int,
    data: schemas.ResponsePatchModel,
    db: Session = Depends(get_db)
):

    task = db.query(models.Task).filter(
        models.Task.task_id == task_id
    ).first()

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = data.model_dump(
        exclude_unset=True,
        exclude_none=True
    )

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task


# DELETE TASK
@app.delete("/delete/{task_id}")
def delete_item(task_id: int, db: Session = Depends(get_db)):

    task = db.query(models.Task).filter(
        models.Task.task_id == task_id
    ).first()

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()

    return {"message": "Task deleted successfully"}


# Searching TASKS BY PRIORITY
@app.get("/search/{priority}", response_model=list[schemas.ResponseTask])
def search(priority: str, db: Session = Depends(get_db)):

    task = db.query(models.Task).filter(
        models.Task.priority == priority.lower()
    ).all()

    return task


# SORT ALL TASKS BY PRIORITY
@app.get("/sort/priority", response_model=list[schemas.ResponseTask])
def sort_by_priority(db: Session = Depends(get_db)):

    priority_order = {
        "urgent": 1,
        "high": 2,
        "medium": 3,
        "low": 4
    }

    tasks = db.query(models.Task).all()

    tasks.sort(
        key=lambda task: priority_order.get(task.priority, 5)
    )

    return tasks
