# app/routers/ai_assistant.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
import json 

from app.services.database import get_db
from app.services.ai_service import generate_ai_response
from app.models import (
    users,
    groups,
    tasks,  # <-- SỬA: Bổ sung tasks
    task_assignments,
    messages,
    notifications
)

router = APIRouter(prefix="/ai", tags=["AI Assistant"])

def _get_full_database_context(db: Session):
    """
    Lấy toàn bộ dữ liệu thống kê từ database để AI "biết" chuyện gì đang xảy ra.
    """
    all_groups = db.query(groups.Group).all()
    group_stats = []

    for group in all_groups:
        all_tasks = db.query(tasks.Task).filter(tasks.Task.group_id == group.group_id).all()
        total_tasks = len(all_tasks)
        
        if total_tasks == 0:
            completion_rate = 0
            status = "Chưa có task"
        else:
            completed_tasks = len([
                t for t in all_tasks if t.status.lower() in ['hoàn thành', 'completed', 'done', 'đã hoàn thành']
            ])
            completion_rate = (completed_tasks / total_tasks) * 100
            status = f"{completed_tasks}/{total_tasks} task hoàn thành"

        group_stats.append({
            "group_id": group.group_id,
            "group_name": group.group_name,
            "total_tasks": total_tasks,
            "completion_rate_percent": f"{completion_rate:.0f}%",
            "status": status
        })

    # Chuyển đổi dữ liệu thành một chuỗi JSON để AI dễ đọc
    return json.dumps(group_stats, ensure_ascii=False, indent=2)


@router.post("/chat")
def chat_with_ai(payload: dict, db: Session = Depends(get_db)):
    """
    Người dùng trò chuyện tự nhiên với trợ lý AI.
    Chatbot SẼ ĐƯỢC cung cấp bối cảnh từ database để trả lời thông minh.
    """
    user_input = payload.get("message")
    if not user_input:
        raise HTTPException(status_code=400, detail="Thiếu nội dung tin nhắn")

    # Lấy bối cảnh dữ liệu từ database
    database_context = _get_full_database_context(db)

    prompt = f"""
    Bạn là một trợ lý AI phân tích dữ liệu cho hệ thống TeamWork Env.
    Người dùng không biết về database, họ chỉ đặt câu hỏi.
    
    DƯỚI ĐÂY LÀ DỮ LIỆU THỐNG KÊ TOÀN BỘ HỆ THỐNG:
    {database_context}

    ---

    YÊU CẦU CỦA NGƯỜI DÙNG:
    "{user_input}"

    ---

    CHỈ DẪN:
    1. Dựa **TUYỆT ĐỐI** vào dữ liệu thống kê ở trên để trả lời yêu cầu của người dùng.
    2. **KHÔNG ĐƯỢC** trả lời chung chung kiểu "Để làm điều đó, bạn hãy...". 
    3. Hãy trả lời trực tiếp vào vấn đề.
       - Ví dụ: Nếu người dùng hỏi "nhóm nào chậm nhất?", hãy trả lời "Các nhóm có tỷ lệ hoàn thành thấp nhất là: ..."
    4. Nếu dữ liệu không đủ để trả lời, hãy nói rằng "Tôi không tìm thấy thông tin này trong cơ sở dữ liệu."
    """
    
    result = generate_ai_response(prompt)
    return {"reply": result}

