from src.tasks.dtos import TaskSchema
from sqlalchemy.orm import Session
from src.tasks.models import TaskModel
from fastapi import HTTPException
from src.user.models import UserModel


def create_task(body: TaskSchema, db: Session, user: UserModel):
    data = body.model_dump()
    new_task = TaskModel(title=data["title"], description=data["description"], is_completed=data["is_completed"], user_id=user.id)

    db.add(new_task)
    db.commit()
    db.refresh(new_task)

    return new_task


def get_tasks(db: Session, user: UserModel):
    tasks = db.query(TaskModel).filter(TaskModel.user_id == user.id).all()
    return tasks

def get_one_task(task_id: int, db: Session):
    one_task = db.query(TaskModel).get(task_id)
    if not one_task:
        raise HTTPException(status_code=404, detail="Task id is incorrect")
    
    return one_task

def update_task(task_id: int, body: TaskSchema, db: Session, user: UserModel):
    data = body.model_dump( )
    task: TaskModel = db.query(TaskModel).get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task id is incorrect")

    if task.user_id != user.id:
        raise HTTPException(status_code=403, detail="You are not authorized to update this task")
    
    for key, value in data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task
def delete_task(task_id: int, db: Session, user: UserModel):
    task: TaskModel = db.query(TaskModel).get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task id is incorrect")

    if task.user_id != user.id:
        raise HTTPException(status_code=403, detail="You are not authorized to delete this task")

    db.delete(task)
    db.commit()

    return None