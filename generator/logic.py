import os
from pathlib import Path
from typing import List, Dict, Tuple, Optional


class ValidationError(Exception):
    """Exception raised for invalid user inputs (e.g., empty name, folder exists)."""
    pass


def validate_inputs(project_name: str, root_folder: str):
    """
    Validates user inputs. Raises ValidationError if inputs are invalid.
    """
    if not project_name or not project_name.strip():
        # raised instead of returning (False, message)
        raise ValidationError("Project name cannot be empty.")
    
    if not root_folder:
        # raised instead of returning (False, message)
        raise ValidationError("You must select a target folder.")

    # checking if the path is valid and if the project already exists
    try:
        target_path = Path(root_folder) / project_name.strip()
        if target_path.exists():
            # raised instead of returning (False, message)
            raise ValidationError(f"The folder '{project_name}' already exists in that location.")
    except OSError as e:
        # catching system path issues and re-raise as a ValidationError for the GUI to display
        raise ValidationError(f"The selected folder path is invalid or inaccessible: {e}") from e

    # no return value needed if successful (implicitly returns None)


def create_project_structure(
    project_name: str,
    project_location: str,
    default_folders: Dict[str, bool],
    default_files: Dict[str, bool],
    custom_folders: List[str],
    custom_files: List[str]
) -> str:
    """
    Main project generator logic using pathlib.
    """
    # cleaning inputs
    project_name = project_name.strip()
    base_path = Path(project_location) / project_name

    # --- 1: creating root folder ---------------------------------------------
    base_path.mkdir(parents=True, exist_ok=True)

    # --- 2: creating default folders -----------------------------------------
    if default_folders.get("src"):
        (base_path / "src" / project_name).mkdir(parents=True, exist_ok=True)

    # mapping simple folder names to their creation logic
    simple_defaults = ["tests", "data", "docs"]
    for folder in simple_defaults:
        if default_folders.get(folder):
            (base_path / folder).mkdir(exist_ok=True)

    # --- 3: creating custom folders ------------------------------------------
    for folder in custom_folders:
        (base_path / folder).mkdir(parents=True, exist_ok=True)

    # --- 4: creating default files -------------------------------------------
    if default_files.get("app"):
        (base_path / "app.py").write_text("print('Hello from app.py!')\n", encoding="utf-8")

    if default_files.get("readme"):
        content = f"# {project_name}\nGenerated with Project Generator.\n"
        (base_path / "README.md").write_text(content, encoding="utf-8")

    if default_files.get("requirements"):
        (base_path / "requirements.txt").touch()

    # --- 5: creating custom files --------------------------------------------
    for file_name in custom_files:
        final_name = ensure_extension(file_name)
        file_path = base_path / final_name
        
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.touch()

    # returning string version of path for GUI compatibility
    return str(base_path)


def ensure_extension(filename: str, default_ext: str = ".py") -> str:
    """Ensuring filename has an extension, otherwise append default."""
    path = Path(filename)
    
    if not path.suffix:
        return f"{filename}{default_ext}"
    
    return filename