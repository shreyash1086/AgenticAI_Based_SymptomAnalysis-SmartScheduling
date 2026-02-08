from app.models.schemas import IntakeOutput


def merge_intake(old: IntakeOutput | dict | None, new: IntakeOutput) -> IntakeOutput:
    """
    Merge previous intake (from STM) with new intake safely, preserving all context.
    Only overwrite fields if new value is not None or not empty.
    Handles both dict and Pydantic model for old.
    Also recognizes negative answers and avoids duplicate/contradictory entries.
    """
    if old is None:
        return new

    def is_negative_answer(text):
        if not text:
            return False
        negatives = ["no ", "not ", "none", "never", "without", "absent", "negative"]
        text_lower = text.lower()
        return any(neg in text_lower for neg in negatives)

    if isinstance(old, dict):
        data = old.copy()
    else:
        data = old.model_dump()
    updates = new.model_dump(exclude_unset=True)
    for k, v in updates.items():
        # For lists: accumulate (union) unique values, but avoid duplicate negatives
        if isinstance(v, list):
            old_list = data.get(k, [])
            merged = old_list.copy()
            for item in v:
                # If item is a negative answer, remove any previous positive for same field
                if is_negative_answer(item):
                    merged = [x for x in merged if not (not is_negative_answer(x))]
                if item not in merged:
                    merged.append(item)
            data[k] = merged
        # For strings: only overwrite if new string is not None and not empty
        elif isinstance(v, str):
            if v:
                # If negative, remove any previous positive
                if is_negative_answer(v):
                    data[k] = v
                else:
                    # Only add if not already present as negative
                    if not is_negative_answer(data.get(k, "")):
                        data[k] = v
        # For other types (bool, int, etc): only overwrite if not None
        elif v is not None:
            data[k] = v
    return IntakeOutput(**data)
