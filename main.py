from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uvicorn

app = FastAPI(title="Todo API", description="Simple FastAPI Todo App with full CRUD", version="1.0")

# ---------------- Models ---------------- #

class TodoBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=100, description="Title of the todo")
    description: Optional[str] = Field(None, max_length=300, description="Detailed description")
    completed: bool = Field(False, description="Completion status")
    due_date: Optional[str] = Field(None, description="ISO date string for due date")
    priority: Optional[int] = Field(3, ge=1, le=5, description="Priority (1=high, 5=low)")
    tags: Optional[List[str]] = Field(None, description="List of tags")
    created_at: Optional[str] = Field(None, description="Auto-generated creation timestamp")
    updated_at: Optional[str] = Field(None, description="Auto-generated update timestamp")


class TodoCreate(TodoBase):
    id: int = Field(..., description="Unique ID of the todo")


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=300)
    completed: Optional[bool] = None
    due_date: Optional[str] = None
    priority: Optional[int] = Field(None, ge=1, le=5)
    tags: Optional[List[str]] = None


class TodoDelete(BaseModel):
    confirm: bool = Field(..., description="Confirmation to delete the todo")


class Todo(TodoBase):
    id: int = Field(..., description="Unique ID of the todo")


# ---------------- In-memory DB ---------------- #
todos: List[Todo] = []


# ---------------- CRUD Routes ---------------- #

@app.post("/todos", response_model=Todo)
def create_todo(todo: TodoCreate):
    for existing in todos:
        if existing.id == todo.id:
            raise HTTPException(status_code=400, detail="Todo ID already exists")
    data = todo.dict()
    data["created_at"] = datetime.utcnow().isoformat()
    data["updated_at"] = data["created_at"]
    new_todo = Todo(**data)
    todos.append(new_todo)
    return new_todo


@app.get("/todos", response_model=List[Todo])
def get_all_todos():
    return todos


@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int):
    for todo in todos:
        if todo.id == todo_id:
            return todo
    raise HTTPException(status_code=404, detail="Todo not found")


@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, changes: TodoUpdate):
    for index, todo in enumerate(todos):
        if todo.id == todo_id:
            updated_data = todo.dict()
            update_fields = changes.dict(exclude_unset=True, exclude_none=True)
            updated_data.update(update_fields)
            updated_data["updated_at"] = datetime.utcnow().isoformat()
            updated_todo = Todo(**updated_data)
            todos[index] = updated_todo
            return updated_todo
    raise HTTPException(status_code=404, detail="Todo not found")


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int, data: TodoDelete):
    if not data.confirm:
        raise HTTPException(status_code=400, detail="Deletion not confirmed")
    for index, todo in enumerate(todos):
        if todo.id == todo_id:
            todos.pop(index)
            return {"message": "Todo deleted successfully"}
    raise HTTPException(status_code=404, detail="Todo not found")


# ---------------- Main ---------------- #
def main():
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)


if __name__ == "__main__":
    main()
