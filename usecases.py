# use_cases/send_message.py

import time
from typing import Dict, Any, List
from models import ChatResponse, TokenUsage
from database import execute_query, get_database_schema

class SendMessageUseCase:
    def __init__(self, llm_client, db_connection, sessions):
        self.llm_client = llm_client
        self.db_connection = db_connection
        self.sessions = sessions

    def execute(self, session_id: str, user_message: str) -> ChatResponse:
        total_start_time = time.time()

        # Get database schema
        schema = get_database_schema(self.db_connection)

        # First LLM call: Relevance/Guardrail Check
        guard_start_time = time.time()
        guard_response = self.llm_client.classify_relevance(
            user_question=user_message,
            schema=schema
        )
        guard_latency_ms = (time.time() - guard_start_time) * 1000

        # Check if it's a greeting - return friendly greeting response
        if guard_response.get('is_greeting', False):
            return ChatResponse(
                natural_language_answer="Hello! I'm here to help you with inventory management questions. You can ask me about assets, sites, vendors, bills, purchase orders, or sales orders. How can I assist you today?",
                sql_query=None,
                token_usage=TokenUsage(
                    prompt_tokens=guard_response['token_usage']['prompt_tokens'],
                    completion_tokens=guard_response['token_usage']['completion_tokens'],
                    total_tokens=guard_response['token_usage']['total_tokens']
                ),
                latency_ms=(time.time() - total_start_time) * 1000,
                provider=guard_response['provider'],
                model=guard_response['model'],
                status="ok"
            )
        
        # Check if question is related to inventory system
        if not guard_response.get('is_related', False):
            # Return early with not_related status
            return ChatResponse(
                natural_language_answer="Your question is not related to the inventory management system.",
                sql_query=None,
                token_usage=TokenUsage(
                    prompt_tokens=guard_response['token_usage']['prompt_tokens'],
                    completion_tokens=guard_response['token_usage']['completion_tokens'],
                    total_tokens=guard_response['token_usage']['total_tokens']
                ),
                latency_ms=(time.time() - total_start_time) * 1000,
                provider=guard_response['provider'],
                model=guard_response['model'],
                status="not_related"
            )

        # Second LLM call: Generate SQL
        sql_start_time = time.time()
        sql_response = self.llm_client.generate_sql(
            user_question=user_message,
            schema=schema
        )
        sql_latency_ms = (time.time() - sql_start_time) * 1000

        if 'error' in sql_response or not sql_response.get('sql'):
            # Return error response with combined tokens from guard + sql
            combined_error_tokens = TokenUsage(
                prompt_tokens=guard_response['token_usage']['prompt_tokens'] + sql_response['token_usage']['prompt_tokens'],
                completion_tokens=guard_response['token_usage']['completion_tokens'] + sql_response['token_usage']['completion_tokens'],
                total_tokens=guard_response['token_usage']['total_tokens'] + sql_response['token_usage']['total_tokens']
            )
            return ChatResponse(
                natural_language_answer=f"Error generating SQL: {sql_response.get('error', 'Unknown error')}",
                sql_query="",
                token_usage=combined_error_tokens,
                latency_ms=(time.time() - total_start_time) * 1000,
                provider=sql_response['provider'],
                model=sql_response['model'],
                status="error"
            )

        sql_query = sql_response['sql']

        # Validate SQL - must start with SELECT
        sql_upper = sql_query.strip().upper()
        if not sql_upper.startswith('SELECT'):
            # Return error with combined tokens
            combined_error_tokens = TokenUsage(
                prompt_tokens=guard_response['token_usage']['prompt_tokens'] + sql_response['token_usage']['prompt_tokens'],
                completion_tokens=guard_response['token_usage']['completion_tokens'] + sql_response['token_usage']['completion_tokens'],
                total_tokens=guard_response['token_usage']['total_tokens'] + sql_response['token_usage']['total_tokens']
            )
            return ChatResponse(
                natural_language_answer="Error: Only SELECT queries are allowed.",
                sql_query=sql_query,
                token_usage=combined_error_tokens,
                latency_ms=(time.time() - total_start_time) * 1000,
                provider=sql_response['provider'],
                model=sql_response['model'],
                status="error"
            )

        # Execute SQL query
        try:
            query_results = execute_query(self.db_connection, sql_query)
        except Exception as e:
            # Return error with combined tokens from guard + sql
            combined_error_tokens = TokenUsage(
                prompt_tokens=guard_response['token_usage']['prompt_tokens'] + sql_response['token_usage']['prompt_tokens'],
                completion_tokens=guard_response['token_usage']['completion_tokens'] + sql_response['token_usage']['completion_tokens'],
                total_tokens=guard_response['token_usage']['total_tokens'] + sql_response['token_usage']['total_tokens']
            )
            return ChatResponse(
                natural_language_answer=f"Error executing query: {str(e)}",
                sql_query=sql_query,
                token_usage=combined_error_tokens,
                latency_ms=(time.time() - total_start_time) * 1000,
                provider=sql_response['provider'],
                model=sql_response['model'],
                status="error"
            )

        # Third LLM call: Generate natural language answer
        answer_start_time = time.time()
        answer_response = self.llm_client.generate_answer(
            user_message=user_message,
            sql_query=sql_query,
            query_results=query_results,
            conversation_history=None  # No conversation history as per requirements
        )
        answer_latency_ms = (time.time() - answer_start_time) * 1000

        # Combine token usage from all three calls
        combined_token_usage = TokenUsage(
            prompt_tokens=guard_response['token_usage']['prompt_tokens'] + sql_response['token_usage']['prompt_tokens'] + answer_response['token_usage']['prompt_tokens'],
            completion_tokens=guard_response['token_usage']['completion_tokens'] + sql_response['token_usage']['completion_tokens'] + answer_response['token_usage']['completion_tokens'],
            total_tokens=guard_response['token_usage']['total_tokens'] + sql_response['token_usage']['total_tokens'] + answer_response['token_usage']['total_tokens']
        )

        # Combined latency from all three calls
        total_latency_ms = (time.time() - total_start_time) * 1000

        return ChatResponse(
            natural_language_answer=answer_response['answer'],
            sql_query=sql_query,
            token_usage=combined_token_usage,
            latency_ms=total_latency_ms,
            provider=answer_response['provider'],
            model=answer_response['model'],
            status="ok" if 'error' not in answer_response else "error"
        )