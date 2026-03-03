"""Lightweight template rendering for VaultAPI."""

import html
import re


def render_template(template_str, context):
    """Replace ``{{variable}}`` placeholders with values from *context*.
    
    Values are HTML-escaped to prevent XSS attacks.
    """

    def _replace(match):
        var_name = match.group(1).strip()
        value = context.get(var_name, "")
        # Escape HTML special characters
        return html.escape(str(value))

    return re.sub(r"\{\{(.+?)\}\}", _replace, template_str)


def render_user_profile(username, bio):
    """Return an HTML fragment for a user profile card."""
    template = (
        '<div class="profile">'
        "<h1>{{username}}</h1>"
        '<p class="bio">{{bio}}</p>'
        "</div>"
    )
    return render_template(template, {"username": username, "bio": bio})


def render_document_list(documents):
    """Return an HTML ``<ul>`` listing *documents*."""
    items = []
    for doc in documents:
        item_tpl = '<li class="doc-item">{{title}} &mdash; {{owner}}</li>'
        items.append(render_template(item_tpl, doc))
    return '<ul class="doc-list">' + "".join(items) + "</ul>"
