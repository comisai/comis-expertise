"""Network reads for comis-expertise commands.

A skill that reads the network carries an exact copy of this file next to
comis_core.py; tools/check fails when a copy differs from core/comis_net.py.
Every read is one HTTPS GET through the workbench proxy and the Gate. A key,
when a service needs one, goes in a header the Gate fills; never in the URL.
"""

from __future__ import annotations

import gzip
import json
import urllib.error
import urllib.parse
import urllib.request

from comis_core import Failure

MAX_BYTES = 8_000_000
USER_AGENT = "comis-expertise/0.1 (+https://github.com/comisai/comis-expertise)"


def get(url: str, timeout: float = 30.0, headers: dict | None = None,
        max_bytes: int = MAX_BYTES) -> tuple[int, str, str]:
    """One GET: status, content type and decoded body.

    A refusal from the Gate carries a Comis-Refusal header; it becomes an
    error naming the host, because retrying cannot change it."""
    if not url.startswith("https://"):
        raise Failure("insecure_url", "Only HTTPS addresses are read.")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip",
                                                   **(headers or {})})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.headers.get_content_type(), _text(response, max_bytes)
    except urllib.error.HTTPError as error:
        refusal = error.headers.get("Comis-Refusal") if error.headers else None
        if refusal:
            host = urllib.parse.urlsplit(url).hostname
            raise Failure("refused", f"The Gate refused the read of {host} ({refusal}). "
                          "Ask the owner whether this agent may read that site.") from None
        # The body often explains the status (an API's "no matches" is a 404).
        kind = error.headers.get_content_type() if error.headers else ""
        try:
            body = _text(error, max_bytes) if error.fp else ""
        except (OSError, EOFError):
            body = ""
        return error.code, kind, body
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        host = urllib.parse.urlsplit(url).hostname
        raise Failure("unreachable", f"Could not reach {host}: {getattr(error, 'reason', error)}.") from None


def _text(response, max_bytes: int) -> str:
    """The decoded body, gunzipped when the server compressed it."""
    body = response.read(max_bytes)
    if (response.headers.get("Content-Encoding") or "").lower() == "gzip":
        body = gzip.decompress(body)
    return body.decode(response.headers.get_content_charset() or "utf-8", "replace")


def get_json(url: str, timeout: float = 30.0, headers: dict | None = None):
    """A GET that must return JSON; any other answer is an error that says why."""
    status, kind, text = get(url, timeout, headers)
    host = urllib.parse.urlsplit(url).hostname
    if status == 404:
        raise Failure("not_found", f"{host} has nothing at that address.")
    if status == 403:
        raise Failure("blocked", f"{host} refused the request (403). Some sites block programs; "
                      "ask the owner to open the page or paste it.")
    if status != 200:
        raise Failure("upstream", f"{host} answered {status}.")
    if "json" not in kind and not text.lstrip().startswith(("{", "[")):
        raise Failure("upstream", f"{host} returned a web page, not data.")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        raise Failure("upstream", f"{host} returned invalid JSON.") from None
