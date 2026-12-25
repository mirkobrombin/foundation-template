# template

Templates for HTML, mails and other text, in the style of Jinja, for Foundation programs.

- `New` starts a set of templates. `Add` reads a template for HTML and `AddText` one for plain text. Both tell the line
  of a mistake at once, not when a page is asked for.
- `Render` writes a template with data, a `jsontree.Document`.
- `Escape` turns a text into HTML that shows it.

In HTML all values get escapes, so that nobody can put tags or scripts into a page. `safe` turns this off for a value
that is HTML already. The escapes suit text and attributes in quotes. Inside of a `<script>` write `{{ value|json }}`,
and check yourself that an address from others does not begin with `javascript:`.

A name that the data does not have is a mistake when it is written or looped over. In a condition it counts as false.

## Language

```
{% extends "page.html" %}            {% include "menu.html" %}
{% block title %}{{ super() }}: {{ user.name }}{% endblock %}
{% for item in items %}{{ loop.index }}. {{ item.title }}{% else %}Nothing here.{% endfor %}
{% for key, value in map %}{{ key }}={{ value }}{% endfor %}
{% if count > 1 and not hidden %}many{% elif count == 1 %}one{% else %}none{% endif %}
{% set total = price * count %}      {% raw %}{{ left as it is }}{% endraw %}
{{ "yes" if item in list else "no" }}{# a note #}
```

- `loop` has `index`, `index0`, `first`, `last` and `length`.
- The signs are `+ - * / // % ~ == != < > <= >= in and or not`. `~` joins texts. `is defined` and `is none` test values.
- A `-` at the inside of a tag, as in `{%- if a -%}`, drops the blanks next to it.
- The filters are `upper`, `lower`, `title`, `capitalize`, `trim`, `length`, `first`, `last`, `default(value)`,
  `join(sign)`, `replace(old, new)`, `truncate(length)`, `fixed(digits)`, `abs`, `url`, `json`, `escape` and `safe`.

Some things differ from Jinja: there are no macros and no calls, a loop over a map with one name gives the keys, one
with two names gives keys and values without `items()`, and one over nothing is empty. True values are written as `true`.

## Use

```
dependency jsontree ^0.1.0 registry foundation
dependency template ^0.1.0 registry foundation
```

```foundation
import jsontree
import template

fn page(name String) Result<String, String> {
    var site = template.New()
    const added = site.Add("hello", "<p>Hello {{ name }}!</p>")
    match added {
        Ok: {}
        Err(reason): {
            return .Err(reason)
        }
    }
    var data = jsontree.NewWriter()
    data.StartMap()
    data.Key("name")
    data.String(name)
    data.End()
    const written = data.Finish() else reason {
        return .Err(reason)
    }
    const document = jsontree.Parse(written) else reason {
        return .Err(reason)
    }
    site.Render("hello", document)
}
```

The tests compare 1500 random templates with what [Jinja2](https://jinja.palletsprojects.com) makes of them.
`gen/main.py` writes them.

## License

MIT OR Apache-2.0.
