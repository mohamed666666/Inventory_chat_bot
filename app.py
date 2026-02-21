"""
Main HTTP server using http.server for the Inventory Chatbot API.
"""
import json
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from typing import Dict, List, Any
import sqlite3

from models import ChatRequest, ChatResponse, TokenUsage
from database import create_database
from llm_client import LLMClient
from usecases import SendMessageUseCase

# Global state
sessions: Dict[str, List[Dict[str, str]]] = {}
db_connection: sqlite3.Connection = None
llm_client: LLMClient = None
send_message_use_case: SendMessageUseCase = None


class ChatHandler(BaseHTTPRequestHandler):
    """HTTP request handler for chat endpoint"""
    
    def do_POST(self):
        """Handle POST requests"""
        if self.path == '/api/chat':
            self.handle_chat()
        else:
            self.send_error(404, "Not Found")
    
    def handle_chat(self):
        """Handle chat API endpoint"""
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            request_data = json.loads(body.decode("utf-8"))

            chat_request = ChatRequest(**request_data)
             
            response = send_message_use_case.execute(
                session_id=chat_request.session_id,
                user_message=chat_request.message
            )

            try:
                response_data = response.model_dump()
            except AttributeError:
                response_data = response.dict()

            self.send_json_response(response_data, 200)

        except json.JSONDecodeError:
            self.send_error(400, "Invalid JSON")

        except Exception as e:
            self.send_error(500, f"Internal Server Error: {str(e)}")
    
    def _format_history(self, history: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Format session history for LLM"""
        # Keep last 5 exchanges to avoid token limit
        recent_history = history[-10:] if len(history) > 10 else history
        return recent_history
    
    def send_json_response(self, data: Dict[str, Any], status_code: int = 200):
        """Send JSON response"""
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))
    
    def log_message(self, format, *args):
        """Override to customize logging"""
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")


def main():
    """Initialize and start the server"""
    global db_connection, llm_client, send_message_use_case
    
    # Initialize database
    print("Initializing database...")
    db_connection = create_database()
    print("Database initialized with mock data.")
    
    # Initialize LLM client
    print("Initializing LLM client...")
    llm_client = LLMClient()
    print(f"LLM client initialized: {llm_client.provider} ({llm_client.model})")
    
    # Initialize use case
    send_message_use_case = SendMessageUseCase(
        llm_client=llm_client,
        db_connection=db_connection,
        sessions=sessions
    )
    
    # Start server
    server_address = ('', 8000)
    httpd = HTTPServer(server_address, ChatHandler)
    print(f"Server starting on http://localhost:8000")
    print("API endpoint: POST /api/chat")
    print("Press Ctrl+C to stop")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.shutdown()
        if db_connection:
            db_connection.close()


if __name__ == '__main__':
    main()
