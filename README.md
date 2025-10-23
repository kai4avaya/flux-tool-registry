
# 🛠️ Tool Decorator with Metaclass Registry

This project demonstrates how to build a **callable decorator class** (`@Tool`) that automatically registers decorated functions into a **global registry** using a metaclass.

Unlike typical decorator registries, this approach leverages Python’s object model:

- `Tool` is a **class** with a `__call__` method, so decorated functions remain callable.
- `Tool` uses a **metaclass** (`ToolMeta`) that intercepts instantiation and records metadata about each decorated function.
- Each decorated function is wrapped in a `Tool` instance, which carries both the original function and its extracted schema.

---

## ✨ Features

- **Automatic registration**: Every `@Tool` function is added to a global registry at decoration time.
- **Schema extraction**: Function signatures and docstrings are converted into JSON‑like schemas for use in LLM tool calling or API documentation.
- **Callable wrappers**: Decorated functions behave like normal functions (`hammer("nail")` still works).
- **Global discoverability**: All tools are accessible via `ToolMeta.registry`.

---

## 🚀 Example

```python
@Tool
def hammer(x: str):
    """Hammer something."""
    return f"Hammering {x}"

@Tool
def saw(x: str):
    """Saw something."""
    return f"Sawing {x}"

print(ToolMeta.registry)
# {
#   "hammer": {"name": "hammer", "description": "Hammer something.", ...},
#   "saw": {"name": "saw", "description": "Saw something.", ...}
# }

print(hammer("nail"))  # Hammering nail
```

---

## 🧠 Mental Model

- `@Tool` wraps a function in a `Tool` instance.
- `ToolMeta.__call__` runs whenever a new `Tool` is created, registering the schema globally.
- The registry is a simple dictionary mapping function names → schema.

---

## 🔮 Extensions

- Store both schema **and** callable references in the registry for dynamic invocation.
- Add richer type‑to‑JSON schema mappings.
- Support async functions by checking `inspect.iscoroutinefunction`.
