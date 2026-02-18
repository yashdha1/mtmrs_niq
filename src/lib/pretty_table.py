from prettytable import PrettyTable
from sqlalchemy.inspection import inspect
import enum

# Optional: column display names and alignment for known models
MEDIA_DISPLAY = {
    "media_id": ("ID", "r"),
    "title": ("Title", "l"),
    "media_type": ("Type", "l"),
    "genre": ("Genre", "l"),
    "creator": ("Creator", "l"),
    "fav": ("Fav", "c"),
}


def _cell_value(obj, column_key):
    val = getattr(obj, column_key, None)
    if isinstance(val, enum.Enum):
        return val.value if val else ""
    return val if val is not None else ""


def render_pretty_table(obj, columns=None, title=None):
    if not obj:
        print("No data found.")
        return

    table = PrettyTable()

    if columns is None:
        mapper = inspect(obj[0]).mapper
        columns = [c.key for c in mapper.columns]
 
    display_config = MEDIA_DISPLAY if all(hasattr(obj[0], k) for k in MEDIA_DISPLAY) else {}
    field_names = []
    alignments = {}
    for col in columns:
        if col in display_config:
            label, align = display_config[col]
            field_names.append(label)
            alignments[label] = align
        else:
            field_names.append(col.replace("_", " ").title())
            alignments[field_names[-1]] = "l"

    table.field_names = field_names
    for fn in field_names:
        table.align[fn] = alignments.get(fn, "l")

    for row_obj in obj:
        row = [_cell_value(row_obj, col) for col in columns]
        table.add_row(row)

    table.border = True
    table.header_style = "title"
    table.horizontal_char = "─"
    table.vertical_char = "│"
    table.junction_char = "┼"

    if title:
        print()
        print(f"  {title}")
        print()
    print(table)
    if title:
        print()
