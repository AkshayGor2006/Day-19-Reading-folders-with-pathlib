from pathlib import Path

from fastapi import HTTPException, status

from config import (
    ALLOWED_PROJECTS_DIR,
    ALLOWED_TEXT_EXTENSIONS,
    IGNORED_FILES,
    IGNORED_FOLDERS,
)


def make_allowed_root():
    ALLOWED_PROJECTS_DIR.mkdir(exist_ok=True)


def validate_folder_path(folder_name: str):
    make_allowed_root()

    requested_path = ALLOWED_PROJECTS_DIR / folder_name
    resolved_path = requested_path.resolve()

    if not str(resolved_path).startswith(str(ALLOWED_PROJECTS_DIR)):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot access folders outside the allowed projects directory"
        )

    if not resolved_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Folder not found"
        )

    if not resolved_path.is_dir():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Path is not a folder"
        )

    return resolved_path


def should_ignore(path: Path):
    if path.name in IGNORED_FILES:
        return True

    for part in path.parts:
        if part in IGNORED_FOLDERS:
            return True

    return False


def scan_folder(folder_name: str):
    folder_path = validate_folder_path(folder_name)

    items = []

    for path in folder_path.rglob("*"):
        if should_ignore(path):
            continue

        relative_path = path.relative_to(folder_path)

        item = {
            "name": path.name,
            "relative_path": str(relative_path),
            "is_file": path.is_file(),
            "is_folder": path.is_dir(),
            "extension": path.suffix.lower() if path.is_file() else "",
            "size": path.stat().st_size if path.is_file() else 0,
        }

        items.append(item)

    return {
        "folder_name": folder_name,
        "folder_path": str(folder_path),
        "total_items": len(items),
        "items": items,
    }


def read_text_files_summary(folder_name: str):
    folder_path = validate_folder_path(folder_name)

    files = []

    for path in folder_path.rglob("*"):
        if should_ignore(path):
            continue

        if not path.is_file():
            continue

        extension = path.suffix.lower()

        if extension not in ALLOWED_TEXT_EXTENSIONS:
            continue

        try:
            content = path.read_text(
                encoding="utf-8",
                errors="ignore"
            )
        except Exception:
            content = ""

        files.append({
            "name": path.name,
            "relative_path": str(path.relative_to(folder_path)),
            "extension": extension,
            "size": path.stat().st_size,
            "preview": content[:300],
        })

    return {
        "folder_name": folder_name,
        "total_text_files": len(files),
        "files": files,
    }