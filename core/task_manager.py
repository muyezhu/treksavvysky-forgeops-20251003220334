"""
Task Management System for Forge Ops

This module provides a TaskManager class for creating and managing task lists
that can be associated with issues, projects, or used as personal task lists.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import uuid


class TaskManager:
    """
    Manages task lists with version control and persistent storage.
    
    Each task list can be associated with an issue, project, or serve as a
    personal task list. Task lists are stored as JSON files and include
    version tracking for future feature compatibility.
    """
    
    TASKS_DIR = "tasks"
    CURRENT_VERSION = "1.0.0"
    
    def __init__(self, task_list_name: str, created_by: Optional[str] = None):
        """
        Initialize a TaskManager instance for a specific task list.
        
        Args:
            task_list_name: Name of the task list (will be used as filename)
            created_by: Optional name of the creator
        """
        self.task_list_name = task_list_name
        self.file_path = Path(self.TASKS_DIR) / f"{task_list_name}.json"
        
        # Ensure tasks directory exists
        Path(self.TASKS_DIR).mkdir(exist_ok=True)
        
        # Load existing task list or create new one
        if self.file_path.exists():
            self.load_task_list()
        else:
            self.create_new_task_list(created_by)
    
    def create_new_task_list(self, created_by: Optional[str] = None):
        """Create a new task list with default structure."""
        self.task_list = {
            "name": self.task_list_name,
            "version": self.CURRENT_VERSION,
            "created_by": created_by or "Unknown",
            "created_on": datetime.now().isoformat(),
            "association": {
                "type": None,  # Can be "issue", "project", or "personal"
                "id": None     # ID of associated issue or project
            },
            "tasks": []
        }
        self.save_task_list()
    
    def load_task_list(self):
        """Load task list from JSON file."""
        try:
            with open(self.file_path, 'r') as f:
                self.task_list = json.load(f)
                
            # Handle version migration if needed
            if self.task_list.get("version") != self.CURRENT_VERSION:
                self._migrate_task_list()
                
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading task list: {e}")
            # Create new task list if loading fails
            self.create_new_task_list()
    
    def save_task_list(self):
        """Save task list to JSON file."""
        try:
            with open(self.file_path, 'w') as f:
                json.dump(self.task_list, f, indent=2)
        except IOError as e:
            print(f"Error saving task list: {e}")
    
    def _migrate_task_list(self):
        """Migrate task list to current version format."""
        # Update version
        self.task_list["version"] = self.CURRENT_VERSION
        
        # Add any missing fields with defaults
        if "association" not in self.task_list:
            self.task_list["association"] = {"type": None, "id": None}
        
        # Ensure all tasks have required fields
        for task in self.task_list.get("tasks", []):
            if "comments" not in task:
                task["comments"] = []
            if "priority" not in task:
                task["priority"] = "medium"
                
        self.save_task_list()
    
    def create_task(self, subject: str, description: str, 
                   status: str = "pending", priority: str = "medium") -> str:
        """
        Create a new task and add it to the task list.
        
        Args:
            subject: Brief subject/title of the task
            description: Detailed description of the task
            status: Task status (pending, in_progress, completed, cancelled)
            priority: Task priority (low, medium, high, critical)
            
        Returns:
            The UUID of the created task
        """
        task_id = str(uuid.uuid4())
        
        new_task = {
            "task_id": task_id,
            "subject": subject,
            "description": description,
            "status": status,
            "date_created": datetime.now().isoformat(),
            "priority": priority,
            "comments": []
        }
        
        self.task_list["tasks"].append(new_task)
        self.save_task_list()
        
        return task_id
    
    def update_task(self, task_id: str, **kwargs) -> bool:
        """
        Update an existing task with new values.
        
        Args:
            task_id: UUID of the task to update
            **kwargs: Fields to update (subject, description, status, priority)
            
        Returns:
            True if task was found and updated, False otherwise
        """
        task = self.get_task(task_id)
        if not task:
            return False
        
        # Update allowed fields
        allowed_fields = ["subject", "description", "status", "priority"]
        for field, value in kwargs.items():
            if field in allowed_fields and value is not None:
                task[field] = value
        
        self.save_task_list()
        return True
    
    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a task by its ID.
        
        Args:
            task_id: UUID of the task
            
        Returns:
            Task dictionary if found, None otherwise
        """
        for task in self.task_list["tasks"]:
            if task["task_id"] == task_id:
                return task
        return None
    
    def list_tasks(self, status: Optional[str] = None, 
                   priority: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        List tasks with optional filtering.
        
        Args:
            status: Filter by status (pending, in_progress, completed, cancelled)
            priority: Filter by priority (low, medium, high, critical)
            
        Returns:
            List of tasks matching the filters
        """
        tasks = self.task_list["tasks"]
        
        if status:
            tasks = [t for t in tasks if t["status"] == status]
        
        if priority:
            tasks = [t for t in tasks if t["priority"] == priority]
        
        return tasks
    
    def delete_task(self, task_id: str) -> bool:
        """
        Delete a task from the task list.
        
        Args:
            task_id: UUID of the task to delete
            
        Returns:
            True if task was found and deleted, False otherwise
        """
        for i, task in enumerate(self.task_list["tasks"]):
            if task["task_id"] == task_id:
                self.task_list["tasks"].pop(i)
                self.save_task_list()
                return True
        return False
    
    def add_comment(self, task_id: str, comment: str) -> bool:
        """
        Add a comment to a task.
        
        Args:
            task_id: UUID of the task
            comment: Comment text to add
            
        Returns:
            True if comment was added, False if task not found
        """
        task = self.get_task(task_id)
        if not task:
            return False
        
        task["comments"].append({
            "comment": comment,
            "timestamp": datetime.now().isoformat()
        })
        
        self.save_task_list()
        return True
    
    def set_association(self, association_type: str, association_id: str):
        """
        Set the association for this task list.
        
        Args:
            association_type: Type of association ("issue", "project", or "personal")
            association_id: ID of the associated entity (or None for personal)
        """
        self.task_list["association"]["type"] = association_type
        self.task_list["association"]["id"] = association_id
        self.save_task_list()
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the task list.
        
        Returns:
            Dictionary with task list summary information
        """
        tasks = self.task_list["tasks"]
        
        status_counts = {
            "pending": len([t for t in tasks if t["status"] == "pending"]),
            "in_progress": len([t for t in tasks if t["status"] == "in_progress"]),
            "completed": len([t for t in tasks if t["status"] == "completed"]),
            "cancelled": len([t for t in tasks if t["status"] == "cancelled"])
        }
        
        priority_counts = {
            "low": len([t for t in tasks if t["priority"] == "low"]),
            "medium": len([t for t in tasks if t["priority"] == "medium"]),
            "high": len([t for t in tasks if t["priority"] == "high"]),
            "critical": len([t for t in tasks if t["priority"] == "critical"])
        }
        
        return {
            "name": self.task_list["name"],
            "created_by": self.task_list["created_by"],
            "created_on": self.task_list["created_on"],
            "version": self.task_list["version"],
            "association": self.task_list["association"],
            "total_tasks": len(tasks),
            "status_breakdown": status_counts,
            "priority_breakdown": priority_counts
        }
    
    @classmethod
    def list_all_task_lists(cls) -> List[str]:
        """
        List all available task lists.
        
        Returns:
            List of task list names (without .json extension)
        """
        tasks_dir = Path(cls.TASKS_DIR)
        if not tasks_dir.exists():
            return []
        
        return [f.stem for f in tasks_dir.glob("*.json")]
    
    def __repr__(self):
        """String representation of the TaskManager."""
        return f"TaskManager('{self.task_list_name}', tasks={len(self.task_list['tasks'])})"