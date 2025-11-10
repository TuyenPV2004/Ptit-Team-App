import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  // Đảm bảo URL này là MỚI NHẤT từ Ngrok
  static const String baseUrl = "https://your-ngrok-url.ngrok.io";

  static Future<String> sendMessage(String message) async {
    print("Gửi tới: $baseUrl/ai/chat");
    final url = Uri.parse('$baseUrl/ai/chat');
    final res = await http.post(
      url,
      headers: {
        "Content-Type": "application/json",
        "ngrok-skip-browser-warning": "true",
      },
      body: jsonEncode({"message": message}),
    );

    if (res.statusCode == 200) {
      final data = jsonDecode(utf8.decode(res.bodyBytes)); 
      return data["reply"] ?? "Không có phản hồi.";
    } else {
      throw Exception("Lỗi máy chủ: ${res.statusCode}");
    }
  }

  static Future<String> getSummary(String groupId) async {
    final url = Uri.parse('$baseUrl/ai/summary/$groupId');
    final res = await http.get(url, headers: {
      "ngrok-skip-browser-warning": "true",
    });

    if (res.statusCode == 200) {
      final data = jsonDecode(utf8.decode(res.bodyBytes)); 
      return data["summary"] ?? "Không có dữ liệu tóm tắt.";
    } else {
      final data = jsonDecode(utf8.decode(res.bodyBytes));
      throw Exception(data["detail"] ?? "Lỗi máy chủ: ${res.statusCode}");
    }
  }

  static Future<String> getTaskSummary(String taskId) async {
    final url = Uri.parse('$baseUrl/ai/summary/task/$taskId');
    
    final res = await http.get(url, headers: {
      "ngrok-skip-browser-warning": "true",
    });

    if (res.statusCode == 200) {
      final data = jsonDecode(utf8.decode(res.bodyBytes)); 
      return data["summary"] ?? "Không có dữ liệu tóm tắt.";
    } else {
      final data = jsonDecode(utf8.decode(res.bodyBytes));
      throw Exception(data["detail"] ?? "Lỗi máy chủ: ${res.statusCode}");
    }
  }

}