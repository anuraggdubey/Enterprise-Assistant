import uuid
from datetime import datetime
from mock_data import EMPLOYEES, TICKETS, DEPARTMENTS, _ticket_counter

def get_employee_info(query: str) -> dict:
    """Retrieve detailed information about an employee by their name, employee ID (e.g. EMP001), or department. Returns profile, role, manager, hire date, skills, and contact info.

    Args:
        query: Employee name, ID (EMP001), or department name (Engineering, Sales, HR).
    """
    query_lower = query.lower().strip()

    if query.upper() in EMPLOYEES:
        emp = EMPLOYEES[query.upper()]
        return {"found": True, "employees": [_enrich_employee(emp)]}

    name_matches = [
        _enrich_employee(e)
        for e in EMPLOYEES.values()
        if query_lower in e["name"].lower()
    ]
    if name_matches:
        return {"found": True, "employees": name_matches}

    dept_matches = [
        _enrich_employee(e)
        for e in EMPLOYEES.values()
        if query_lower in e["department"].lower()
    ]
    if dept_matches:
        return {
            "found": True,
            "department": query,
            "employees": dept_matches,
            "count": len(dept_matches),
        }

    return {
        "found": False,
        "message": f"No employee found matching '{query}'. Try a name, employee ID (EMP001), or department.",
    }

def _enrich_employee(emp: dict) -> dict:
    enriched = emp.copy()
    if emp.get("manager") and emp["manager"] in EMPLOYEES:
        enriched["manager_name"] = EMPLOYEES[emp["manager"]]["name"]
    else:
        enriched["manager_name"] = "N/A (Executive)"
    return enriched


def create_ticket(title: str, description: str, priority: str, category: str, requester_id: str = "UNKNOWN") -> dict:
    """Create a new support or service ticket in the system. Use this when a user wants to report an issue, request something, or log a problem.

    Args:
        title: Short, descriptive title for the ticket.
        description: Detailed description of the issue or request.
        priority: Priority level ('low', 'medium', 'high', 'critical').
        category: Category such as 'IT Support', 'HR', 'Finance', 'Hardware', 'Training', 'Other'.
        requester_id: Employee ID of the person raising the ticket, if known.
    """
    global _ticket_counter
    _ticket_counter += 1
    ticket_id = f"TKT-{_ticket_counter}"

    ticket = {
        "id": ticket_id,
        "title": title,
        "description": description,
        "status": "open",
        "priority": priority,
        "requester": requester_id,
        "assignee": None,
        "category": category,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
    }
    TICKETS[ticket_id] = ticket

    return {
        "success": True,
        "ticket_id": ticket_id,
        "message": f"Ticket {ticket_id} created successfully.",
        "ticket": ticket,
    }


def list_open_tickets(department: str = "", priority: str = "", status: str = "open") -> dict:
    """List all open or in-progress tickets. Optionally filter by department, priority, or category. Use to check ticket status or find existing issues.

    Args:
        department: Filter by department name (optional).
        priority: Filter by priority (optional).
        status: Filter by status ('open', 'in_progress', 'resolved', 'all'). Defaults to 'open'.
    """
    results = list(TICKETS.values())

    if status and status != "all":
        if status in ("open", "in_progress"):
            results = [t for t in results if t["status"] in ("open", "in_progress")]
        else:
            results = [t for t in results if t["status"] == status]

    if department:
        results = [
            t for t in results
            if t.get("department", "").lower() == department.lower()
        ]

    if priority:
        results = [t for t in results if t["priority"] == priority]

    return {
        "count": len(results),
        "tickets": results,
        "filters_applied": {
            "department": department,
            "priority": priority,
            "status": status,
        },
    }


def generate_report(report_type: str, department: str = "") -> dict:
    """Generate a business report. Supported report types: 'headcount' (employee counts by department), 'ticket_summary' (ticket stats and trends), 'department_overview' (budget, open roles, team size per department).

    Args:
        report_type: The type of report to generate ('headcount', 'ticket_summary', 'department_overview').
        department: Scope the report to a specific department (optional).
    """
    if report_type == "headcount":
        dept_counts = {}
        for emp in EMPLOYEES.values():
            d = emp["department"]
            dept_counts[d] = dept_counts.get(d, 0) + 1

        if department:
            dept_counts = {k: v for k, v in dept_counts.items()
                          if k.lower() == department.lower()}

        return {
            "report_type": "Headcount Report",
            "generated_at": datetime.utcnow().isoformat(),
            "total_employees": sum(dept_counts.values()),
            "by_department": dept_counts,
        }

    elif report_type == "ticket_summary":
        all_tickets = list(TICKETS.values())
        by_status = {}
        by_priority = {}
        by_category = {}

        for t in all_tickets:
            by_status[t["status"]] = by_status.get(t["status"], 0) + 1
            by_priority[t["priority"]] = by_priority.get(t["priority"], 0) + 1
            by_category[t["category"]] = by_category.get(t["category"], 0) + 1

        return {
            "report_type": "Ticket Summary Report",
            "generated_at": datetime.utcnow().isoformat(),
            "total_tickets": len(all_tickets),
            "by_status": by_status,
            "by_priority": by_priority,
            "by_category": by_category,
        }

    elif report_type == "department_overview":
        depts = list(DEPARTMENTS.values())
        if department:
            depts = [d for d in depts if d["name"].lower() == department.lower()]

        return {
            "report_type": "Department Overview Report",
            "generated_at": datetime.utcnow().isoformat(),
            "departments": depts,
        }

    return {"error": f"Unknown report type: {report_type}"}


def get_department_info(department_name: str) -> dict:
    """Get information about a specific department: headcount, budget usage, open positions, department head, and location.

    Args:
        department_name: Name of the department (Engineering, Sales, HR).
    """
    dept = DEPARTMENTS.get(department_name)
    if not dept:
        for name, data in DEPARTMENTS.items():
            if department_name.lower() in name.lower():
                dept = data
                break

    if not dept:
        return {
            "found": False,
            "message": f"Department '{department_name}' not found. Available: Engineering, Sales, HR.",
        }

    head = EMPLOYEES.get(dept["head"], {})
    return {
        "found": True,
        "department": dept["name"],
        "head": head.get("name", "Unknown"),
        "headcount": dept["headcount"],
        "budget_used_pct": dept["budget_used_pct"],
        "open_positions": dept["open_positions"],
        "location": dept["location"],
    }

TOOLS = [
    get_employee_info,
    create_ticket,
    list_open_tickets,
    generate_report,
    get_department_info,
]

TOOL_REGISTRY = {fn.__name__: fn for fn in TOOLS}

def dispatch_tool(tool_name: str, tool_input: dict) -> dict:
    if tool_name not in TOOL_REGISTRY:
        raise ValueError(f"Unknown tool: '{tool_name}'. Available: {list(TOOL_REGISTRY.keys())}")
    
    fn = TOOL_REGISTRY[tool_name]
    try:
        return fn(**tool_input)
    except TypeError as e:
        raise ValueError(f"Tool '{tool_name}' called with invalid arguments: {e}")
