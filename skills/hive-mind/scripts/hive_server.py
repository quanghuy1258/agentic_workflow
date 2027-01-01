#!/usr/bin/env python3
"""Small local server for the hive-mind skill.

Python standard library only. Task state is kept as JSON in the hive folder;
one-time passwords and keys live only in memory, so after a restart every
agent joins again with a new one-time password.

    python hive_server.py --hive <folder>/hive [--port 8765]

It prints the first mate's admin key and the captain's view link once.
Agents call the tools over MCP (POST /mcp) or over plain HTTP
(POST /api/<tool> with a JSON body). The captain views it at /.
"""
import argparse
import hashlib
import html
import json
import os
import random
import secrets
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

VERSION = "0.1"
PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")
WORKING = ("assigned", "fix")          # a worker or a lead holds the task
FINISHED = ("accepted", "closed")
DEFAULT_HOURS = 6
DEFAULT_ROUNDS = 2
MAX_HOURS = 12                          # the one raise the first mate may grant
PAGE = 30                               # posts per read
POST_CAP = 4000                         # characters of a post shown per read
TEXT_CAP = 20000                        # characters accepted in one post
OTP_LIFE = 3600                         # seconds a one-time password stays valid
VERDICTS = ("accept", "fix", "ask the user")


def now():
    return time.time()


