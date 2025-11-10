# Dự Án PTIT Team

Dự án bao gồm backend FastAPI với cơ sở dữ liệu PostgreSQL và ứng dụng di động Flutter.

## 🏗️ Cấu Trúc Dự Án

```
├── Backend_app/      # Backend FastAPI
├── Flutter_app/      # Ứng dụng di động Flutter
└── TeamWork Assistant_app/  # Dịch vụ bổ sung
```

## 🚀 Cài Đặt Backend (FastAPI + PostgreSQL)

### Yêu Cầu Hệ Thống
- Python 3.x
- PostgreSQL
- Git

### 🛠️ Cài Đặt Môi Trường Phát Triển

1. **Clone the repository**
```bash
git clone https://github.com/dukkc5/Python-big-project.git
cd your-repo
```

2. **Create virtual environment**
```powershell
# Windows (PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Environment Configuration**
- Copy the example environment file:
```bash
cp .env.example .env
```
- Configure your `.env` file:
```env
DATABASE_URL=postgresql://neondb_owner:your_new_password@your_host/neondb?sslmode=require
SECRET_KEY=your_strong_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

💡 **Generate a strong SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

5. **Run the Backend Services**

Start the main application:
```bash
# Terminal 1 - Main App (Port 8000)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Start the chatbot service:
```bash
# Terminal 2 - Chatbot (Port 8001)
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

For exposing local servers using ngrok:
```bash
# For main app
ngrok http 8000 --config "path_to_your_ngrok.yml"

# For chatbot
ngrok http 8001 --config "path_to_your_chatbot_ngrok.yml"
```

Access API documentation:
- Main App: http://127.0.0.1:8000/docs
- Chatbot: http://127.0.0.1:8001/docs

Bổ sung flie .env trong TeamWork Assistant:
DATABASE_URL= đường link kết nối tới Neon Consol
GROQ_API_KEY= Tạo tk groq api và dán key vào

## 📱 Cài Đặt Ứng Dụng Flutter

### Yêu Cầu Hệ Thống
- Flutter SDK
- Android Studio/VS Code
- Android SDK/Xcode (cho iOS)

### Build Ứng Dụng

1. **Debug Build**
```bash
flutter build apk --debug --dart-define=API_BASE_URL=your_ngrok_url
```

2. **Release Build**
```bash
flutter build apk --dart-define=API_BASE_URL=your_ngrok_url
```

## 🤝 Quy Trình Làm Việc Với Git

### Quản Lý Nhánh

1. **Bắt đầu từ nhánh main đã cập nhật**
```bash
git checkout main
git pull origin main
```

2. **Create feature branch**
```bash
git checkout -b feature/your-feature
```

3. **Regular commits**
```bash
git add .
git commit -m "Descriptive commit message"
```

4. **Sync with main before pushing**
```bash
git checkout main
git pull origin main
git checkout feature/your-feature
git rebase main  # or git merge main
```

5. **Push and create PR**
```bash
git push -u origin feature/your-feature
```

### Quy Tắc Đặt Tên Nhánh
- ✅ `feature/đăng-nhập-người-dùng`
- ✅ `fix/lỗi-kết-nối-db`
- ✅ `docs/cập-nhật-readme`

## ⚠️ Cảnh Báo Bảo Mật

1. Never commit `.env` or `config.py` files containing secrets
2. If secrets are accidentally committed:
   - Reset Neon database password immediately
   - Create new GitHub repository
   - Delete old repository
3. Always treat exposed secrets as compromised

## 🔄 Post-PR Merge Cleanup

```bash
git checkout main
git pull origin main
git branch -d feature/your-feature          # delete local branch
git push origin --delete feature/your-feature  # delete remote branch
```
