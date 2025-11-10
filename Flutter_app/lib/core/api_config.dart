class ApiConfig {
  /// Base URL for the backend API.
  ///
  /// Default value is the ngrok URL you provided. You can override this at
  /// build time with `--dart-define=API_BASE_URL="https://..."`.
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'https://your-ngrok-url.ngrok.io',
  );
}
