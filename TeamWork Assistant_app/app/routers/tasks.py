from fastapi import APIRouter, Depends, HTTPException, status
from app.models.tasks import Task
from app.services.database import get_db
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, ConfigDict
from datetime import datetime, date

router = APIRouter()


# -------------------- SCHEMAS --------------------

class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    deadline: Optional[date] = None


class TaskCreate(TaskBase):
    group_id: int
    created_by: int  # ID người tạo (user_id)


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    deadline: Optional[date] = None


class TaskResponse(TaskBase):
    task_id: int
    status: str
    created_at: datetime
    deadline: Optional[date]
    group_id: int
    created_by: Optional[int] = None  # <-- SỬA Ở ĐÂY (Cho phép None)

    # Sửa cảnh báo 'orm_mode' sang Pydantic V2
    model_config = ConfigDict(from_attributes=True)


# -------------------- ROUTES --------------------

@router.get("/", response_model=List[TaskResponse])
async def get_tasks(db: Session = Depends(get_db)):
    """Lấy danh sách tất cả nhiệm vụ"""
    tasks = db.query(Task).order_by(Task.created_at.desc()).all()
    return tasks


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, db: Session = Depends(get_db)):
    """Lấy chi tiết 1 nhiệm vụ"""
    task = db.query(Task).filter(Task.task_id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy nhiệm vụ")
    return task


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    """Tạo mới một nhiệm vụ"""
    new_task = Task(
        title=task.title,
        description=task.description,
        deadline=task.deadline,
        group_id=task.group_id,
        created_by=task.created_by,
        status="chưa bắt đầu",
        created_at=datetime.utcnow()
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, task_data: TaskUpdate, db: Session = Depends(get_db)):
    """Cập nhật thông tin nhiệm vụ"""
    task = db.query(Task).filter(Task.task_id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy nhiệm vụ")

    for key, value in task_data.dict(exclude_unset=True).items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Xóa nhiệm vụ"""
    task = db.query(Task).filter(Task.task_id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy nhiệm vụ")
    db.delete(task)
    db.commit()
    return None


# -------------------- CÁC ROUTE PHỤ TRỢ --------------------

@router.get("/group/{group_id}", response_model=List[TaskResponse])
async def get_tasks_by_group(group_id: int, db: Session = Depends(get_db)):
    """Lấy tất cả nhiệm vụ thuộc 1 nhóm"""
    tasks = db.query(Task).filter(Task.group_id == group_id).all()
    if not tasks:
        raise HTTPException(status_code=404, detail="Không có nhiệm vụ nào cho nhóm này")
    return tasks


@router.get("/status/{status}", response_model=List[TaskResponse])
async def get_tasks_by_status(status: str, db: Session = Depends(get_db)):
    """Lấy danh sách nhiệm vụ theo trạng thái"""
    tasks = db.query(Task).filter(Task.status == status).all()
    if not tasks:
        raise HTTPException(status_code=404, detail="Không có nhiệm vụ với trạng thái này")
    return tasks


@router.get("/stats/overview")
async def task_statistics(db: Session = Depends(get_db)):
    """Thống kê tổng quan nhiệm vụ"""
    total_tasks = db.query(Task).count()
    done = db.query(Task).filter(Task.status == "hoàn thành").count()
    in_progress = db.query(Task).filter(Task.status == "đang thực hiện").count()
    not_started = db.query(Task).filter(Task.status == "chưa bắt đầu").count()

    return {
        "tổng_số_nhiệm_vụ": total_tasks,
        "đang_thực_hiện": in_progress,
        "chưa_bắt_đầu": not_started,
        "đã_hoàn_thành": done,
        "tỷ_lệ_hoàn_thành": f"{(done / total_tasks * 100) if total_tasks > 0 else 0:.1f}%"
    }