@router.get("/summary/{group_id}")
def summarize_group_progress(group_id: int, db: Session = Depends(get_db)):
    """
    Tóm tắt tiến độ nhóm từ dữ liệu thật (task, user, message, notification...).
    """
    # Lấy thông tin nhóm
    group = db.query(groups.Group).filter(groups.Group.group_id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Không tìm thấy nhóm này")

    # Lấy danh sách task
    all_tasks = db.query(tasks.Task).filter(tasks.Task.group_id == group_id).all()

    # Lấy danh sách phân công
    task_ids = [t.task_id for t in all_tasks]
    assignments = db.query(task_assignments.TaskAssignment).filter(
        task_assignments.TaskAssignment.task_id.in_(task_ids)
    ).all() if task_ids else []

    # Lấy danh sách thành viên (Tạm thời vẫn dùng code cũ của bạn:
    all_members = db.query(users.User).all()

    # Lấy tin nhắn gần nhất và thông báo nhóm
    latest_messages = (
        db.query(messages.Message)
        .filter(messages.Message.group_id == group_id)
        .order_by(messages.Message.created_at.desc())
        .limit(5)
        .all()
    )
    recent_notifications = (
        db.query(notifications.Notification)
        .filter(notifications.Notification.group_id == group_id)
        .order_by(notifications.Notification.created_at.desc())
        .limit(3)
        .all()
    )

    # Chuẩn bị dữ liệu cho AI
    task_info = []
    for t in all_tasks:
        assigned_members = [a.assignee_id for a in assignments if a.task_id == t.task_id]
        task_info.append({
            "title": t.title,
            "status": t.status,
            "deadline": t.deadline.strftime("%Y-%m-%d") if t.deadline else None,
            "members": assigned_members
        })

    # Tạo prompt cho AI
    prompt = f"""
    Đây là dữ liệu nhóm {group.group_id} - {group.group_name}:
    • Số lượng công việc: {len(all_tasks)}
    • Thông tin công việc: {task_info}
    • Tin nhắn gần nhất: {[m.content for m in latest_messages]}
    • Thông báo mới: {[n.content for n in recent_notifications]}
    • Danh sách thành viên nhóm: {[u.full_name for u in all_members]}

    Hãy tóm tắt tiến độ nhóm theo dạng sau:
    - Tổng số nhiệm vụ, tỷ lệ hoàn thành
    - Ai đang làm việc nhiều nhất
    - Deadline gần nhất
    - Các vấn đề tồn đọng hoặc rủi ro
    - Đề xuất hành động tiếp theo (nếu có)
    Viết câu trả lời ngắn gọn, tự nhiên, dễ hiểu bằng tiếng Việt.
    """

    result = generate_ai_response(prompt)
    return {
        "group_id": group_id,
        "group_name": group.group_name,
        "summary": result,
        "tasks": task_info,
        "latest_messages": [m.content for m in latest_messages],
        "notifications": [n.content for n in recent_notifications]
    }

@router.get("/summary/tasks/{group_id}")
def summarize_group_tasks(group_id: int, db: Session = Depends(get_db)):
    """
    AI tóm tắt tình hình CÔNG VIỆC của một nhóm cụ thể.
    (Endpoint này đang không được dùng bởi chatbot.html, nhưng vẫn giữ lại)
    """
    # Lấy thông tin nhóm 
    group = db.query(groups.Group).filter(groups.Group.group_id == group_id).first()
    if not group:
        raise HTTPException(status_code=404, detail="Không tìm thấy nhóm này")
    
    # Lấy tất cả tasks của nhóm (dựa trên tasks.py)
    all_tasks = db.query(tasks.Task).filter(tasks.Task.group_id == group_id).order_by(tasks.Task.deadline.asc()).all()

    if not all_tasks:
        return {
            "summary": f"Nhóm {group.group_name} (ID: {group_id}) hiện không có công việc nào."
        }

    # Chuẩn bị dữ liệu cho AI
    task_info = []
    for t in all_tasks:
        task_info.append({
            "task_id": t.task_id,
            "title": t.title,
            "status": t.status, # Giả sử status là 'chưa bắt đầu', 'đang thực hiện', 'hoàn thành'
            "deadline": t.deadline.strftime("%Y-%m-%d") if t.deadline else "Chưa set",
        })
    
    # Chuyển thành JSON cho AI dễ đọc
    tasks_json = json.dumps(task_info, ensure_ascii=False, indent=2)

    prompt = f"""
    Bạn là một trợ lý AI phân tích tiến độ công việc.
    Đây là toàn bộ danh sách công việc của nhóm "{group.group_name}" (ID: {group_id}):
    
    {tasks_json}
    ---
    Hãy phân tích và tóm tắt tình hình công việc của nhóm này, tập trung vào:
    - Tổng số công việc.
    - Có bao nhiêu công việc 'chưa bắt đầu', 'đang thực hiện', 'hoàn thành'?
    - Công việc nào có deadline gần nhất?
    - Có rủi ro nào không (ví dụ: nhiều việc 'chưa bắt đầu' dù deadline gần)?
    - Đề xuất hành động (ví dụ: "Cần ưu tiên task X...").
    
    Trả lời bằng tiếng Việt, dùng định dạng gạch đầu dòng (giống như tóm tắt nhóm).
    """

    result = generate_ai_response(prompt)
    return {
        "summary": result
    }

@router.get("/summary/task/{task_id}")
def summarize_single_task(task_id: int, db: Session = Depends(get_db)):
    """
    AI tóm tắt chi tiết một CÔNG VIỆC cụ thể (task).
    """
    # 1. Lấy thông tin task
    task = db.query(tasks.Task).filter(tasks.Task.task_id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy nhiệm vụ (task) với ID này")

    # 2. Lấy thông tin phân công
    assignments = db.query(task_assignments.TaskAssignment).filter(
        task_assignments.TaskAssignment.task_id == task_id
    ).all()
    
    assignee_ids = [a.assignee_id for a in assignments]
    
    # 3. Lấy tên người được giao
    assignees = db.query(users.User).filter(users.User.user_id.in_(assignee_ids)).all() if assignee_ids else []
    assignee_names = [u.full_name for u in assignees]

    # === (MỚI) LẤY THÊM DỮ LIỆU ===
    # 4. Lấy tên nhóm
    group = db.query(groups.Group).filter(groups.Group.group_id == task.group_id).first()
    group_name = group.group_name if group else "Không rõ"
    
    # 5. Lấy tên người tạo
    creator = db.query(users.User).filter(users.User.user_id == task.created_by).first() if task.created_by else None
    creator_name = creator.full_name if creator else "Không rõ"
    # === (HẾT PHẦN MỚI) ===


    # 6. Chuẩn bị dữ liệu cho AI (Đã cập nhật)
    task_detail = {
        "task_id": task.task_id,
        "title": task.title,
        "description": task.description if task.description else "Không có mô tả",
        "status": task.status,
        "deadline": task.deadline.strftime("%Y-%m-%d") if task.deadline else "Chưa set",
        "group_name": group_name, # <-- MỚI
        "creator_name": creator_name, # <-- MỚI
        "assignees": assignee_names if assignee_names else "Chưa giao cho ai"
    }

    task_json = json.dumps(task_detail, ensure_ascii=False, indent=2)

    # === (MỚI) CẬP NHẬT PROMPT ===
    prompt = f"""
    Bạn là một trợ lý AI, trình bày thông tin một cách chuyên nghiệp và có cấu trúc.
    Đây là dữ liệu chi tiết của một công việc:
    
    {task_json}
    ---
    Hãy tóm tắt chi tiết công việc này theo **định dạng khoa học 2 phần** sau đây. 
    Sử dụng markdown (ví dụ: **Tiêu đề**) để làm nổi bật:

    **Tóm tắt Nhiệm vụ: [Tên công việc] (ID: [Task ID])**

    **1. Thông tin chung:**
    - **Mô tả:** [Mô tả]
    - **Thuộc nhóm:** [Tên nhóm]
    - **Người tạo:** [Tên người tạo]

    **2. Tình trạng:**
    - **Trạng thái:** [Trạng thái]
    - **Deadline:** [Deadline]
    - **Phân công cho:** [Người được phân công]

    (Lưu ý: Chỉ điền thông tin, không thêm bình luận.)
    """

    result = generate_ai_response(prompt)
    return {
        "summary": result
    }