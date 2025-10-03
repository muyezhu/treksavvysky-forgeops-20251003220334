# Forge Ops - Issue Tracking and Task Management System

Forge Ops is a comprehensive command-line application designed to help developers manage software development issues, track associated repositories, and organize tasks. It provides a simple interface for creating, viewing, and listing issues, managing repositories, and maintaining task lists for projects, issues, or personal use.

## Features

*   **Issue Management:**
    *   Create new issues with a title, description, and associated repository.
    *   List all existing issues.
    *   Filter issues by repository.
    *   View detailed information for a specific issue.
*   **Repository Management:**
    *   Maintain a list of known repositories.
    *   Add new repositories to the system.
*   **Task Management:**
    *   Create and manage task lists with version control.
    *   Associate task lists with issues, projects, or use as personal lists.
    *   Track tasks with status (pending, in_progress, completed, cancelled).
    *   Set priority levels (low, medium, high, critical).
    *   Add comments to tasks with timestamps.
    *   Filter and search tasks by various criteria.
*   **Command-Line Interface:** Easy-to-use CLI for all functionalities.

## Setup and Installation

Follow these steps to set up the Forge Ops Issue Tracker on your local machine:

1.  **Clone the Repository:**
    Open your terminal and clone the repository using Git:
    ```bash
    git clone <repository-url> # Replace <repository-url> with the actual URL
    cd forge-ops-issue-tracker # Or the actual directory name after cloning
    ```

2.  **Create a Virtual Environment:**
    It's highly recommended to use a virtual environment to manage project dependencies. Create and activate one using Python's built-in `venv` module:
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate  # On Windows, use: .venv\Scripts\activate
    ```

3.  **Install Dependencies with UV:**
    This project uses `uv` for package management. Install the dependencies using:
    ```bash
    uv pip sync
    ```
    *This command will install dependencies based on `uv.lock` if present, or `pyproject.toml`.*

## Usage

To use the Forge Ops Issue Tracker, you can run the `main.py` script using `uv` (if you followed the setup instructions) or directly with Python.

### General Syntax

You can run commands using `uv` or Python directly:

**Using UV:**
```bash
uv run python main.py <command> [options]
```

**Using Python directly:**
```bash
python main.py <command> [options]
```
*(Ensure your virtual environment is activated if running Python directly).*

### Available Commands

**Issue Management:**

*   **Create a new issue:**
    ```bash
    # Using UV
    uv run python main.py create-issue
    # Or using Python directly
    python main.py create-issue
    ```
    *This command will guide you through an interactive process to create a new issue.*

*   **List all issues:**
    ```bash
    # Using UV
    uv run python main.py list-issues
    # Or using Python directly
    python main.py list-issues
    ```

*   **List issues for a specific repository:**
    ```bash
    # Using UV
    uv run python main.py list-issues --repo <repository-name>
    # Or using Python directly
    python main.py list-issues --repo <repository-name>
    ```
    *Example:*
    ```bash
    # Using UV
    uv run python main.py list-issues --repo forge-ops
    # Or using Python directly
    python main.py list-issues --repo forge-ops
    ```

*   **View detailed issue information:**
    ```bash
    # Using UV
    uv run python main.py view-issue <ISSUE-ID>
    # Or using Python directly
    python main.py view-issue <ISSUE-ID>
    ```
    *Example:*
    ```bash
    # Using UV
    uv run python main.py view-issue ISSUE-001
    # Or using Python directly
    python main.py view-issue ISSUE-001
    ```

**Repository Management:**

*   **List all registered repositories:**
    ```bash
    # Using UV
    uv run python main.py list-repos
    # Or using Python directly
    python main.py list-repos
    ```

*   **Add a new repository to the registry:**
    ```bash
    # Using UV
    uv run python main.py add-repo <repository-name>
    # Or using Python directly
    python main.py add-repo <repository-name>
    ```
    *Example:*
    ```bash
    # Using UV
    uv run python main.py add-repo my-new-project
    # Or using Python directly
    python main.py add-repo my-new-project
    ```

**Help:**

*   **Show help information:**
    ```bash
    # Using UV
    uv run python main.py help
    # Or using Python directly
    python main.py help
    ```
    *(Also available via `python main.py --help` or `python main.py -h`)*

## Project Structure

The project is organized as follows:

*   `main.py`: The main entry point for the command-line interface. It parses arguments and calls the appropriate command handlers.
*   `commands/`: Contains modules for each CLI command (e.g., `create_issue.py`, `list_issues.py`).
*   `core/`: Houses the core logic of the application:
    *   `issue_tracker.py`: Manages issue creation, validation, and interaction logic.
    *   `repository_manager.py`: Handles operations related to repositories, including loading and saving from `repos.json`.
    *   `file_manager.py`: Manages the storage and retrieval of issue data from individual files.
    *   `task_manager.py`: Provides TaskManager class for creating and managing task lists with version control.
*   `utils/`: Includes utility modules:
    *   `validators.py`: Input validators for various data types.
    *   `task_validators.py`: Validators and helper functions for task management.
*   `issues/`: This directory stores the individual issue files, typically in JSON format. Each file represents a single issue.
*   `tasks/`: This directory stores task list files in JSON format (created automatically when using TaskManager).
*   `repos.json`: A JSON file that acts as a registry for known repository names.
*   `.gitignore`: Specifies intentionally untracked files that Git should ignore.
*   `pyproject.toml`: Project metadata and build system configuration (PEP 518).
*   `uv.lock`: Lock file for the `uv` Python package installer and resolver.
*   `README.md`: This file, providing an overview and guide to the project.

## Task Management API

The TaskManager class provides a programmatic interface for managing task lists. Here's how to use it:

### Basic Usage

```python
from core.task_manager import TaskManager

