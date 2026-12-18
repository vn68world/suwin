"""Remove unwanted tracking parameters from links in generated content."""
from html import escape, unescape
from urllib.parse import unquote_plus, urlsplit, urlunsplit
import re


def clean_tracking_links(html):
    def clean_href(match):
        original = unescape(match.group(2))
        try:
            parts = urlsplit(original)
        except ValueError:
            return match.group(0)
        parameters = parts.query.split("&")
        def unwanted(parameter):
            key, _, value = parameter.partition("=")
            return unquote_plus(key).lower() == "utm_source" and unquote_plus(value).lower() == "chatgpt.com"
        kept = [parameter for parameter in parameters if not unwanted(parameter)]
        if kept == parameters:
            return match.group(0)
        cleaned = urlunsplit(parts._replace(query="&".join(kept)))
        return match.group(1) + escape(cleaned, quote=True) + match.group(3)
    return re.sub(r'(\bhref\s*=\s*")([^"]*)(")', clean_href, html, flags=re.I)
