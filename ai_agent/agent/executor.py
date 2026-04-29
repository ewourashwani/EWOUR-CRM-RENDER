"""
agent/executor.py - Executes actions using crm_tools
"""

from typing import Any, Dict

# Import from tools
from ai_agent.tools.crm_tools import (
    get_all_leads,
    get_lead_by_company,
    get_payment_history,
    get_pending_payments,
    get_service_documents,
    get_status_report,
    get_today_leads,
    search_customer,
    is_role_scoped,
    set_user_context,
    reset_user_context,
)

# Import from utils
from ai_agent.utils.answers import get_answer


# Map actions to your database functions
TOOL_ACTION_MAP = {
    "today_leads": get_today_leads,
    "all_leads": get_all_leads,
    "pending_payment": get_pending_payments,
    "status_report": get_status_report,
    "lead_details": get_lead_by_company,
    "customer_search": search_customer,
    "payment_history": get_payment_history,
    "service_documents": get_service_documents,
}


def execute(action: str, user_text: str, role: str = "", employee_id: str = "") -> Dict[str, Any]:
    """Execute action by calling database functions"""
    
    token = set_user_context(role=role, employee_id=employee_id) if role or employee_id else None
    
    try:
        # Handle help responses
        if action == "llm_response":
            user_lower = user_text.lower().strip()
            if user_lower in ["help", "commands", "examples", "sample questions"]:
                return {
                    "source": "crm_help",
                    "response": get_answer("help")["message"]
                }
            if user_lower in ["hi", "hello", "hey", "start"]:
                return {
                    "source": "crm_help", 
                    "response": get_answer("welcome")["message"]
                }
            if any(phrase in user_lower for phrase in [
                "what can you do", "how can you help", "what do you do",
                "who are you", "about you", "how to use", "how do i use",
                "what should i ask", "why use this bot", "what is this bot",
                "explain",
            ]):
                return {
                    "source": "crm_help",
                    "response": get_answer("conversation")["message"]
                }
            return {
                "source": "crm_help",
                "response": get_answer("fallback", query=user_text)["message"]
            }
        
        # Execute database function
        if action not in TOOL_ACTION_MAP:
            return {
                "source": "crm_error",
                "response": "Action not supported"
            }
        
        tool_func = TOOL_ACTION_MAP[action]
        
        # Call with or without parameters
        if action in ["lead_details", "customer_search", "payment_history", "service_documents"]:
            result = tool_func(user_text)
        else:
            result = tool_func()
        
        # Handle empty results
        if not result or (isinstance(result, list) and len(result) == 0):
            no_data_message = get_answer("error", error_type="no_data")["message"]
            if is_role_scoped() and action in {"all_leads", "today_leads", "status_report", "lead_details", "customer_search"}:
                no_data_message = "No matching data found in your assigned leads."
            return {
                "source": "crm_tool",
                "response": no_data_message,
                "data": []
            }
        
        # Handle access denied
        if isinstance(result, dict) and "message" in result:
            if "denied" in result["message"].lower():
                return {
                    "source": "crm_error",
                    "response": get_answer("error", error_type="unauthorized")["message"]
                }
            return {
                "source": "crm_tool",
                "response": result["message"],
                "data": result
            }
        
        # Format response
        answer_type_map = {
            "today_leads": "lead_list",
            "all_leads": "lead_list",
            "pending_payment": "pending_payments",
            "status_report": "status_report",
            "lead_details": "lead_details",
            "customer_search": "customer_search",
            "payment_history": "payment_history",
            "service_documents": "service_documents",
        }
        
        answer_type = answer_type_map.get(action)
        if answer_type:
            formatted = get_answer(answer_type, result)
            return {
                "source": "crm_tool",
                "response": formatted["message"],
                "data": result,
                "count": len(result) if isinstance(result, list) else 1
            }
        
        return {
            "source": "crm_tool",
            "response": str(result),
            "data": result
        }
        
    except Exception as e:
        return {
            "source": "crm_error",
            "response": get_answer("error", error_type="database_error", details=str(e))["message"],
            "error": str(e)
        }
    finally:
        if token is not None:
            reset_user_context(token)
