def to_yaml(value):
    if not value:
        return "{}\n"
    return "\n".join(_mapping_lines(value, 0)) + "\n"


def _mapping_lines(mapping, indent):
    lines = []
    prefix = " " * indent
    for key, value in mapping.items():
        if isinstance(value, dict) and value:
            lines.append(f"{prefix}{key}:")
            lines.extend(_mapping_lines(value, indent + 2))
        elif isinstance(value, dict):
            lines.append(f"{prefix}{key}: {{}}")
        else:
            lines.append(f"{prefix}{key}: {value}")
    return lines