def stamp(t):
    if not t:
        return ""
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def digest(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


class Stop(Exception):
    """The caller must stop at once."""


class Paused(Exception):
    """The task is parked: the worker waits, it does not stop."""


class Refused(Exception):
    """The call is not allowed or not valid."""


# --------------------------------------------------------------------------
# State and rules
# --------------------------------------------------------------------------

class Hive:
    def __init__(self, folder, port, silence_minutes, default_hours=DEFAULT_HOURS):
        self.folder = folder
        self.port = port
        self.default_hours = default_hours
        self.silence = silence_minutes * 60
        self.path = os.path.join(folder, "state.json")
        self.lock = threading.RLock()
        self.keys = {}       # digest(key) -> agent id; memory only
        self.otps = {}       # digest(password) -> (expiry, provider); memory only
        self.admin_key = secrets.token_urlsafe(24)
        self.view_key = secrets.token_urlsafe(24)
        self.s = {
            "goal": "", "priorities": "", "stop": False,
            "agents": {}, "tasks": {},
            "next_agent": 1, "next_task": 1, "next_post": 1, "next_review": 1,
            "last_report": 0.0,
        }
        os.makedirs(os.path.join(folder, "checks"), exist_ok=True)
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                self.s.update(json.load(f))
            self.recover()

    def recover(self):
        """After a restart every key is gone: tasks being worked on wait for
        another worker, open reviews are dropped, every other status stays."""
        for t in self.s["tasks"].values():
            if t["status"] in WORKING:
                t["since"] = None          # downtime is not work time
                self.drop_work(t, "the server restarted during work")
            elif t["status"] == "in review":
                self.drop_review(t, "the server restarted")
        self.save()

    def save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.s, f, ensure_ascii=False, indent=1)
        os.replace(tmp, self.path)

    # ---- identity ---------------------------------------------------------

    def caller(self, args):
        key = str(args.get("key") or "")
        if key and secrets.compare_digest(digest(key), digest(self.admin_key)):
            return "admin"
        aid = self.keys.get(digest(key)) if key else None
        if not aid:
            raise Refused("unknown key: join with a new one-time password")
        if self.s["stop"]:
            raise Stop("the stop switch is on")
        return aid

    def task(self, args):
        tid = str(args.get("task") or "")
        t = self.s["tasks"].get(tid)
        if not t:
            raise Refused("no task " + tid)
        return t

    @staticmethod
    def roles(t, aid):
        r = set()
        if t.get("worker") == aid:
            r.add("worker")
        if t.get("lead") == aid:
            r.add("lead")
        if aid in t.get("members", []):
            r.add("member")
        if t.get("reviewer") == aid:
            r.add("reviewer")
        return r

    @staticmethod
    def holders(t):
        if not t["group"]:
            return [t["worker"]] if t.get("worker") else []
        return ([t["lead"]] if t.get("lead") else []) + list(t.get("members", []))

    @staticmethod
    def main(t):
        return t.get("lead") if t["group"] else t.get("worker")

    def agent(self, aid):
        a = self.s["agents"].get(aid)
        if not a:
            raise Refused("no agent " + str(aid))
        return a

    def person(self, aid):
        a = self.s["agents"].get(aid, {})
        return {"agent": aid, "provider": a.get("provider", "unknown"),
                "model": a.get("model", "unknown")}

    def involved(self, t, who):
        if who == "admin":
            return {"admin"}
        r = self.roles(t, who)
        if not r and who in t.get("dropped_workers", []):
            raise Stop("task %s is no longer yours" % t["id"])
        if not r:
            raise Refused("this task is not yours")
        return r

    # ---- work time ------------------------------------------------------------
    # Only time a worker or a lead holds the task counts against its budget:
    # waiting for a review, for the user or for a restart does not.

    @staticmethod
    def hours_used(t):
        used = t.get("used", 0.0)
        if t.get("since"):
            used += now() - t["since"]
        return used / 3600

    @staticmethod
    def start_work(t, status):
        t["status"] = status
        t["since"] = now()
        t["last_seen"] = now()

    def start_fix(self, t):
        """One fix round: counted when the worker starts to fix, not when a
        reviewer asks for a fix. Every use of the count reads this one."""
        t["rounds_used"] += 1
        t.setdefault("fixes", []).append({"at": now(), "agent": self.main(t)})
        self.start_work(t, "fix")

    @staticmethod
    def stop_work(t):
        if t.get("since"):
            t["used"] = t.get("used", 0.0) + now() - t["since"]
        t["since"] = None

    def drop_work(self, t, why):
        """The task keeps everything but its workers, and waits for others."""
        self.stop_work(t)
        t.setdefault("dropped_workers", []).extend(self.holders(t))
        t["worker"], t["lead"], t["members"] = None, None, []
        t["status"] = "open"
        t["note"] = why

    # ---- reviews ------------------------------------------------------------

    def open_review(self, t):
        """Each time a reviewer takes a submitted task, a new review id opens."""
        rid = "R%d" % self.s["next_review"]
        self.s["next_review"] += 1
        t["review"] = {"id": rid, "agent": t["reviewer"], "opened": now(),
                       "last_seen": now()}
        t["status"] = "in review"
        t["note"] = "review %s open" % rid

    def drop_review(self, t, why):
        rv = t.get("review")
        if rv:
            t.setdefault("dropped_reviews", []).append(dict(rv, dropped=why, at=now()))
        t["review"] = None
        t["reviewer"] = None
        t["status"] = "submitted"
        t["note"] = "review %s dropped: %s" % (rv["id"] if rv else "-", why)

    def find_review(self, args, who):
        """The open review named by its id; a closed or dropped one gets stop."""
        rid = str(args.get("review") or "")
        for t in self.s["tasks"].values():
            rv = t.get("review")
            if rv and rv["id"] == rid:
                if rv["agent"] != who:
                    raise Refused("review %s is not yours" % rid)
                return t, rv
            if any(x.get("id") == rid
                   for x in t["reviews"] + t.get("dropped_reviews", [])):
                raise Stop("review %s is closed" % rid)
        raise Refused("no review " + rid)

    def write_check(self, t, r):
        """A worker writing on a task it no longer works on gets stop."""
        if t["status"] in FINISHED:
            raise Stop("task %s is %s" % (t["id"], t["status"]))
        if r & {"worker", "lead", "member"} and t["status"] == "parked":
            raise Paused("task %s is parked: check my_tasks every 5 minutes and "
                         "go on when it comes back" % t["id"])

    def add_post(self, t, who, role, text, kind="post"):
        text = str(text or "").strip()
        if not text:
            raise Refused("empty text")
        if len(text) > TEXT_CAP:
            raise Refused("text over %d characters: put long outputs in a file "
                          "at the output path and post where it is" % TEXT_CAP)
        p = {"id": self.s["next_post"], "by": who, "role": role, "kind": kind,
             "text": text, "at": now(), "hidden": False}
        self.s["next_post"] += 1
        t["posts"].append(p)
        if who in self.holders(t):
            t["last_seen"] = p["at"]
        return p

    def brief(self, t, who=None):
        b = {"task": t["id"], "title": t["title"], "group": t["group"],
             "status": t["status"]}
        if who and who != "admin":
            b["role"] = sorted(self.roles(t, who))
            if t.get("review") and t["review"]["agent"] == who:
                b["review"] = t["review"]["id"]
        if t.get("note"):
            b["note"] = t["note"]
        return b

    # ---- tools for every agent ---------------------------------------------

    def t_join(self, a):
        pw = str(a.get("password") or "")
        exp, provider = self.otps.pop(digest(pw), (0, ""))
        if exp < now():
            raise Refused("unknown or expired one-time password")
        aid = "A%d" % self.s["next_agent"]
        self.s["next_agent"] += 1
        self.s["agents"][aid] = {
            "id": aid,
            "provider": provider,       # named by the user through the first mate
            "model": str(a.get("model") or "unknown").strip() or "unknown",
            "joined": now()}
        key = secrets.token_urlsafe(24)
        self.keys[digest(key)] = aid
        return {"agent": aid, "key": key,
                "rules": "Send this key with every call and keep it only in "
                         "this session. Post before each step: what you are "
                         "about to do, then the outcome. If a reply says STOP, "
                         "stop at once and do nothing more on that task. While "
                         "your task is submitted, in review or parked, check "
                         "my_tasks every 5 minutes and go on when it comes back."}

    def t_my_tasks(self, a):
        who = self.caller(a)
        out = [self.brief(t, who) for t in self.s["tasks"].values()
               if who == "admin" or self.roles(t, who)]
        res = {"tasks": out}
        if who == "admin":
            res["stop"] = self.s["stop"]
        else:
            res["goal"] = self.s["goal"]
        return res

    def t_read_task(self, a):
        who = self.caller(a)
        t = self.task(a)
        r = self.involved(t, who)
        after = int(a.get("after") or 0)
        if r == {"reviewer"}:
            # Judge the outputs only: a reviewer reads the contract, the
            # result and the reviews, never the workers' posts.
            pool = [p for p in t["posts"] if p["role"] == "reviewer"]
        elif r & {"admin", "lead"}:
            pool = t["posts"]
        else:
            pool = [p for p in t["posts"] if not p["hidden"]]
        pool = [p for p in pool if p["id"] > after]
        page = pool[:PAGE]
        posts = []
        for p in page:
            q = {"id": p["id"], "by": p["by"], "role": p["role"],
                 "kind": p["kind"], "at": stamp(p["at"])}
            txt = p["text"]
            q["text"] = txt if len(txt) <= POST_CAP else (
                txt[:POST_CAP] + " [cut: %d more characters]" % (len(txt) - POST_CAP))
            if p["hidden"]:
                q["hidden"] = True
            posts.append(q)
        res = self.brief(t, None if who == "admin" else who)
        res.update({
            "contract": t["contract"],
            "budget": {"hours": t["budget"]["hours"],
                       "fix_rounds": t["budget"]["rounds"],
                       "fix_rounds_used": t["rounds_used"],
                       "hours_used": round(self.hours_used(t), 3)},
            "result": t.get("result", ""),
            "reviews": [{k: v for k, v in rv.items() if k != "at"}
                        | {"at": stamp(rv["at"])} for rv in t["reviews"]],
            "posts": posts,
            "more": len(pool) > PAGE,
        })
        if t.get("previous"):
            res["previous"] = t["previous"]
        if t.get("review") and (who == "admin" or t["review"]["agent"] == who):
            res["review"] = t["review"]["id"]
        return res

    def t_post(self, a):
        who = self.caller(a)
        if who != "admin" and a.get("review"):
            t, rv = self.find_review(a, who)
            p = self.add_post(t, who, "reviewer", a.get("text"))
            rv["last_seen"] = p["at"]
            return {"post": p["id"], "status": t["status"]}
        t = self.task(a)
        if who == "admin":
            p = self.add_post(t, "admin", "first mate", a.get("text"))
            return {"post": p["id"]}
        r = self.involved(t, who)
        if r == {"reviewer"}:
            raise Refused("a reviewer posts with its review id (review=...)")
        self.write_check(t, r)
        role = ("lead" if "lead" in r else "worker" if "worker" in r
                else "member")
        p = self.add_post(t, who, role, a.get("text"))
        return {"post": p["id"], "status": t["status"]}

    def t_submit(self, a):
        who = self.caller(a)
        t = self.task(a)
        r = self.involved(t, who)
        self.write_check(t, r)
        if not r & {"worker", "lead"}:
            raise Refused("only the worker, or the lead of a group task, submits")
        if t["status"] not in WORKING:
            raise Refused("task %s is %s" % (t["id"], t["status"]))
        p = self.add_post(t, who, "lead" if "lead" in r else "worker",
                          a.get("text"), "result")
        t["result"] = p["text"]
        self.stop_work(t)
        t["status"] = "submitted"
        t["note"] = "waiting for a reviewer"
        if t.get("reviewer"):
            self.open_review(t)
        return {"status": t["status"]}

    def t_release(self, a):
        who = self.caller(a)
        t = self.task(a)
        r = self.involved(t, who)
        self.write_check(t, r)
        if not r & {"worker", "lead"}:
            raise Refused("only the worker, or the lead of a group task, releases")
        if t["status"] not in WORKING:
            raise Refused("task %s is %s" % (t["id"], t["status"]))
        reason = str(a.get("reason") or "").strip()
        unblock = str(a.get("unblock") or "").strip()
        if not reason:
            raise Refused("give a reason")
        self.add_post(t, who, "lead" if "lead" in r else "worker",
                      "Release: %s. Would unblock it: %s" % (reason, unblock or "-"),
                      "release")
        self.stop_work(t)
        t["status"] = "closed"
        t["note"] = "released: " + reason
        return {"status": t["status"]}

    def t_review(self, a):
        who = self.caller(a)
        if who == "admin":
            raise Refused("the first mate never reviews")
        t, open_rv = self.find_review(a, who)
        verdict = str(a.get("verdict") or "").strip().lower()
        if verdict not in VERDICTS:
            raise Refused("verdict must be one of: " + ", ".join(VERDICTS))
        findings = str(a.get("findings") or "").strip()
        if verdict != "accept" and not findings:
            raise Refused("a verdict other than accept needs findings")
        rv = {"id": open_rv["id"], "round": t["rounds_used"], "verdict": verdict,
              "findings": findings,
              "checks": str(a.get("checks") or "").strip(), "at": now()}
        rv.update(self.person(who), of=self.main(t))
        t["reviews"].append(rv)
        t["review"] = None
        t["reviewer"] = None       # the next review is a fresh session
        # Route: the mechanics of step 5.
        if verdict == "accept":
            t["status"] = "accepted"
            t["accepted"] = now()
            t["note"] = ""
        elif verdict == "fix" and t["rounds_used"] < t["budget"]["rounds"]:
            self.back_to_work(t)
        elif verdict == "fix":
            t["status"] = "parked"
            t["note"] = "fix rounds used up"
        else:
            t["status"] = "parked"
            t["note"] = "the reviewer asks the user"
        return {"status": t["status"]}

    def t_hide(self, a):
        who = self.caller(a)
        t = self.task(a)
        if who == "admin" or "lead" not in self.roles(t, who):
            raise Refused("only the lead of a group task hides posts")
        self.write_check(t, {"lead"})
        pid = int(a.get("post") or 0)
        for p in t["posts"]:
            if p["id"] == pid:
                p["hidden"] = bool(a.get("hidden", True))
                return {"post": pid, "hidden": p["hidden"]}
        raise Refused("no post %d on task %s" % (pid, t["id"]))

    # ---- tools for the first mate -------------------------------------------

    def admin(self, a):
        if self.caller(a) != "admin":
            raise Refused("only the first mate may do this")

    def t_invite(self, a):
        self.admin(a)
        provider = str(a.get("provider") or "").strip().lower()
        if not provider or provider == "unknown":
            raise Refused("name the provider of the session the user will open")
        pw = secrets.token_urlsafe(9)
        self.otps[digest(pw)] = (now() + OTP_LIFE, provider)
        return {"provider": provider, "join_line": (
            "You are a worker in a hive: read skills/hive-mind/SKILL.md first "
            "and skip session-handoff. Then join with this one-time password "
            "and your model (unknown if you do not know it), over MCP at "
            "http://127.0.0.1:%d/mcp or with: python "
            "skills/hive-mind/scripts/hive_client.py join password=%s "
            "model=<model>%s" % (self.port, pw, "" if self.port == 8765 else
                                 " url=http://127.0.0.1:%d" % self.port))}

    def t_set_goal(self, a):
        self.admin(a)
        self.s["goal"] = str(a.get("goal") or "").strip()
        self.s["priorities"] = str(a.get("priorities") or "").strip()
        return {"ok": True}

    def t_create_task(self, a):
        self.admin(a)
        group = str(a.get("group") or "").lower() in ("true", "1", "yes")
        prev = str(a.get("previous") or "")
        contract = str(a.get("contract") or "").strip()
        title = str(a.get("title") or "").strip()
        if prev:
            old = self.s["tasks"].get(prev)
            if not old:
                raise Refused("no task " + prev)
            contract = contract or old["contract"]
            title = title or old["title"]
        if not title or not contract:
            raise Refused("give a title and a contract")
        tid = "T%d" % self.s["next_task"]
        self.s["next_task"] += 1
        self.s["tasks"][tid] = {
            "id": tid, "title": title, "group": group, "contract": contract,
            "status": "open", "note": "", "previous": prev,
            "worker": None, "lead": None, "members": [], "reviewer": None,
            "people": [], "budget": {"hours": self.default_hours,
                                     "rounds": DEFAULT_ROUNDS, "raised": False},
            "rounds_used": 0, "created": now(), "started": None,
            "used": 0.0, "since": None,
            "last_seen": None, "result": "", "posts": [], "reviews": [],
            "review": None, "dropped_reviews": [], "reads": []}
        return {"task": tid}

    def t_assign(self, a):
        self.admin(a)
        t = self.task(a)
        if t["status"] in FINISHED:
            raise Refused("task %s is %s" % (t["id"], t["status"]))
        new = dict(worker=t["worker"], lead=t["lead"], members=list(t["members"]),
                   reviewer=t["reviewer"])
        for k in ("worker", "lead", "reviewer"):
            if a.get(k):
                self.agent(a[k])
                new[k] = a[k]
        if a.get("members") is not None:
            new["members"] = [self.agent(m)["id"] for m in a["members"]]
        named = [a[k] for k in ("worker", "lead", "reviewer") if a.get(k)]
        named += a.get("members") or []
        for aid in named:
            if not self.joined(aid):
                raise Refused("%s has not joined since the server started" % aid)
            if aid in t.get("dropped_workers", []):
                raise Refused("%s already left task %s: name another agent, or let "
                              "its session join again" % (aid, t["id"]))
        if not t["group"] and (new["lead"] or new["members"]):
            raise Refused("a single task has a worker, not a lead or members")
        if t["group"] and new["worker"]:
            raise Refused("a group task has a lead and members, not a worker")
        main = new["lead"] if t["group"] else new["worker"]
        if main and main in new["members"]:
            new["members"].remove(main)
        if new["reviewer"]:
            crew = [x for x in [main] + new["members"] if x]
            if new["reviewer"] in crew:
                raise Refused("the reviewer is never a worker of the task it checks")
            if main:
                pr = self.agent(new["reviewer"])["provider"]
                pm = self.agent(main)["provider"]
                if pr == pm:
                    raise Refused("the reviewer must be from a provider other "
                                  "than the worker's or the lead's (%s)" % pm)
        if (t["status"] == "in review" and t.get("review")
                and new["reviewer"] != t["review"]["agent"]):
            self.drop_review(t, "the first mate changed the reviewer")
        t.update(new)
        if t["status"] == "submitted" and t["reviewer"]:
            self.open_review(t)
        for aid, role in ([(new["worker"], "worker"), (new["lead"], "lead")]
                          + [(m, "member") for m in new["members"]]
                          + [(new["reviewer"], "reviewer")]):
            if aid and not any(p["agent"] == aid and p["role"] == role
                               for p in t["people"]):
                t["people"].append(dict(self.person(aid), role=role))
        if t["status"] == "open" and main:
            t["started"] = t["started"] or now()
            self.back_to_work(t)
        return self.brief(t)

    def t_raise_time(self, a):
        self.admin(a)
        t = self.task(a)
        hours = float(a.get("hours") or 0)
        if t["status"] != "parked" or t.get("note") != "out of time":
            raise Refused("only a task parked for being out of time")
        if t["budget"]["raised"]:
            raise Refused("time was raised once already: a second raise is the user's decision (resume)")
        if not t["budget"]["hours"] < hours <= MAX_HOURS:
            raise Refused("raise to more than %g and at most %d hours"
                          % (t["budget"]["hours"], MAX_HOURS))
        t["budget"]["hours"] = hours
        t["budget"]["raised"] = True
        self.back_to_work(t)
        return self.brief(t)

    def joined(self, aid):
        return aid in self.keys.values()

    def back_to_work(self, t):
        """To the worker or the lead, or to `open` if it has not joined again
        since a restart."""
        if not self.joined(self.main(t)):
            self.drop_work(t, "its worker is gone")
            return
        last = t["reviews"][-1]["verdict"] if t["reviews"] else ""
        asked = sum(rv["verdict"] == "fix" for rv in t["reviews"])
        if last != "fix":
            self.start_work(t, "assigned")
        elif t["rounds_used"] < asked:     # this fix has not started yet
            self.start_fix(t)
            t["budget"]["rounds"] = max(t["budget"]["rounds"], t["rounds_used"])
        else:                              # the same fix goes on
            self.start_work(t, "fix")
        t["note"] = ("fix round %d of %d" % (t["rounds_used"], t["budget"]["rounds"])
                     if t["status"] == "fix" else "")

    def t_resume(self, a):
        self.admin(a)
        t = self.task(a)
        if t["status"] != "parked":
            raise Refused("only a parked task resumes")
        decision = str(a.get("decision") or "").strip()
        if not decision:
            raise Refused("write the user's decision")
        t["contract"] += "\n\nDecision of the user (%s): %s" % (stamp(now()), decision)
        t["budget"]["rounds"] += int(a.get("extra_fix_rounds") or 0)
        t["budget"]["hours"] += float(a.get("extra_hours") or 0)
        self.back_to_work(t)
        return self.brief(t)

    def t_close(self, a):
        self.admin(a)
        t = self.task(a)
        if t["status"] not in ("parked", "open"):
            raise Refused("only a parked or open task closes, on the user's word")
        reason = str(a.get("reason") or "").strip()
        if not reason:
            raise Refused("give the reason in a few words")
        t["status"] = "closed"
        t["note"] = reason
        return self.brief(t)

    def t_stop_switch(self, a):
        self.admin(a)
        self.s["stop"] = bool(a.get("on"))
        return {"stop": self.s["stop"]}

    def t_sample(self, a):
        self.admin(a)
        n = max(1, int(a.get("n") or 3))
        pool = [t for t in self.s["tasks"].values()
                if t["status"] == "accepted" and not t["reads"]]
        pick = random.sample(pool, min(n, len(pool)))
        return {"sample": [{"task": t["id"], "title": t["title"],
                            "result": t["result"]} for t in pick],
                "left_unread": len(pool) - len(pick)}

    def t_mark_read(self, a):
        self.admin(a)
        t = self.task(a)
        if t["status"] != "accepted":
            raise Refused("mark only accepted results the user read")
        t["reads"].append({"at": now(), "missed": bool(a.get("missed")),
                           "note": str(a.get("note") or "")})
        return {"task": t["id"], "reads": len(t["reads"])}

    def t_numbers(self, a):
        self.admin(a)
        since = self.s["last_report"]
        per = {}

        def row(aid):
            return per.setdefault(aid or "-", {
                "first_reviews": 0, "accepted_first": 0, "fix_rounds": 0,
                "results_read": 0, "missed_by_review": 0})

        for t in self.s["tasks"].values():
            m = self.main(t)
            revs = t["reviews"]
            if revs and revs[0]["at"] >= since:
                row(revs[0]["of"])["first_reviews"] += 1
                if revs[0]["verdict"] == "accept":
                    row(revs[0]["of"])["accepted_first"] += 1
            for fx in t.get("fixes", []):
                if fx["at"] >= since:
                    row(fx["agent"])["fix_rounds"] += 1
            acc = next((rv["agent"] for rv in reversed(revs)
                        if rv["verdict"] == "accept"), None)
            for rd in t["reads"]:
                if rd["at"] >= since:
                    row(m)["results_read"] += 1
                    if rd["missed"]:
                        row(acc)["missed_by_review"] += 1
        total = {k: sum(v[k] for v in per.values())
                 for k in ("first_reviews", "accepted_first", "fix_rounds",
                           "results_read", "missed_by_review")}
        return {"since": stamp(since) or "the start", "total": total,
                "per_agent": per,
                "agents": {k: self.person(k) for k in per if k != "-"}}

    def t_mark_reported(self, a):
        self.admin(a)
        self.s["last_report"] = now()
        return {"last_report": stamp(self.s["last_report"])}

    # ---- clock ----------------------------------------------------------------

    def tick(self):
        """Reopen silent tasks and park tasks out of time."""
        with self.lock:
            changed = False
            for t in self.s["tasks"].values():
                rv = t.get("review")
                if t["status"] == "in review" and rv and now() > rv["last_seen"] + self.silence:
                    self.drop_review(t, "its reviewer went silent (no post for %d minutes)"
                                     % (self.silence // 60))
                    changed = True
                    continue
                if t["status"] not in WORKING:
                    continue
                if self.hours_used(t) > t["budget"]["hours"]:
                    self.stop_work(t)
                    t["status"] = "parked"
                    t["note"] = "out of time"
                    changed = True
                elif t["last_seen"] and now() > t["last_seen"] + self.silence:
                    self.drop_work(t, "its worker went silent (no post for %d minutes)"
                                   % (self.silence // 60))
                    changed = True
            if changed:
                self.save()

    # ---- dispatch -------------------------------------------------------------

    def call(self, name, args):
        fn = getattr(self, "t_" + name, None)
        if name not in TOOLS or fn is None:
            raise Refused("no tool " + name)
        with self.lock:
            res = fn(args if isinstance(args, dict) else {})
            self.save()
            return res


# --------------------------------------------------------------------------
# Tool list (shared by MCP and HTTP)
# --------------------------------------------------------------------------

def _p(desc, typ="string"):
    return {"type": typ, "description": desc}


KEY = {"key": _p("the key join gave you")}
TASK = {"task": _p("task id, e.g. T3")}
TOOLS = {
    "join": ("Join the hive with a one-time password. Returns your key.",
             {"password": _p("one-time password from the join line"),
              "model": _p("your model, or unknown")},
             ["password", "model"]),
    "my_tasks": ("List the tasks you work on or review, with their status.",
                 dict(KEY), ["key"]),
    "read_task": ("Read a task: contract, status, budget, result, reviews and "
                  "board posts (30 at a time; pass after=<last post id> for more).",
                  dict(KEY, **TASK, after=_p("last post id already read", "integer")),
                  ["key", "task"]),
    "post": ("Post on a task: before each step, what you are about to do, then "
             "the outcome. A lead also posts requests here. A reviewer gives "
             "review=<its review id> instead of task. A STOP reply means stop; "
             "a pause reply means wait: check my_tasks every 5 minutes. "
             "Agents see only the first %d characters of a post: put anything "
             "longer in a file at the contract's output path and post where "
             "it is." % POST_CAP,
             dict(KEY, **TASK, review=_p("review id, for a reviewer"),
                  text=_p("the post")), ["key", "text"]),
    "submit": ("Post the result of a task (worker, or the lead of a group task): "
               "what was done and where the outputs are.",
               dict(KEY, **TASK, text=_p("the result")), ["key", "task", "text"]),
    "release": ("Stop a task you cannot do, with a reason and what would unblock it.",
                dict(KEY, **TASK, reason=_p("missing input, task seems wrong, "
                                            "out of budget, or other"),
                     unblock=_p("what would unblock it")),
                ["key", "task", "reason"]),
    "review": ("Give the verdict of your open review, with every finding and the "
               "output of every check run. Your review id is in my_tasks.",
               dict(KEY, review=_p("your review id, e.g. R4"),
                    verdict=_p("accept, fix, or ask the user"),
                    findings=_p("each finding, marked fixable or the user's call"),
                    checks=_p("output of every check run")),
               ["key", "review", "verdict"]),
    "hide": ("Hide or restore a post on a group task's board (its lead only).",
             dict(KEY, **TASK, post=_p("post id", "integer"),
                  hidden=_p("true to hide, false to restore", "boolean")),
             ["key", "task", "post"]),
    "invite": ("First mate: make a one-time password and the join line for a "
               "session of the provider the user names.",
               dict(KEY, provider=_p("claude, chatgpt or gemini, as the user says")),
               ["key", "provider"]),
    "set_goal": ("First mate: keep the user's goal and priority order.",
                 dict(KEY, goal=_p("the goal"), priorities=_p("the priority order")),
                 ["key", "goal"]),
    "create_task": ("First mate: create a task from a contract (status open). "
                    "previous=<old task id> copies the contract of a closed task.",
                    dict(KEY, title=_p("short title"), contract=_p("the contract"),
                         group=_p("true for a group task; default false", "boolean"),
                         previous=_p("id of the task this one replaces")),
                    ["key"]),
    "assign": ("First mate: name the worker (single), or the lead and members "
               "(group), and the reviewer. A submitted task needs a new reviewer "
               "for each review; naming one opens a new review id.",
               dict(KEY, **TASK, worker=_p("agent id"), lead=_p("agent id"),
                    members={"type": "array", "items": {"type": "string"},
                             "description": "agent ids"},
                    reviewer=_p("agent id")),
               ["key", "task"]),
    "raise_time": ("First mate: raise the time of a task parked for being out of "
                   "time, once, to at most 12 hours.",
                   dict(KEY, **TASK, hours=_p("new total hours", "number")),
                   ["key", "task", "hours"]),
    "resume": ("First mate: put a parked task back to work with the user's "
               "decision, written into the contract.",
               dict(KEY, **TASK, decision=_p("the user's decision"),
                    extra_fix_rounds=_p("extra fix rounds the user allows", "integer"),
                    extra_hours=_p("extra hours the user allows", "number")),
               ["key", "task", "decision"]),
    "close": ("First mate, on the user's word only: close a parked or open task.",
              dict(KEY, **TASK, reason=_p("the reason in a few words")),
              ["key", "task", "reason"]),
    "stop_switch": ("First mate: turn the stop switch on or off. When on, every "
                    "worker call gets STOP.",
                    dict(KEY, on=_p("true or false", "boolean")), ["key", "on"]),
    "sample": ("First mate: pick unread accepted results at random for the user.",
               dict(KEY, n=_p("how many", "integer")), ["key"]),
    "mark_read": ("First mate: record that the user read an accepted result, and "
                  "whether it had a mistake the review missed.",
                  dict(KEY, **TASK, missed=_p("true if the review missed a mistake",
                                              "boolean"), note=_p("what was found")),
                  ["key", "task", "missed"]),
    "numbers": ("First mate: the report's four numbers since the last report, in "
                "total and per agent.", dict(KEY), ["key"]),
    "mark_reported": ("First mate: start counting the numbers from now.",
                      dict(KEY), ["key"]),
}


def tool_list():
    return [{"name": n, "description": d,
             "inputSchema": {"type": "object", "properties": props,
                             "required": req}}
            for n, (d, props, req) in TOOLS.items()]


# --------------------------------------------------------------------------
# Web view for the captain
# --------------------------------------------------------------------------

CSS = """body{font-family:system-ui,sans-serif;margin:1.5rem;max-width:70rem;color:#222}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #ddd;
padding:.3rem .5rem;text-align:left;vertical-align:top}pre{white-space:pre-wrap;
background:#f6f6f6;padding:.6rem}.stop{background:#c00;color:#fff;padding:.5rem}
.hid{opacity:.45}.muted{color:#777}"""


def esc(x):
    return html.escape(str(x if x is not None else ""))


def page(title, body):
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<meta http-equiv='refresh' content='30'><title>%s</title>"
            "<style>%s</style></head><body>%s</body></html>"
            % (esc(title), CSS, body)).encode("utf-8")


def index_page(hv):
    s = hv.s
    rows = []
    for t in s["tasks"].values():
        who = ", ".join("%s %s (%s)" % (p["role"], p["agent"], p["provider"])
                        for p in t["people"])
        last = t["posts"][-1]["at"] if t["posts"] else None
        rows.append("<tr><td><a href='/task/%s'>%s</a></td><td>%s</td><td>%s</td>"
                    "<td>%s<div class='muted'>%s</div></td><td>%s</td><td>%.1f/%gh, %d/%d</td>"
                    "<td>%s</td></tr>" % (
                        esc(t["id"]), esc(t["id"]), esc(t["title"]), "group" if t["group"] else "single",
                        esc(t["status"]), esc(t.get("note")), esc(who),
                        hv.hours_used(t), t["budget"]["hours"], t["rounds_used"],
                        t["budget"]["rounds"],
                        esc(stamp(last))))
    agents = "".join("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
        esc(a["id"]), esc(a["provider"]), esc(a["model"]), esc(stamp(a["joined"])))
        for a in s["agents"].values())
    body = ("%s<h1>Hive</h1><p><b>Goal:</b> %s</p><p><b>Priorities:</b> %s</p>"
            "<h2>Tasks</h2><table><tr><th>Id</th><th>Title</th><th>Single or group</th>"
            "<th>Status</th><th>Who</th><th>Hours used, fix rounds</th><th>Last post</th>"
            "</tr>%s</table><h2>Agents</h2><table><tr><th>Id</th><th>Provider</th>"
            "<th>Model</th><th>Joined</th></tr>%s</table>") % (
        "<div class='stop'>STOP SWITCH IS ON</div>" if s["stop"] else "",
        esc(s["goal"]), esc(s["priorities"]), "".join(rows), agents)
    return page("Hive", body)


def task_page(hv, tid):
    t = hv.s["tasks"].get(tid)
    if not t:
        return None
    people = "".join("<li>%s %s: %s, %s</li>" % (
        esc(p["role"]), esc(p["agent"]), esc(p["provider"]), esc(p["model"]))
        for p in t["people"])
    reviews = "".join("<li>%s <b>%s</b> by %s (%s, %s), round %d, %s<pre>%s</pre>%s</li>" % (
        esc(r.get("id", "")), esc(r["verdict"]), esc(r["agent"]), esc(r["provider"]), esc(r["model"]),
        r["round"], esc(stamp(r["at"])), esc(r["findings"]),
        ("<pre>%s</pre>" % esc(r["checks"])) if r["checks"] else "")
        for r in t["reviews"])
    reviews += "".join("<li class='muted'>%s dropped (%s), reviewer %s</li>" % (
        esc(d["id"]), esc(d["dropped"]), esc(d["agent"]))
        for d in t.get("dropped_reviews", []))
    reads = "".join("<li>%s: %s %s</li>" % (
        esc(stamp(r["at"])), "review missed a mistake" if r["missed"] else "fine",
        esc(r["note"])) for r in t["reads"])
    posts = "".join("<tr class='%s'><td>%d</td><td>%s</td><td>%s %s</td><td>%s</td>"
                    "<td><pre>%s</pre></td></tr>" % (
                        "hid" if p["hidden"] else "", p["id"], esc(stamp(p["at"])),
                        esc(p["role"]), esc(p["by"]),
                        esc(p["kind"]) + (" (hidden)" if p["hidden"] else ""),
                        esc(p["text"])) for p in t["posts"])
    prev = ("<p>Replaces <a href='/task/%s'>%s</a></p>" % (esc(t["previous"]), esc(t["previous"]))
            if t.get("previous") else "")
    body = ("<p><a href='/'>All tasks</a></p><h1>%s: %s</h1>%s<p><b>%s</b> %s, %s task. "
            "Time used %.1f of %g hours, fix rounds %d of %d.</p><ul>%s</ul>"
            "<h2>Contract</h2><pre>%s</pre><h2>Result</h2><pre>%s</pre>"
            "<h2>Reviews</h2><ul>%s</ul><h2>Read by the user</h2><ul>%s</ul>"
            "<h2>Posts</h2><table>%s</table>") % (
        esc(t["id"]), esc(t["title"]), prev, esc(t["status"]), esc(t.get("note")),
        "group" if t["group"] else "single", hv.hours_used(t), t["budget"]["hours"],
        t["rounds_used"], t["budget"]["rounds"], people, esc(t["contract"]),
        esc(t.get("result")), reviews or "<li>none</li>", reads or "<li>none</li>",
        posts)
    return page(t["id"], body)


# --------------------------------------------------------------------------
# HTTP handler: /mcp, /api/<tool>, and the view
# --------------------------------------------------------------------------

def make_handler(hv):
    class Handler(BaseHTTPRequestHandler):
        server_version = "hive/" + VERSION

        def log_message(self, *args):
            pass

        def origin_ok(self):
            o = self.headers.get("Origin")
            if not o:
                return True
            host = urlparse(o).hostname or ""
            return host in ("127.0.0.1", "localhost", "::1")

        def send(self, code, body=b"", ctype="application/json", extra=None):
            self.send_response(code)
            if body:
                self.send_header("Content-Type", ctype + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if body:
                self.wfile.write(body)

        def send_json(self, code, obj):
            self.send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"))

        def body_json(self):
            n = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(n) if n else b""
            return json.loads(raw.decode("utf-8") or "null")

        def viewer(self):
            c = self.headers.get("Cookie") or ""
            for part in c.split(";"):
                k, _, v = part.strip().partition("=")
                if k == "hive_view" and v and digest(v) in (
                        digest(hv.view_key), digest(hv.admin_key)):
                    return True
            return False

        # ---- GET: the captain's view -------------------------------------

        def do_GET(self):
            if not self.origin_ok():
                return self.send(403)
            u = urlparse(self.path)
            if u.path == "/mcp":
                return self.send(405, extra={"Allow": "POST"})
            if u.path == "/login":
                k = (parse_qs(u.query).get("key") or [""])[0]
                if digest(k) in (digest(hv.view_key), digest(hv.admin_key)):
                    return self.send(303, extra={
                        "Location": "/",
                        "Set-Cookie": "hive_view=%s; HttpOnly; SameSite=Strict; Path=/" % k})
                return self.send(403, b"wrong key", "text/plain")
            if not self.viewer():
                return self.send(403, b"open the view link the first mate gave you",
                                 "text/plain")
            with hv.lock:
                if u.path == "/":
                    return self.send(200, index_page(hv), "text/html")
                if u.path.startswith("/task/"):
                    pg = task_page(hv, u.path[len("/task/"):])
                    if pg:
                        return self.send(200, pg, "text/html")
            return self.send(404, b"not found", "text/plain")

        # ---- POST: tools ---------------------------------------------------

        def do_POST(self):
            if not self.origin_ok():
                return self.send(403)
            u = urlparse(self.path)
            try:
                msg = self.body_json()
            except (ValueError, UnicodeDecodeError):
                return self.send_json(400, {"error": "body is not JSON"})
            if u.path.startswith("/api/"):
                return self.api(u.path[len("/api/"):], msg)
            if u.path == "/mcp":
                return self.mcp(msg)
            return self.send_json(404, {"error": "not found"})

        def api(self, name, args):
            try:
                return self.send_json(200, hv.call(name, args or {}))
            except Stop as e:
                return self.send_json(200, {"stop": True, "why": str(e)})
            except Paused as e:
                return self.send_json(200, {"pause": True, "why": str(e)})
            except Refused as e:
                return self.send_json(400, {"error": str(e)})
            except (ValueError, TypeError, KeyError) as e:
                return self.send_json(400, {"error": "bad input: %s" % e})

        def mcp(self, msg):
            batch = isinstance(msg, list)
            replies = [r for r in (self.rpc(m) for m in (msg if batch else [msg]))
                       if r is not None]
            if not replies:
                return self.send(202)
            return self.send_json(200, replies if batch else replies[0])

        def rpc(self, m):
            if not isinstance(m, dict) or m.get("jsonrpc") != "2.0":
                return {"jsonrpc": "2.0", "id": None,
                        "error": {"code": -32600, "message": "invalid request"}}
            mid, method = m.get("id"), m.get("method")
            if mid is None:          # a notification, or a client response
                return None
            params = m.get("params") or {}

            def ok(result):
                return {"jsonrpc": "2.0", "id": mid, "result": result}

            if method == "initialize":
                want = params.get("protocolVersion")
                return ok({
                    "protocolVersion": want if want in PROTOCOLS else PROTOCOLS[0],
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": {"name": "hive", "version": VERSION},
                    "instructions": (
                        "hive-mind server. Call join first with the one-time "
                        "password and your model; send the key "
                        "with every call. Post before each step. If a reply says "
                        "STOP, stop at once and do nothing more on that task.")})
            if method == "ping":
                return ok({})
            if method == "tools/list":
                return ok({"tools": tool_list()})
            if method == "tools/call":
                name = params.get("name")
                args = params.get("arguments") or {}
                try:
                    res, err = hv.call(name, args), False
                    text = json.dumps(res, ensure_ascii=False)
                except Stop as e:
                    text, err = "STOP: " + str(e), True
                except Paused as e:
                    text, err = "PAUSE: " + str(e), False
                except Refused as e:
                    text, err = "Refused: " + str(e), True
                except (ValueError, TypeError, KeyError) as e:
                    text, err = "Bad input: %s" % e, True
                return ok({"content": [{"type": "text", "text": text}],
                           "isError": err})
            return {"jsonrpc": "2.0", "id": mid,
                    "error": {"code": -32601, "message": "unknown method"}}

    return Handler


def main():
    ap = argparse.ArgumentParser(description="hive-mind server")
    ap.add_argument("--hive", required=True, help="the first mate's hive folder")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--silence-minutes", type=int, default=20,
                    help="minutes without a post before a task goes back to open, or a review is dropped")
    ap.add_argument("--default-hours", type=float, default=DEFAULT_HOURS,
                    help="time budget of a new task")
    args = ap.parse_args()
    hv = Hive(os.path.abspath(args.hive), args.port, args.silence_minutes,
              args.default_hours)
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(hv))
    srv.daemon_threads = True

    def clock():
        while True:
            time.sleep(30)
            hv.tick()

    threading.Thread(target=clock, daemon=True).start()
    base = "http://127.0.0.1:%d" % args.port
    print("hive server %s on %s" % (VERSION, base))
    print("state: %s" % hv.path)
    print("MCP endpoint: %s/mcp   HTTP: POST %s/api/<tool>" % (base, base))
    print("first mate admin key (keep it in your session only): %s" % hv.admin_key)
    print("captain view link: %s/login?key=%s" % (base, hv.view_key))
    print("keys live only in memory: after a restart every agent joins again.",
          flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
