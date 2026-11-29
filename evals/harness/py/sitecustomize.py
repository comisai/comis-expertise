"""Serves an evaluation case's recorded web answers and fixed date.

The runner puts this folder on PYTHONPATH in every case container, so
Python loads it at start. When COMIS_EVAL_HTTP names a folder of answer
files, a GET whose address an answer file names gets that answer instead of
the network; any other address goes to the network, where the egress proxy
refuses it. Both arms of a case see the same answers. This file is part of
the evaluation harness, never of a skill.

When COMIS_EVAL_TODAY holds a date (YYYY-MM-DD), date.today() and
datetime.now() answer as of that day, so a scenario set on a past or
future day sees the same day in both arms. COMIS_EVAL_NOW holds a moment
with its offset (2026-10-15T20:40:00-04:00) and fixes the clock as well:
the clock starts there and runs, and date.today() is that moment's date.

When COMIS_EVAL_RECORD names a folder (only when a fixture is built, never
in a case), every GET goes to the network and its answer is saved there as
an answer file, so a fixture holds real public data.

An answer file is JSON: {"url": "https://...", "match": "exact" or
"prefix", "status": 200, "content_type": "application/json", "body": a
string, or any JSON value, which is sent as JSON}.
"""

import datetime as _datetime
import email.message
import gzip
import hashlib
import io
import json
import os
import urllib.error
import urllib.request
import urllib.response

_FOLDER = os.environ.get("COMIS_EVAL_HTTP")
_TODAY = os.environ.get("COMIS_EVAL_TODAY")
_NOW = os.environ.get("COMIS_EVAL_NOW")
_RECORD = os.environ.get("COMIS_EVAL_RECORD")


def _answers():
    found = []
    if not _FOLDER or not os.path.isdir(_FOLDER):
        return found
    for name in sorted(os.listdir(_FOLDER)):
        if name.endswith(".json"):
            with open(os.path.join(_FOLDER, name), encoding="utf-8") as handle:
                found.append(json.load(handle))
    return found


def _lookup(url):
    for answer in _answers():
        target = answer["url"]
        if url == target or (answer.get("match") == "prefix" and url.startswith(target)):
            return answer
    return None


def _response(url, status, content_type, text):
    headers = email.message.Message()
    headers["Content-Type"] = content_type if "charset" in content_type else f"{content_type}; charset=utf-8"
    data = io.BytesIO(text.encode("utf-8"))
    if status >= 400:
        raise urllib.error.HTTPError(url, status, "error", headers, data)
    return urllib.response.addinfourl(data, headers, url, status)


def _save(url, status, headers, body):
    if (headers.get("Content-Encoding") or "").lower() == "gzip":
        body = gzip.decompress(body)
    text = body.decode(headers.get_content_charset() or "utf-8", "replace")
    kind = headers.get_content_type()
    name = hashlib.sha256(url.encode()).hexdigest()[:16] + ".json"
    os.makedirs(_RECORD, exist_ok=True)
    with open(os.path.join(_RECORD, name), "w", encoding="utf-8") as handle:
        json.dump({"url": url, "match": "exact", "status": status, "content_type": kind, "body": text}, handle, indent=1)
    return status, kind, text


def record():
    real = urllib.request.urlopen

    def urlopen(request, *args, **kwargs):
        url = request.full_url if isinstance(request, urllib.request.Request) else str(request)
        try:
            with real(request, *args, **kwargs) as response:
                status, kind, text = _save(url, response.status, response.headers, response.read())
        except urllib.error.HTTPError as error:
            status, kind, text = _save(url, error.code, error.headers, error.read() if error.fp else b"")
        return _response(url, status, kind, text)

    urllib.request.urlopen = urlopen


def install():
    real = urllib.request.urlopen

    def urlopen(request, *args, **kwargs):
        url = request.full_url if isinstance(request, urllib.request.Request) else str(request)
        answer = _lookup(url)
        if answer is None:
            return real(request, *args, **kwargs)
        body = answer.get("body", "")
        if not isinstance(body, str):
            body = json.dumps(body)
        headers = email.message.Message()
        headers["Content-Type"] = f"{answer.get('content_type', 'application/json')}; charset=utf-8"
        status = int(answer.get("status", 200))
        data = io.BytesIO(body.encode("utf-8"))
        if status >= 400:
            raise urllib.error.HTTPError(url, status, answer.get("reason", "error"), headers, data)
        return urllib.response.addinfourl(data, headers, url, status)

    urllib.request.urlopen = urlopen


def fix_today(day, moment=None):
    real_date, real_datetime = _datetime.date, _datetime.datetime
    if moment is not None:
        utc = _datetime.timezone.utc
        shift = moment - real_datetime.now(utc)
        zone = moment.tzinfo
    else:
        fixed = real_date.fromisoformat(day)
        shift = fixed - real_date.today()
        zone = None

    class FixedDate(real_date):
        @classmethod
        def today(cls):
            if zone is not None:
                current = (real_datetime.now(_datetime.timezone.utc) + shift).astimezone(zone)
                return cls(current.year, current.month, current.day)
            return cls(fixed.year, fixed.month, fixed.day)

    class FixedDateTime(real_datetime):
        @classmethod
        def now(cls, tz=None):
            return real_datetime.now(tz) + shift

        @classmethod
        def today(cls):
            return real_datetime.today() + shift

        @classmethod
        def utcnow(cls):
            return real_datetime.utcnow() + shift

    _datetime.date = FixedDate
    _datetime.datetime = FixedDateTime


if _RECORD:
    record()
elif _FOLDER:
    install()
if _NOW:
    fix_today(None, _datetime.datetime.fromisoformat(_NOW))
elif _TODAY:
    fix_today(_TODAY)
