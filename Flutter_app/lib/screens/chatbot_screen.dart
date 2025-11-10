import 'package:flutter/material.dart';
import '../services/api_service.dart';
import 'dart:async'; 

class ChatbotScreen extends StatefulWidget {
  const ChatbotScreen({Key? key}) : super(key: key);

  @override
  State<ChatbotScreen> createState() => _ChatbotScreenState();
}

class _ChatbotScreenState extends State<ChatbotScreen> {
  final TextEditingController _controller = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  final List<Map<String, String>> _messages = [];
  bool _isLoading = false;
  //Thêm "task_summary"
  String _mode = "chat"; // "chat", "summary", hoặc "task_summary"

  @override
  void initState() {
    super.initState();
    // Thêm tin nhắn chào mừng khi khởi động
    _messages.add({
      "sender": "bot",
      "text": "Xin chào! Tôi là Trợ lý AI của TeamWork. Bạn cần tôi giúp gì?"
    });
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scrollController.hasClients) {
        _scrollController.jumpTo(_scrollController.position.maxScrollExtent);
      }
    });
  }

  Future<void> _clearChat() async {
    final confirm = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text("Cuộc trò chuyện mới"),
        content:
            const Text("Bạn có muốn xóa lịch sử và bắt đầu cuộc trò chuyện mới?"),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(context, false),
              child: const Text("Hủy")),
          ElevatedButton(
              onPressed: () => Navigator.pop(context, true),
              child: const Text("Xác nhận")),
        ],
      ),
    );

    if (confirm == true) {
      setState(() {
        _messages.clear();
        _messages.add({
          "sender": "bot",
          "text": "Xin chào! Tôi là Trợ lý AI của TeamWork. Bạn cần tôi giúp gì?"
        });
        _mode = "chat"; // Reset về chế độ chat
      });
    }
  }

  // === LOGIC GỬI TIN NHẮN ===
  Future<void> _sendMessage() async {
    final message = _controller.text.trim();
    // Chặn gửi tin nhắn rỗng ở mọi chế độ
    if (message.isEmpty) return;

    String entityId = "";

    if (_mode == "chat") {
      setState(() {
        _messages.add({"sender": "user", "text": message});
      });
    } else {
      // Chế độ "summary" hoặc "task_summary"
      entityId = message;
      // Không thêm ID vào lịch sử chat, chỉ hiển thị kết quả
    }

    setState(() {
      _controller.clear();
      _isLoading = true;
    });
    _scrollToBottom();

    try {
      String reply = "";
      // Phân luồng API
      if (_mode == "chat") {
        reply = await ApiService.sendMessage(message);
      } else if (_mode == "summary") {
        reply = await ApiService.getSummary(entityId);
      } else if (_mode == "task_summary") {
        reply = await ApiService.getTaskSummary(entityId);
      }

      setState(() {
        _messages.add({"sender": "bot", "text": reply});
      });
    } catch (e) {
      setState(() {
        _messages.add({
          "sender": "bot",
          "text": "Lỗi: ${e.toString().replaceAll("Exception: ", "")}"
        });
      });
    } finally {
      setState(() => _isLoading = false);
      _scrollToBottom();
    }
  }

  @override
  Widget build(BuildContext context) {
    // Dùng MediaQuery để tương thích
    final screenWidth = MediaQuery.of(context).size.width;

    return Scaffold(
      backgroundColor: Colors.red[50], 
      body: SafeArea(
        child: Center(
          child: Container(
            // Chiều rộng linh hoạt
            width: screenWidth > 440 ? 420 : screenWidth,
            height: double.infinity, 
            margin: screenWidth > 440 ? const EdgeInsets.all(8) : EdgeInsets.zero,
            decoration: BoxDecoration(
              color: Colors.white,
              // Bỏ bo góc trên mobile
              borderRadius:
                  screenWidth > 440 ? BorderRadius.circular(20) : BorderRadius.zero,
              boxShadow: screenWidth > 440
                  ? const [
                      BoxShadow(
                          color: Colors.black26,
                          offset: Offset(0, 4),
                          blurRadius: 12)
                    ]
                  : null,
            ),
            child: Column(
              children: [
                _buildHeader(), 
                Expanded(child: _buildChatBody()),
                _buildInputArea(), 
                const Padding(
                  padding: EdgeInsets.all(5),
                  child: Text(
                    "© TeamWork Assistant 2025",
                    style: TextStyle(fontSize: 12, color: Colors.grey),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  // === HEADER GIAO DIỆN ===
  Widget _buildHeader() {
    return Container(
      decoration: BoxDecoration(
        color: Colors.red[700], 

        borderRadius: BorderRadius.vertical(
            top: Radius.circular(
                MediaQuery.of(context).size.width > 440 ? 20 : 0)),
      ),
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [

          const Flexible(
            child: Text(
              "TeamWork AI Assistant",
              style: TextStyle(
                color: Colors.white,
                fontSize: 18, 
                fontWeight: FontWeight.bold,
              ),
              overflow: TextOverflow.ellipsis,
            ),
          ),
          const SizedBox(width: 10),

          Wrap(
            spacing: 4.0, 
            runSpacing: 4.0, 
            alignment: WrapAlignment.end,
            children: [
              _buildModeButton("Chat", "chat"),
              _buildModeButton("Nhóm", "summary"),
              _buildModeButton("Nhiệm vụ", "task_summary"), 

              _buildActionButton(
                icon: Icons.add_comment,
                onPressed: _clearChat,
                tooltip: "Trò chuyện mới",
              ),

              _buildActionButton(
                icon: Icons.close,
                onPressed: () => Navigator.pop(context),
                tooltip: "Thoát",
              ),
            ],
          )
        ],
      ),
    );
  }

  Widget _buildModeButton(String label, String mode) {
    final bool isActive = _mode == mode;
    return ElevatedButton(
      style: ElevatedButton.styleFrom(
        backgroundColor: isActive
            ? Colors.red[900]
            : Colors.red, 
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(10),
        ),
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
        minimumSize: Size.zero, 
        tapTargetSize: MaterialTapTargetSize.shrinkWrap,
      ),
      onPressed: () {
        setState(() {
          _mode = mode;
          String text = "";
          if (mode == "chat") {
            text = "Đã chuyển sang chế độ chat.";
          } else if (mode == "summary") {
            text = "Đã chuyển sang chế độ nhóm.";
          } else {
            text = "Đã chuyển sang chế độ nhiệm vụ.";
          }
          _messages.add({"sender": "bot", "text": text});
          _scrollToBottom();
        });
      },
      child: Text(label,
          style: const TextStyle(color: Colors.white, fontSize: 12)),
    );
  }

  Widget _buildActionButton({
    required IconData icon,
    required VoidCallback onPressed,
    required String tooltip,
  }) {
    return Container(
      width: 30, 
      height: 30,
      margin: const EdgeInsets.only(left: 4),
      child: IconButton(
        tooltip: tooltip,
        iconSize: 18,
        padding: EdgeInsets.zero,
        style: IconButton.styleFrom(
          backgroundColor: Colors.red[900], 
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(10),
          ),
        ),
        icon: Icon(icon, color: Colors.white),
        onPressed: onPressed,
      ),
    );
  }

  Widget _buildChatBody() {
    return Container(
      padding: const EdgeInsets.all(10),
      child: ListView.builder(
        controller: _scrollController,
        itemCount: _messages.length + (_isLoading ? 1 : 0),
        itemBuilder: (context, index) {
          if (_isLoading && index == _messages.length) {
            return const _TypingIndicator();
          }
          final msg = _messages[index];
          final isUser = msg["sender"] == "user";
          return Align(
            alignment: isUser ? Alignment.centerRight : Alignment.centerLeft,
            child: Container(
              margin: const EdgeInsets.symmetric(vertical: 5, horizontal: 8),
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: isUser
                    ? Colors.red[700] 
                    : const Color(0xFFF1F5F9),
                borderRadius: BorderRadius.only(
                  topLeft: const Radius.circular(12),
                  topRight: const Radius.circular(12),
                  bottomLeft: Radius.circular(isUser ? 12 : 0),
                  bottomRight: Radius.circular(isUser ? 0 : 12),
                ),
              ),
              child: SelectableText(
                
                msg["text"] ?? "",
                style: TextStyle(
                    color: isUser ? Colors.white : Colors.black87,
                    height: 1.4),
              ),
            ),
          );
        },
      ),
    );
  }

  Widget _buildInputArea() {
    String hintText = "Nhập tin nhắn...";
    if (_mode == "summary") {
      hintText = "Nhập ID nhóm ...";
    } else if (_mode == "task_summary") {
      hintText = "Nhập ID nhiệm vụ cần tóm tắt...";
    }

    return Container(
      decoration: const BoxDecoration(
        color: Color(0xFFF8FAFC),
        border: Border(top: BorderSide(color: Color(0xFFE2E8F0))),
      ),
      padding: const EdgeInsets.all(10),
      child: Row(
        children: [
          Expanded(
            child: TextField(
              controller: _controller,
              decoration: InputDecoration(
                hintText: hintText, 
                border:
                    OutlineInputBorder(borderRadius: BorderRadius.circular(20)),
                filled: true,
                fillColor: Colors.white,
                contentPadding: const EdgeInsets.symmetric(horizontal: 15, vertical: 12),
              ),
              // Tự động gửi khi nhấn Enter (trên bàn phím ảo)
              onSubmitted: (_) => _sendMessage(),
            ),
          ),
          const SizedBox(width: 8),
          // Nút gửi (dùng Icon)
          FloatingActionButton(
            mini: true,
            onPressed: _sendMessage,
            backgroundColor: Colors.red[700],
            elevation: 1,
            child: const Icon(Icons.send, color: Colors.white, size: 20),
          ),
        ],
      ),
    );
  }
}

// === WIDGET HIỆU ỨNG 3 CHẤM ===
class _TypingIndicator extends StatefulWidget {
  const _TypingIndicator({Key? key}) : super(key: key);

  @override
  _TypingIndicatorState createState() => _TypingIndicatorState();
}

class _TypingIndicatorState extends State<_TypingIndicator>
    with SingleTickerProviderStateMixin {
  late AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1200),
    )..repeat();
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Align(
      alignment: Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.symmetric(vertical: 5, horizontal: 8),
        padding: const EdgeInsets.symmetric(vertical: 15, horizontal: 10),
        decoration: BoxDecoration(
          color: const Color(0xFFF1F5F9),
          borderRadius: BorderRadius.circular(12),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: List.generate(3, (index) {
            return FadeTransition(
              opacity: Tween(begin: 0.3, end: 1.0).animate(
                CurvedAnimation(
                  parent: _controller,
                  curve: Interval(
                    index * 0.2,
                    (index + 1) * 0.2 + 0.4,
                    curve: Curves.easeInOut,
                  ),
                ),
              ),
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 2), 
                child: SizedBox(
                  width: 8,
                  height: 8,
                  child: CircleAvatar(backgroundColor: Colors.grey),
                ),
              ),
            );
          }),
        ),
      ),
    );
  }
}