"""
Centralized answer formatting for CRM AI bot.
"""

from typing import Any, Dict, List


class AnswerRepository:
    """Formats raw CRM tool data into readable chat responses."""

    @staticmethod
    def format_lead_list(leads: List[Dict]) -> Dict[str, Any]:
        if not leads:
            return {"message": "No leads found in the database.", "data": [], "count": 0}

        lines = [f"Found {len(leads)} Leads", ""]
        for index, lead in enumerate(leads[:10], 1):
            lines.extend(
                [
                    f"{index}. {lead.get('company_name', 'Unknown')}",
                    f"   Contact: {lead.get('auth_person_name', 'N/A')}",
                    f"   Mobile: {lead.get('auth_person_number', 'N/A')}",
                    f"   Email: {lead.get('email', 'N/A')}",
                    f"   Service: {lead.get('service', 'N/A')}",
                    f"   Status: {lead.get('status', 'N/A')}",
                    f"   Date: {lead.get('date', lead.get('created_at', 'N/A'))}",
                    "",
                ]
            )

        if len(leads) > 10:
            lines.append(f"And {len(leads) - 10} more leads...")

        return {"message": "\n".join(lines), "data": leads, "count": len(leads)}

    @staticmethod
    def format_pending_payments(payments: List[Dict]) -> Dict[str, Any]:
        if not payments:
            return {"message": "No pending payments found. All payments are up to date.", "data": [], "count": 0}

        total_due = 0
        lines = ["Pending Payments", ""]
        for index, payment in enumerate(payments[:10], 1):
            govt_amount = float(payment.get("govt_amount", 0) or 0)
            professional_amount = float(payment.get("professional_amount", 0) or 0)
            amount_due = govt_amount + professional_amount
            total_due += amount_due
            lines.extend(
                [
                    f"{index}. {payment.get('company_name', 'Unknown')}",
                    f"   Total Due: Rs. {amount_due:,.2f}",
                    f"   Govt Amount: Rs. {govt_amount:,.2f}",
                    f"   Professional Amount: Rs. {professional_amount:,.2f}",
                    f"   Govt Status: {payment.get('govt_payment_status', 'Pending')}",
                    f"   Professional Status: {payment.get('professional_payment_status', 'Pending')}",
                    "",
                ]
            )

        lines.append(f"Total Outstanding: Rs. {total_due:,.2f}")
        return {"message": "\n".join(lines), "data": payments, "count": len(payments), "total_due": total_due}

    @staticmethod
    def format_status_report(report: Dict) -> Dict[str, Any]:
        if not report or not report.get("by_status"):
            return {"message": "No status report data available.", "data": report}

        total = report.get("total", 0) or 0
        lines = ["Lead Status Report", ""]
        for row in report.get("by_status", []):
            count = row.get("total", 0)
            percentage = (count / total * 100) if total else 0
            lines.append(f"{row.get('status', 'Unknown')}: {count} leads ({percentage:.1f}%)")
        lines.extend(["", f"Total Leads: {total}"])
        return {"message": "\n".join(lines), "data": report, "total": total}

    @staticmethod
    def format_lead_details(leads: List[Dict]) -> Dict[str, Any]:
        if not leads:
            return {"message": "No lead details found for the specified company.", "data": None}

        lead = leads[0]
        status = lead.get("status") or "N/A"
        file_status = lead.get("file_status") or "N/A"
        govt_payment = lead.get("govt_payment_status") or "N/A"
        professional_payment = lead.get("professional_payment_status") or "N/A"

        if lead.get("account_executive_name") or govt_payment != "N/A" or professional_payment != "N/A":
            current_stage = "Accounts"
        elif lead.get("operation_executive_name") or file_status != "N/A":
            current_stage = "Operations"
        else:
            current_stage = "Marketing"

        lines = [
            f"Lead Details: {lead.get('company_name', 'Unknown')}",
            "",
            "Current Lead Status",
            f"Current Stage: {current_stage}",
            f"Lead Status: {status}",
            f"File Status: {file_status}",
            f"Govt Payment: {govt_payment}",
            f"Professional Payment: {professional_payment}",
            "",
            "Basic Information",
            f"Contact Person: {lead.get('auth_person_name', 'N/A')}",
            f"Contact Number: {lead.get('auth_person_number', 'N/A')}",
            f"Email: {lead.get('email', 'N/A')}",
            f"Service: {lead.get('service', 'N/A')}",
            f"Lead Date: {lead.get('date', lead.get('created_at', 'N/A'))}",
            "",
            "Assigned Executives",
            f"Marketing: {lead.get('marketing_executive_name', 'N/A')}",
            f"Operations: {lead.get('operation_executive_name', 'N/A')}",
            f"Accounts: {lead.get('account_executive_name', 'N/A')}",
        ]
        return {"message": "\n".join(lines), "data": lead}

    @staticmethod
    def format_customer_search(customers: List[Dict]) -> Dict[str, Any]:
        if not customers:
            return {"message": "No customers found matching your search criteria.", "data": [], "count": 0}
        return AnswerRepository.format_lead_list(customers)

    @staticmethod
    def format_payment_history(history: List[Dict]) -> Dict[str, Any]:
        if not history:
            return {"message": "No payment history found for this customer.", "data": [], "count": 0}

        total_amount = 0
        lines = ["Payment History", ""]
        for index, payment in enumerate(history[:10], 1):
            amount = float(payment.get("total_amount", 0) or 0)
            total_amount += amount
            lines.extend(
                [
                    f"{index}. {payment.get('company_name', 'Unknown')}",
                    f"   Total Amount: Rs. {amount:,.2f}",
                    f"   Payment Date: {payment.get('payment_date', 'N/A')}",
                    f"   Govt Status: {payment.get('govt_payment_status', 'N/A')}",
                    f"   Professional Status: {payment.get('professional_payment_status', 'N/A')}",
                    "",
                ]
            )
        lines.append(f"Total Amount: Rs. {total_amount:,.2f}")
        return {"message": "\n".join(lines), "data": history, "count": len(history), "total_amount": total_amount}

    @staticmethod
    def format_service_documents(documents: Dict) -> Dict[str, Any]:
        if not documents:
            return {"message": "No document requirements found for this service.", "data": []}

        if documents.get("message"):
            message = documents["message"]
            return {"message": message[0] if isinstance(message, list) else message, "data": None}

        lines = ["Required Documents", ""]
        for service, docs in documents.items():
            lines.append(service.upper())
            for index, doc in enumerate(docs, 1):
                lines.append(f"{index}. {doc}")
            lines.append("")
        return {"message": "\n".join(lines), "data": documents}

    @staticmethod
    def welcome_message() -> Dict[str, Any]:
        return {
            "message": (
                "Welcome to CRM AI Assistant!\n\n"
                "Try: all leads, today leads, pending payments, status report, "
                "lead details [company], search customer [name/mobile/email], "
                "payment history [company], fssai, plastic epr registration, plastic epr return."
            ),
            "type": "welcome",
        }

    @staticmethod
    def help_message() -> Dict[str, Any]:
        return {
            "message": (
                "Available commands:\n"
                "- all leads\n"
                "- today leads\n"
                "- total leads or status report\n"
                "- lead details [company name]\n"
                "- search customer [name/email/mobile]\n"
                "- pending payments\n"
                "- payment history [company name]\n"
                "- fssai, gst registration, plastic epr registration, plastic epr return, "
                "battery epr registration, battery epr return, e-waste registration, e-waste return"
            ),
            "type": "help",
        }

    @staticmethod
    def conversation_message() -> Dict[str, Any]:
        return {
            "message": (
                "I am your CRM assistant. I help employees quickly check CRM work without opening many pages.\n\n"
                "What I can help with:\n"
                "- Show your assigned leads: ask `all leads` or `today leads`\n"
                "- Check lead counts: ask `total leads` or `status report`\n"
                "- Check one lead status: type the company/lead name, or `lead details ABC Pvt Ltd`\n"
                "- Find a customer: ask `search customer name/mobile/email`\n"
                "- Check payments: ask `pending payments` or `payment history company name`\n"
                "- Get document lists: ask `fssai`, `gst registration`, `plastic epr return`, etc.\n\n"
                "Access is role based. Marketing, Operations, and Accounts employees only see leads assigned to them. Admin and HR can view broader CRM data."
            ),
            "type": "conversation",
        }

    @staticmethod
    def fallback_response(query: str) -> Dict[str, Any]:
        return {
            "message": f"I could not find CRM data for '{query}'. Try a company name or type help.",
            "type": "fallback",
        }

    @staticmethod
    def error_response(error_type: str, details: str = None) -> Dict[str, Any]:
        errors = {
            "no_data": {"message": "No matching data found in the database.", "type": "error"},
            "unauthorized": {"message": "Access denied. You do not have permission.", "type": "error"},
            "database_error": {
                "message": f"Database error: {details}" if details else "Database error occurred.",
                "type": "error",
            },
        }
        return errors.get(error_type, {"message": "An error occurred.", "type": "error"})


def get_answer(answer_type: str, data: Any = None, **kwargs) -> Dict[str, Any]:
    repo = AnswerRepository()
    answer_map = {
        "lead_list": repo.format_lead_list,
        "pending_payments": repo.format_pending_payments,
        "status_report": repo.format_status_report,
        "lead_details": repo.format_lead_details,
        "customer_search": repo.format_customer_search,
        "payment_history": repo.format_payment_history,
        "service_documents": repo.format_service_documents,
        "welcome": repo.welcome_message,
        "help": repo.help_message,
        "conversation": repo.conversation_message,
        "fallback": lambda: repo.fallback_response(kwargs.get("query", "")),
        "error": lambda: repo.error_response(kwargs.get("error_type", ""), kwargs.get("details", "")),
    }

    if answer_type in answer_map:
        if data is not None:
            return answer_map[answer_type](data)
        return answer_map[answer_type]()
    return repo.fallback_response("unknown")