# Create or load a task list
tm = TaskManager("my-project-tasks", created_by="John Doe")

# Create a new task
task_id = tm.create_task(
    subject="Implement user authentication",
    description="Add login and registration functionality",
    priority="high",
    status="pending"
)

# Update task status
tm.update_task(task_id, status="in_progress")

# Add a comment
tm.add_comment(task_id, "Started working on the login form")

# List all tasks
tasks = tm.list_tasks()

# Filter tasks by status or priority
pending_tasks = tm.list_tasks(status="pending")
high_priority_tasks = tm.list_tasks(priority="high")

# Associate task list with an issue
tm.set_association("issue", "ISSUE-001")
```

### Task List Features

*   **Version Control**: Each task list includes version tracking for future compatibility.
*   **Persistence**: Task lists are automatically saved to JSON files in the `tasks/` directory.
*   **Associations**: Task lists can be associated with issues, projects, or used as personal lists.
*   **Task Properties**:
    *   `task_id`: Unique UUID for each task
    *   `subject`: Brief title/subject
    *   `description`: Detailed description
    *   `status`: pending, in_progress, completed, or cancelled
    *   `priority`: low, medium, high, or critical
    *   `date_created`: ISO format timestamp
    *   `comments`: List of timestamped comments

### Available Methods

*   `create_task()`: Create a new task
*   `update_task()`: Update task properties
*   `get_task()`: Retrieve a specific task by ID
*   `list_tasks()`: List all tasks with optional filtering
*   `delete_task()`: Remove a task from the list
*   `add_comment()`: Add a timestamped comment to a task
*   `set_association()`: Link the task list to an issue or project
*   `get_summary()`: Get statistics about the task list
*   `list_all_task_lists()`: Class method to list all available task lists

## Contributing

Contributions are welcome! If you have suggestions for improvements, new features, or bug fixes, please feel free to:

1.  Open an issue to discuss the change.
2.  Fork the repository and create a new branch for your work.
3.  Make your changes and commit them with clear messages.
4.  Submit a pull request for review.

## License

The license for this project is yet to be determined.
