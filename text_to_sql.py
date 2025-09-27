import re

def simple_text_to_sql(user_text, schema):
    text = user_text.lower()
    chosen_table = None

    # table पहचानना
    for t in schema:
        if t.lower() in text:
            chosen_table = t
            break
    if not chosen_table and len(schema)==1:
        chosen_table = list(schema.keys())[0]

    # columns पहचानना
    cols = []
    if chosen_table:
        for c in schema[chosen_table]:
            if c.lower() in text:
                cols.append(c)

    select_clause = "*" if "all" in text or not cols else ", ".join(cols)

    where_clauses = []
    for c in (schema.get(chosen_table, []) if chosen_table else []):
        m = re.search(rf"{c}\s*(=|>|<)\s*([a-z0-9'\"]+)", text)
        if m:
            op, val = m.groups()
            val = val.strip("'\"")
            where_clauses.append(f"{c} {op} '{val}'")

    where_sql = f" WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

    if not chosen_table:
        return None
    return f"SELECT {select_clause} FROM {chosen_table}{where_sql} LIMIT 100;"
