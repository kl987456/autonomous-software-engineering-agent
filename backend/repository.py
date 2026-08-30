from pathlib import Path
from fastapi import HTTPException

SUFFIXES={".py",".ts",".tsx",".js",".jsx",".go",".rs",".java",".md",".toml",".json",".yaml",".yml"}
def resolve_safe_repository(requested:str,allowed_root:Path)->Path:
    root=allowed_root.resolve(); candidate=(root/requested).resolve()
    if candidate!=root and root not in candidate.parents: raise HTTPException(400,"Repository path escapes the safe root")
    if not candidate.is_dir(): raise HTTPException(404,"Repository is not mounted in the safe root")
    return candidate
def inventory(path:Path,max_files:int=200)->list[str]:
    result=[]
    for item in path.rglob("*"):
        if len(result)>=max_files: break
        if item.is_file() and item.suffix.lower() in SUFFIXES and ".git" not in item.parts: result.append(str(item.relative_to(path)))
    return result

