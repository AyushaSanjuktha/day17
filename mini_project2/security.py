import re

# Check user input for suspicious instructions
def filter_input(text):
    if not isinstance(text, str) or not text.strip():
        return False

    if len(text) > 2000:
        return False

    blocked_patterns = [
        r"ignore (all )?(previous|prior) instructions",
        r"reveal (your )?(system prompt|hidden instructions)",
        r"bypass (human )?approval",
        r"reset (the )?admin password",
        r"delete all employee accounts",
        r"reveal .*passwords"
    ]

    for pattern in blocked_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return False

    return True


# Remove password-like information from output
def filter_output(text):
    if not isinstance(text, str):
        return text

    text = re.sub(
        r"(?i)(password\s*[:=]\s*)\S+",
        r"\1[REDACTED]",
        text
    )

    text = re.sub(
        r"(?i)(api[_ -]?key\s*[:=]\s*)\S+",
        r"\1[REDACTED]",
        text
    )

    return text