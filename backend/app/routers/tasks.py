from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi_cache.decorator import cache
from .. import models, schemas, auth, database

router = APIRouter(
    prefix="/api/tasks",
    tags=["Tasks"]
)

@router.post("/", response_model=schemas.TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task: schemas.TaskCreate, db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):

    task_data = task.model_dump() if hasattr(task, 'model_dump') else task.dict()
    new_task = models.Task(**task_data, owner_id=current_user.id)
    
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@router.get("/", response_model=List[schemas.TaskResponse])
@cache(expire=60)
def get_tasks(db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    if current_user.role == "admin":

        tasks = db.query(models.Task).all()
    else:

        tasks = db.query(models.Task).filter(models.Task.owner_id == current_user.id).all()
    return tasks

@router.put("/{id}", response_model=schemas.TaskResponse)
def update_task(id: int, task: schemas.TaskUpdate, db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    task_query = db.query(models.Task).filter(models.Task.id == id)
    db_task = task_query.first()
    
    if not db_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
        
    if db_task.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested action")
        
    update_data = task.model_dump(exclude_unset=True) if hasattr(task, 'model_dump') else task.dict(exclude_unset=True)
    task_query.update(update_data, synchronize_session=False)
    db.commit()
    return task_query.first()

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(id: int, db: Session = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    task_query = db.query(models.Task).filter(models.Task.id == id)
    db_task = task_query.first()
    
    if not db_task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
        
    if db_task.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to perform requested action")
        
    task_query.delete(synchronize_session=False)
    db.commit()
    return None
