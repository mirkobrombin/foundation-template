"""Prints random templates with their data and what Jinja2 makes of them.

Each case is a line of JSON: a map with the templates `main`, `base` and `part`,
the data, and the text, or null when Jinja2 finds a mistake.
"""

import json
import random

import jinja2

random.seed(12)
DATA = {
    "name": "Anna <b>", "count": 3, "zero": 0, "price": 2.5, "yes": True, "no": False, "empty": "", "nil": None,
    "list": ["a", "b&c", "d"], "bare": [], "numbers": [4, -7, 12], "user": {"name": "Bo", "tags": ["x", "y"]},
    "rows": [{"id": 1, "label": "one"}, {"id": 2, "label": "it's"}], "text": "Hello wide World",
}
NAMES = ["name", "count", "zero", "price", "yes", "no", "empty", "nil", "list", "bare", "numbers", "user", "rows", "text"]


def number(depth):
    pick = random.randrange(8 if depth else 4)
    if pick < 4:
        return random.choice(["1", "7", "-3", "0", "count", "price", "0.5", "numbers[1]", "numbers.0", "list|length", "text|length"])
    return "(%s %s %s)" % (number(depth - 1), random.choice(["+", "-", "*", "//", "%"]), number(depth - 1))


def string(depth):
    pick = random.randrange(10 if depth else 5)
    if pick < 5:
        return random.choice(["name", "text", "'x<y'", '"q\\"r"', "user.name", "user['name']", "list[0]", "list|last", "empty", "''"])
    if pick < 7:
        return "(%s ~ %s)" % (string(depth - 1), random.choice([string(depth - 1), "count"]))
    if pick < 9:
        return "%s|%s" % (string(depth - 1), random.choice(
            ["upper", "lower", "trim", "capitalize", "replace('l', 'L')", "default('z')", "escape", "safe"]))
    return "(%s if %s else %s)" % (string(depth - 1), truth(depth - 1), string(depth - 1))


def truth(depth):
    pick = random.randrange(9 if depth else 3)
    if pick < 3:
        return random.choice(["yes", "no", "count", "zero", "empty", "bare", "none", "list", "missing", "missing is defined",
                              "name is defined", "nil is none", "count is not none", "missing is not defined"])
    if pick == 3:
        return "(%s %s %s)" % (number(depth - 1), random.choice(["==", "!=", "<", ">", "<=", ">="]), number(depth - 1))
    if pick == 4:
        return "(%s %s %s)" % (string(depth - 1), random.choice(["==", "!=", "<", ">="]), string(depth - 1))
    if pick == 5:
        return "(%s %s list)" % (string(depth - 1), random.choice(["in", "not in"]))
    if pick == 6:
        return "(%s in %s)" % (string(depth - 1), string(depth - 1))
    if pick == 7:
        return "not %s" % truth(depth - 1)
    return "(%s %s %s)" % (truth(depth - 1), random.choice(["and", "or"]), truth(depth - 1))


def tag(inner):
    return "{%" + random.choice(["", "", "-"]) + " " + inner + " " + random.choice(["", "", "-"]) + "%}"


def body(depth):
    out = []
    for _ in range(random.randint(1, 4)):
        pick = random.randrange(11 if depth else 5)
        if pick < 2:
            out.append(random.choice(["text ", "\n  ", "<p>", " { % } ", "{", "a\n\n"]))
        elif pick < 4:
            out.append("{{%s %s %s}}" % (random.choice(["", "-"]), random.choice([string(2), number(2), string(1)]), random.choice(["", "-"])))
        elif pick == 4:
            out.append(random.choice(["{# a 'note #}", "{#- %} -#}", "{% raw %} {{ x }} {% endraw %}", "{{ missing }}", '{% include "part" %}']))
        elif pick < 7:
            out.append(tag("if " + truth(2)) + body(depth - 1))
            for _ in range(random.randrange(2)):
                out.append(tag("elif " + truth(1)) + body(depth - 1))
            out.append(random.choice(["", tag("else") + body(depth - 1)]) + tag("endif"))
        elif pick < 10:
            head = random.choice(["for x in list", "for x in bare", "for x in numbers", "for k, x in user.items()", "for x in rows", "for x in user"])
            inner = random.choice(["{{ x.label }}", "{{ loop.index }}", "{{ x }}", "{% if not loop.last %}, {% endif %}", "{{ loop.index0 * loop.length }}"])
            if "rows" in head or "items" in head:
                inner = inner.replace("{{ x }}", "{{ loop.first and 1 or 2 }}")
            out.append(tag(head) + inner + body(depth - 1) + random.choice(["", tag("else") + "none"]) + tag("endfor"))
        else:
            out.append(tag("set v = " + string(1)) + "{{ v }}")
    return "".join(out)


def case():
    files = {"part": "[{{ name }}{% if x is defined %}+{% endif %}]"}
    if random.random() < 0.3:
        files["base"] = "<{% block one %}A{{ count }}{% endblock %}|" + body(1) + "|{% block two %}" + body(1) + "{% endblock %}>"
        files["main"] = '{% extends "base" %} left out {% block ' + random.choice(["one", "two"]) + " %}" + body(1) + \
            random.choice(["", "{{ super() }}"]) + "{% endblock %}"
    else:
        files["main"] = body(3)
    return files


count = 0
while count < 1500:
    files = case()
    env = jinja2.Environment(loader=jinja2.DictLoader(files), autoescape=True, keep_trailing_newline=True,
                             undefined=type("Loud", (jinja2.ChainableUndefined,), {"__str__": jinja2.StrictUndefined.__str__, "__html__": jinja2.StrictUndefined.__str__, "__iter__": jinja2.StrictUndefined.__iter__}),
                             finalize=lambda value: "" if value is None else value)
    try:
        text = env.get_template("main").render(DATA)
    except (jinja2.TemplateError, TypeError, ZeroDivisionError):
        text = None
    # Most random templates have a mistake, so keep only some of those.
    if text is None and random.random() < 0.9:
        continue
    # Python writes these in its own way.
    if text and any(word in text for word in ("True", "False", "[&#39;", "{&#39;", "e+", "e-", ".0")):
        continue
    files = {name: source.replace("user.items()", "user") for name, source in files.items()}
    print(json.dumps({"files": files, "data": DATA, "text": text}, ensure_ascii=False))
    count += 1
