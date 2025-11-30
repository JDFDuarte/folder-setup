# Python Project Generator (GUI)
A simple, clean, Tkinter-based GUI tool that helps a user **automatically create Python project structures**, including:

- Default folders (project, data, tests, documentation)
- Auto-generated `app.py`
- Custom folders and files
- GUI folder selection
- Windows-compatible `.exe` packaging

This tool's goal is to automate the repetitive setup of new Python projects.



## Features

### Simple GUI  
- The user enters a project name  
- Selects a location using a folder picker  
- Adds custom folders and/or files  
- Scrollable section for additional entries  

### Automatic project setup  
Generates:
~~~
myproject/
├── project/
├── data/
├── tests/
├── documentation/
└── app.py
~~~

Plus other folders and/or files the user defines.

### Clean architecture  
The project follows a **separated-logic architecture**:
~~~
generator/
│
├── gui.py     # GUI only
├── logic.py   # Pure logic: folder creation, validation
└── utils.py   # Helper functions
~~~

## Testing Strategy

This project employs a robust, multi-layered testing strategy to ensure reliability and maintainability.

### 1. Unit Tests (`tests/test_logic.py`)
The tests confirm that the core business logic (`logic.py`) functions correctly in isolation.

### 2. Integration Tests (New: `tests/test_integration.py`)
The tests verify the communication flow between the presentation layer (`gui.py`) and the business logic (`logic.py`), covering user-facing outcomes:
* Successful project creation.
* Correct exception handling (e.g., catching a `ValidationError` from the logic and displaying a `messagebox` in the GUI).
* Correctly handling system failures (e.g., `PermissionError`).


## Installation
Clone the repo:

~~~
git clone https://github.com/JDFDuarte/project-generator.git
cd project-generator
~~~

Run the app:
~~~
python -m generator.gui
~~~

## Future Enhancements (Roadmap)
As is, the current project already assists in a wide variety of use cases, but more are available and of interest to add to the tool.


### Template System

Choosing from project blueprints:

- Empty Python app

- Flask

- Data-science starter



### JSON Config Support

Load a structure from a JSON file:
~~~
{
  "folders": ["project", "data", "notebooks"],
  "files": ["main.py", "README.md"]
}
~~~