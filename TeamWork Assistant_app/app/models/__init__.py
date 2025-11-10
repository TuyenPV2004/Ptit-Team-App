"""
Khởi tạo ORM models cho toàn bộ hệ thống TeamWork Assistant.
Đảm bảo các model được import theo thứ tự tránh circular import.
"""

from app.models.users import User
from app.models.groups import Group
from app.models.tasks import Task
from app.models.task_assignments import TaskAssignment
from app.models.messages import Message
from app.models.notifications import Notification

# Import mở rộng (nếu có file group_members.py, chat_logs.py, ...)
try:
    from app.models.group_members import GroupMember
except ImportError:
    GroupMember = None
