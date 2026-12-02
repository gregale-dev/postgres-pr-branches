"""Prove that two protected review apps do not share a Postgres database."""
import argparse
import json
import os
import secrets
import urllib.error
import urllib.parse
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def validated_origin(value):
    parsed = urllib.parse.urlsplit(value)
    if (
        parsed.scheme != "https"
        or not (parsed.hostname or "").endswith(".gregale.app")
        or parsed.username is not None
        or parsed.password is not None
        or parsed.port not in (None, 443)
        or parsed.path not in ("", "/")
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError("Use the exact HTTPS *.gregale.app URL printed for each disposable app.")
    return f"https://{parsed.hostname}"


def expect(condition, message):
    if not condition:
        raise RuntimeError(message)


client = urllib.request.build_opener(NoRedirect)


def request(url, marker, method="GET", token=None):
    headers = {"Authorization": "Bearer " + token} if token else {}
    req = urllib.request.Request(f"{url}/markers/{marker}", headers=headers, method=method)
    try:
        with client.open(req, timeout=60) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, {}


def marker(url, name, token, present, method="GET"):
    status, body = request(url, name, method, token)
    expect(status == (201 if method == "POST" else 200), f"{method} {url}: HTTP {status}")
    expect(
        body == {
            "fixture": "gregale-postgres-pr-database",
            "marker": name,
            "present": present,
            "migration_credential_visible": False,
        },
        f"{method} {url}: unexpected fixture state for {name!r}",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("first")
    parser.add_argument("second")
    source, first, second = map(validated_origin, vars(parser.parse_args()).values())
    expect(len({source, first, second}) == 3, "The three app URLs must be distinct.")
    token = os.environ["GREGALE_SMOKE_TOKEN"]
    expect(bool(token), "Set GREGALE_SMOKE_TOKEN to a key from the fixture apps' owning account.")
    for url in (source, first, second):
        status, _ = request(url, "seed")
        expect(status in (401, 403), f"{url}: should reject anonymous traffic; got HTTP {status}")
        marker(url, "seed", token, True)
    for target, other in ((first, second), (second, first)):
        name = "review-" + secrets.token_hex(10)
        marker(target, name, token, True, "POST")
        marker(target, name, token, True)
        marker(other, name, token, False)
        marker(source, name, token, False)
    print("Both review apps saw their own writes. Neither saw the other's write; the source saw neither.")


if __name__ == "__main__":
    main()
