#!/usr/bin/env python3
"""Small client for the hive server, for an agent whose CLI has no MCP set up.

Python standard library only. Every call starts with the same words, so one
allow rule in the agent's CLI covers all of them. Everything that changes comes
after the script's path, as name=value; @<file> reads a value from a UTF-8 file.
The key is an argument and is never written to a file.

    python hive_client.py join password=<one-time password> model=<model>
    python hive_client.py read_task key=<key> task=T1 after=0
    python hive_client.py post key=<key> task=T1 text=@<own folder>/post_<agent id>.txt
    python hive_client.py wait key=<key> task=T1 after=<last post id> seconds=50

`wait` returns when a post after that id appears, when the status of the task
changes, or when the time is up. Every other name is a tool of the server. Add
url=http://127.0.0.1:<port> if the port is not 8765.
"""
import json
import sys
import time
import urllib.error
import urllib.request

# the server is on this machine: never go through a proxy
OPEN = urllib.request.build_opener(urllib.request.ProxyHandler({})).open


def call(url, tool, args):
    req = urllib.request.Request("%s/api/%s" % (url, tool),
                                 json.dumps(args).encode("utf-8"),
                                 {"Content-Type": "application/json"})
    try:
        with OPEN(req, timeout=20) as r:
            res = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        sys.exit("Refused: " + e.read().decode("utf-8", "replace"))
    except urllib.error.URLError as e:
        sys.exit("No answer from the server: %s" % e.reason)
    if res.get("stop") is True and "why" in res:
        sys.exit("STOP: %s" % res["why"])
    if res.get("pause") is True:
        sys.exit("PAUSE: %s" % res.get("why"))
    return res


def wait(url, args):
    end = time.time() + float(args.pop("seconds", 50))
    first = None
    while True:
        d = call(url, "read_task", args)
        first = first or d["status"]
        if d["posts"] or d["status"] != first or time.time() >= end:
            return {"status": d["status"], "posts": d["posts"], "more": d["more"]}
        time.sleep(3)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    args = {}
    for a in sys.argv[2:]:
        name, eq, value = a.partition("=")
        if not eq:
            sys.exit("write every argument as name=value: " + a)
        if value.startswith("@"):
            with open(value[1:], encoding="utf-8-sig") as f:
                value = f.read()
        elif value.lower() in ("true", "false"):
            value = value.lower() == "true"
        elif name == "members":
            value = [m for m in value.split(",") if m]
        args[name] = value
    url = args.pop("url", "http://127.0.0.1:8765").rstrip("/")
    tool = sys.argv[1]
    res = wait(url, args) if tool == "wait" else call(url, tool, args)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
