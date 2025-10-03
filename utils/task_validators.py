"""
Validators and helpers for the task management system.
"""

from typing import Optional, List


# Valid task statuses
VALID_STATUSES = ["pending", "in_progress", "completed", "cancelled"]

# Valid task priorities
VALID_PRIORITIES = ["low", "medium", "high", "critical"]

# Valid association types
VALID_ASSOCIATION_TYPES = ["issue", "project", "personal"]


def validate_task_status(status: str) -> bool:
    """
    Validate if a task status is valid.
    
    Args:
        status: The status string to validate
        
    Returns:
        True if status is valid, False otherwise
    """
    return status in VALID_STATUSES


def validate_task_priority(priority: str) -> bool:
    """
    Validate if a task priority is valid.
    
    Args:
        priority: The priority string to validate
        
    Returns:
        True if priority is valid, False otherwise
    """
    return priority in VALID_PRIORITIES


def validate_association_type(association_type: str) -> bool:
    """
    Validate if an association type is valid.
    
    Args:
        association_type: The association type string to validate
        
    Returns:
        True if association type is valid, False otherwise
    """
    return association_type in VALID_ASSOCIATION_TYPES


def sanitize_task_list_name(name: str) -> str:
    """
    Sanitize a task list name to ensure it's filesystem-safe.
    
    Args:
        name: The task list name to sanitize
        
    Returns:
        Sanitized name safe for use as a filename
    """
    # Remove or replace problematic characters
    invalid_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|', '\n', '\r', '\t']
    sanitized = name
    
    for char in invalid_chars:
        sanitized = sanitized.replace(char, '_')
    
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(' .')
    
    # Ensure the name is not empty
    if not sanitized:
        sanitized = "unnamed_task_list"
    
    # Limit length to avoid filesystem issues
    max_length = 100
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized


def format_task_summary(task: dict) -> str:
    """
    Format a task into a readable summary string.
    
    Args:
        task: Task dictionary
        
    Returns:
        Formatted task summary
    """
    status_emoji = {
        "pending": "⏳",
        "in_progress": "🔄",
        "completed": "✅",
        "cancelled": "❌"
    }
    
    priority_emoji = {
        "low": "🟢",
        "medium": "🟡",
        "high": "🟠",
        "critical": "🔴"
    }
    
    status = task.get("status", "pending")
    priority = task.get("priority", "medium")
    
    return (
        f"{status_emoji.get(status, '❓')} [{task['task_id'][:8]}] "
        f"{task['subject']} {priority_emoji.get(priority, '⚪')} "
        f"({status}, {priority} priority)"
    )


def get_next_priority(current_priority: str, direction: str = "up") -> str:
    """
    Get the next priority level in the specified direction.
    
    Args:
        current_priority: Current priority level
        direction: "up" to increase priority, "down" to decrease
        
    Returns:
        Next priority level, or current if at boundary
    """
    if current_priority not in VALID_PRIORITIES:
        return "medium"
    
    current_index = VALID_PRIORITIES.index(current_priority)
    
    if direction == "up" and current_index < len(VALID_PRIORITIES) - 1:
        return VALID_PRIORITIES[current_index + 1]
    elif direction == "down" and current_index > 0:
        return VALID_PRIORITIES[current_index - 1]
    
    return current_priority


def get_next_status(current_status: str, forward: bool = True) -> str:
    """
    Get the next logical status in the workflow.
    
    Args:
        current_status: Current task status
        forward: True to move forward in workflow, False to move backward
        
    Returns:
        Next status in the workflow
    """
    # Define the typical workflow
    workflow = ["pending", "in_progress", "completed"]
    
    if current_status == "cancelled":
        # Cancelled tasks can only go back to pending
        return "pending" if not forward else "cancelled"
    
    if current_status not in workflow:
        return "pending"
    
    current_index = workflow.index(current_status)
    
    if forward and current_index < len(workflow) - 1:
        return workflow[current_index + 1]
    elif not forward and current_index > 0:
        return workflow[current_index - 1]
    
    return current_status


def filter_tasks_by_text(tasks: List[dict], search_text: str) -> List[dict]:
    """
    Filter tasks by searching in subject and description.
    
    Args:
        tasks: List of task dictionaries
        search_text: Text to search for (case-insensitive)
        
    Returns:
        Filtered list of tasks
    """
    search_lower = search_text.lower()
    
    return [
        task for task in tasks
        if search_lower in task.get("subject", "").lower()
        or search_lower in task.get("description", "").lower()
    ]