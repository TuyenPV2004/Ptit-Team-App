"""
Khởi tạo cơ sở dữ liệu NeonDB cho TeamWork Assistant.
Tạo các bảng: users, groups, tasks, task_assignments.
"""

from app.services.database import engine, Base
from app.models import users, groups, tasks, task_assignments
import logging

# Thiết lập logging để in rõ ràng ra terminal
logging.basicConfig(level=logging.INFO, format="%(message)s")


def init_database():
    logging.info("🛠  Đang kiểm tra và khởi tạo cấu trúc bảng...")

    try:
        # Tạo tất cả các bảng nếu chưa có
        Base.metadata.create_all(bind=engine)

        logging.info("Đã đồng bộ cấu trúc ORM với cơ sở dữ liệu Neon DB!")
        logging.info("Các bảng hiện tại:")
        for table in Base.metadata.tables.keys():
            logging.info(f"   - {table}")

    except Exception as e:
        logging.error("Lỗi khi khởi tạo cơ sở dữ liệu:")
        logging.error(e)


if __name__ == "__main__":
    init_database()
