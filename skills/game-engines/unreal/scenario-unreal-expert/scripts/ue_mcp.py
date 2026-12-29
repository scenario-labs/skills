"""
ue_mcp: a small MCP client for Epic's Unreal MCP server (system python3, stdlib only).

STATUS: run against Unreal Engine 5.9.0 (2026-12-28) and 5.8.3 (2026-10-21), macOS launcher
builds: initialize, tools/list, list_toolsets, describe, call_tool, error shapes and the catalog
snapshot. python() ran on 5.9.0 only. Everything else in this file is logic on top of those calls.

What the live server does (plugins ModelContextProtocol + AllToolsets, on by default in 5.9):
  - `tools/list` returns the meta-tools: list_toolsets, call_tool and describe_toolset on 5.8.3;
    list_toolsets, call_tool, describe_toolsets and describe_tools on 5.9.0. This client looks at
    the list, not at the version.
  - While the editor runs a slow task (its first seconds, a long compile) 5.9 refuses calls with
    "running a slow task": wait_ready() polls until a call goes through.
  - Every tool result is `{"content": [{"type": "text", "text": "<json>"}], "isError": bool}`;
    the text of a toolset tool is JSON with the value under `returnValue`.
  - Toolset names are `Module.Class` for C++ toolsets, from the class path /Script/<Module>
    (NiagaraToolsets.NiagaraToolset_System), and the Python module path for Python toolsets
    (editor_toolset.toolsets.actor.ActorTools on 5.8, EditorToolset.ActorToolset on 5.9).
    Descriptions list tools with fully qualified names; `call_tool` takes the short name.
  - The agent's own MCP client (from .mcp.json) is the normal channel. Use this module for
    scripted health checks, catalog snapshots and tests, or when no MCP client is available.

Library:
  import ue_mcp as M
  m = M.Mcp()                       # http://127.0.0.1:8000/mcp (ModelContextProtocol default)
  m.connect()
  m.toolsets()                      # [(name, description), ...]
  m.describe("EditorToolset.ActorToolset")   # dict: name, tools [{name, inputSchema}]
  M.wait_ready(m)                   # after a launch: polls until a real call succeeds
  r = m.python("unreal.SystemLibrary.get_engine_version()"); r.ok, r.value   # editor Python
  r = m.call("ToolsetRegistry.AgentSkillToolset", "ListSkills"); r.ok, r.value
  M.snapshot(m, "catalog/5.9.0")    # one JSON per toolset + index.json (sizes in tokens)
  M.diff("catalog/5.8.3", "catalog/5.9.0")   # added, removed, changed toolsets and tools
  M.reachable(m)                    # True only after a real read-only call succeeds
"""

__version__ = "0.3.0"  # 2026-12-28, Unreal Engine 5.9

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request

MCP_URL = "http://127.0.0.1:8000/mcp"
MCP_PROTOCOL = "2025-06-18"
# Toolsets that run editor Python: 5.9 ships the first one, ue_env.install_python_toolset adds the second.
ENGINE_PYTHON = "editor_toolset.toolsets.python_scripting.PythonScriptingTools"
AGENT_PYTHON = "agent.AgentPythonToolset"


class McpError(RuntimeError):
    """Transport or protocol failure (not a tool reporting isError)."""


def parse_sse(text):
    """Parse a text/event-stream body into a list of decoded JSON `data:` payloads."""
    events, data = [], []
    for line in text.splitlines() + [""]:  # a blank line ends an event
        if line.startswith("data:"):
            data.append(line[5:].removeprefix(" "))
        elif not line and data:
            try:
                events.append(json.loads("\n".join(data)))
            except ValueError:
                pass  # not JSON, so not a JSON-RPC message
            data = []
    return events


class Result(object):
    """One tool result. ok is False when the server set isError or the call failed."""

    def __init__(self, raw):
        self.raw = raw or {}
        res = self.raw.get("result", {}) if isinstance(self.raw, dict) else {}
        self.is_error = bool(res.get("isError")) or "error" in self.raw
        parts = res.get("content") or []
        self.text = "\n".join(p.get("text", "") for p in parts if isinstance(p, dict))
        if "error" in self.raw and not self.text:
            self.text = json.dumps(self.raw["error"])
        self.json = None
        try:
            self.json = json.loads(self.text)
        except ValueError:
            self.json = None  # plain-text tool output: keep it in .text

    @property
    def ok(self):
        return not self.is_error

    @property
    def value(self):
        """The `returnValue` of a toolset tool when the text is JSON, else the parsed JSON or text."""
        if isinstance(self.json, dict) and "returnValue" in self.json:
            return self.json["returnValue"]
        return self.json if self.json is not None else self.text


class Mcp(object):
    """Streamable-HTTP MCP client for one server. Not thread safe: use one per thread."""

    def __init__(self, url=MCP_URL, timeout=120.0, client="ue_mcp"):
        self.url, self.timeout, self.client = url, timeout, client
        self.session = None
        self._id = 0
        self.last_ms = 0.0
        self.server_info = None
        self._top = None  # names of tools/list, read once per connection
        self._python = None  # toolset that runs Python, "" when there is none
        self._deadline = None  # set by wait_ready: no request outlasts it

    def _post(self, msg, retry=True):
        headers = {"Content-Type": "application/json",
                   "Accept": "application/json, text/event-stream",
                   "MCP-Protocol-Version": MCP_PROTOCOL}
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        req = urllib.request.Request(self.url, data=json.dumps(msg).encode("utf-8"),
                                     headers=headers, method="POST")
        started = time.time()
        limit = self.timeout if self._deadline is None else min(self.timeout, self._deadline - started)
        if limit <= 0:  # urlopen would read 0 as "do not wait" and refuse a negative number
            raise McpError("no time left before the deadline")
        try:
            with urllib.request.urlopen(req, timeout=limit) as resp:
                sid = resp.headers.get("Mcp-Session-Id")
                if sid:
                    self.session = sid
                ctype = resp.headers.get("Content-Type", "")
                body = resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:  # before URLError, its base class
            try:
                detail = exc.read().decode("utf-8", "replace")
            except OSError:
                detail = ""
            if exc.code == 404 and self.session and retry:
                # The server dropped the session (an editor restart does): the MCP spec says
                # start a new one with initialize. A call_tool request is not sent again: another
                # project's editor may answer on this port now.
                self.connect()
                if (msg.get("params") or {}).get("name") == "call_tool":
                    raise McpError("the editor on %s changed or restarted: the call was not run. Connected "
                                   "again; check that it has your project open, then repeat the call" % self.url)
                return self._post(msg, retry=False)
            raise McpError("HTTP %d from %s: %s" % (exc.code, self.url, detail[:300] or exc.reason))
        except (urllib.error.URLError, OSError) as exc:
            raise McpError("cannot reach %s: %s (is the editor running with the MCP server "
                           "started? ModelContextProtocol.StartServer)" % (self.url, exc))
        self.last_ms = (time.time() - started) * 1000.0
        if "id" not in msg:
            return None
        if "text/event-stream" in ctype:
            for ev in parse_sse(body):
                if isinstance(ev, dict) and ev.get("id") == msg["id"]:
                    return ev
            raise McpError("no response for id %s in the event stream" % msg["id"])
        if not body.strip():
            return None
        try:
            return json.loads(body)
        except ValueError:
            raise McpError("not JSON from %s: %s" % (self.url, body[:300]))

    def rpc(self, method, params=None, busy_wait=0.0):
        """One JSON-RPC request. A request 5.9 refuses with HTTP 400 slowTaskInProgress had no
        effect: it is sent again for up to `busy_wait` seconds. The first request connects."""
        if self.server_info is None and method != "initialize":
            self.connect()
        end = time.time() + busy_wait
        while True:
            self._id += 1
            msg = {"jsonrpc": "2.0", "id": self._id, "method": method}
            if params is not None:
                msg["params"] = params
            try:
                resp = self._post(msg)
                break
            except McpError as exc:
                if "slowTaskInProgress" not in str(exc) or time.time() >= end:
                    raise
            time.sleep(0.5)
        if resp is None:
            raise McpError("empty response to %s" % method)
        return resp

    def connect(self):
        self.session = None  # initialize never carries a session id
        self._top = self._python = None
        resp = self.rpc("initialize", {"protocolVersion": MCP_PROTOCOL, "capabilities": {},
                                       "clientInfo": {"name": self.client, "version": __version__}})
        if "error" in resp:
            raise McpError("initialize failed: %s" % resp["error"])
        self.server_info = resp.get("result", {})
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"}, retry=False)
        return self.server_info

    def top_level_tools(self):
        """Names of `tools/list`: the meta-tools when tool search is on (the default). 5.8 has
        three (describe_toolset), 5.9 four (describe_toolsets and describe_tools)."""
        resp = self.rpc("tools/list", busy_wait=60.0)
        self._top = [t["name"] for t in resp.get("result", {}).get("tools", [])]
        return list(self._top)

    def has_top(self, name):
        return name in (self._top if self._top is not None else self.top_level_tools())

    def call_top(self, name, arguments=None, busy_wait=60.0):
        """Call one meta-tool.

        5.9 refuses calls during a slow task (loading, compiling), with "Not run" or with HTTP 400
        and the reason slowTaskInProgress. Only these answers are retried, for up to `busy_wait`
        seconds: the call had no effect."""
        end = time.time() + busy_wait
        while True:
            left = max(0.0, end - time.time())
            res = Result(self.rpc("tools/call", {"name": name, "arguments": arguments or {}}, left))
            busy = not res.ok and res.text.startswith("Not run:") and "slow task" in res.text
            if not busy or time.time() >= end:
                return res
            time.sleep(0.5)

    def toolsets(self):
        """[(name, description)] from list_toolsets. Names are `Module.Class` or a module path.
        A toolset with no description is listed as `- Name` and comes back with ""."""
        res = self.call_top("list_toolsets")
        if not res.ok:
            raise McpError("list_toolsets failed: %s" % res.text[:200])
        out = []
        for m in re.finditer(r"^- (\w+\.[\w.]+)(?::|[ \t]*$)(.*?)(?=^- \w+\.[\w.]+(?::|[ \t]*$)|\Z)",
                             res.text, re.M | re.S):
            out.append((m.group(1), m.group(2).strip()))
        return out

    def describe(self, toolset, schemas=True):
        """Parsed description of one toolset, with a `tools` list. Picks the meta-tool this server
        has: 5.9's describe_toolsets, else 5.8's describe_toolset (always with schemas)."""
        if self.has_top("describe_toolsets"):
            res = self.call_top("describe_toolsets", {"toolset_names": [toolset], "include_schemas": schemas})
            got = res.json if isinstance(res.json, dict) else {}
            if not res.ok or toolset not in got.get("toolsets", {}):
                why = got.get("errors", {}).get(toolset) or res.text
                raise McpError("describe_toolsets(%s) failed: %s" % (toolset, why[:200]))
            return got["toolsets"][toolset]
        res = self.call_top("describe_toolset", {"toolset_name": toolset})
        if not res.ok or not isinstance(res.json, dict):
            raise McpError("describe_toolset(%s) failed: %s" % (toolset, res.text[:200]))
        return res.json

    def call(self, toolset, tool, arguments=None, busy_wait=60.0):
        """Call one toolset tool by its SHORT name. Check `.ok` before using `.value`."""
        return self.call_top("call_tool", {"toolset_name": toolset, "tool_name": tool,
                                           "arguments": arguments or {}}, busy_wait)

    def python(self, code):
        """Run Python inside the editor through whichever toolset this server has.

        5.9's execute_python returns the value of the last expression, allows top-level `await` and
        gives scripts `call_tool(name, **arguments)`; it starts from a fresh namespace each time.
        The project-local run_python (5.8) returns printed text and `result=`, and keeps variables."""
        if self._python is None:
            names = [n for n, _ in self.toolsets()]
            self._python = next((n for n in (ENGINE_PYTHON, AGENT_PYTHON) if n in names), "")
        if self._python == ENGINE_PYTHON:
            return self.call(ENGINE_PYTHON, "execute_python", {"script": {"content": code, "language": "Python"}})
        if self._python == AGENT_PYTHON:
            return self.call(AGENT_PYTHON, "run_python", {"code": code})
        raise McpError("no toolset runs Python here: 5.9 has one in AllToolsets; on 5.8 use "
                       "ue_env.install_python_toolset(project) or ue_remote.PythonRemote")


def reachable(m):
    """True only when a read-only call succeeds now. A proxy session or a cached catalog does
    not prove the editor is up; this does."""
    try:
        return m.call_top("list_toolsets", busy_wait=0).ok
    except McpError:
        return False


def wait_ready(m, timeout=180.0, every=2.0, handle=None):
    """Poll until a read-only call succeeds (connects first when needed). Returns the seconds
    waited; raises McpError after `timeout`. Use it after a launch: the port answers before the
    editor accepts calls. Pass ue_run.launch_editor's handle to fail at once when the editor exits."""
    started, why = time.time(), "no answer"
    proc = (handle or {}).get("process")
    own_timeout = m.timeout
    while True:
        if proc is not None and proc.poll() is not None:
            raise McpError("the editor exited with code %s before the server answered; read %s"
                           % (proc.returncode, (handle or {}).get("log_path") or "its log"))
        try:  # a server that accepts and never answers must not hold one request past the deadline
            m.timeout = min(own_timeout, 30.0)
            m._deadline = started + timeout  # connect() sends two requests: each gets only the time left
            if m.session is None:
                m.connect()
            res = m.call_top("list_toolsets", busy_wait=0)
            if res.ok:
                return round(time.time() - started, 1)
            why = res.text[:200]
        except McpError as exc:
            if why == "no answer" or time.time() < started + timeout:  # keep the reason, not "no time left"
                why = str(exc)[:200]
        finally:
            m.timeout = own_timeout
            m._deadline = None
        left = started + timeout - time.time()
        if left <= 0:
            raise McpError("editor not ready after %.0f s: %s" % (timeout, why))
        time.sleep(min(every, left))


def _tokens(nbytes):
    return int(nbytes / 4)  # rough: four bytes per token for JSON schemas


def snapshot(m, outdir):
    """Write one description JSON per toolset plus index.json. Returns the index.

    The index lists, per toolset, its tools and the payload size in tokens (estimate), so
    a skill can warn before describing a very large toolset. Re-run after enabling plugins."""
    os.makedirs(outdir, exist_ok=True)
    index = {"engine_note": "run on the editor that served it; compare with diff()",
             "taken": time.strftime("%Y-%m-%d %H:%M:%S"), "toolsets": {}}
    for name, desc in m.toolsets():
        try:
            d = m.describe(name)
        except McpError as exc:
            index["toolsets"][name] = {"error": str(exc)[:200]}
            continue
        blob = json.dumps(d, indent=1, sort_keys=True)
        with open(os.path.join(outdir, name + ".json"), "w", encoding="utf-8") as fh:
            fh.write(blob)
        tools = d.get("tools", [])
        index["toolsets"][name] = {
            "description": desc.split("\n")[0][:160], "tools": len(tools),
            "tool_names": sorted(t.get("name", "").split(".")[-1] for t in tools),
            "payload_tokens": _tokens(len(blob)),
            "sha": hashlib.sha1(blob.encode("utf-8")).hexdigest()[:12]}
    with open(os.path.join(outdir, "index.json"), "w", encoding="utf-8") as fh:
        json.dump(index, fh, indent=1, sort_keys=True)
    return index


def diff(old_dir, new_dir):
    """Compare two snapshots: {added, removed, changed: {toolset: {added, removed}}, not_compared:
    {toolset: error}}. A toolset whose description failed in either snapshot is not compared."""
    def load(d):
        with open(os.path.join(d, "index.json"), encoding="utf-8") as fh:
            return json.load(fh)["toolsets"]
    a, b = load(old_dir), load(new_dir)
    out = {"added": sorted(set(b) - set(a)), "removed": sorted(set(a) - set(b)), "changed": {}, "not_compared": {}}
    for name in sorted(set(a) & set(b)):
        error = a[name].get("error") or b[name].get("error")
        if error:
            out["not_compared"][name] = error
            continue
        if a[name].get("sha") != b[name].get("sha"):
            ta, tb = set(a[name].get("tool_names", [])), set(b[name].get("tool_names", []))
            out["changed"][name] = {"added": sorted(tb - ta), "removed": sorted(ta - tb)}
    return out


def big_toolsets(index, over_tokens=4000):
    """[(name, tokens)] of toolsets whose describe payload is large; describe these only when
    the task needs them: on 5.9 read names first (schemas=False), then `describe_tools` for one tool."""
    rows = [(n, v.get("payload_tokens", 0)) for n, v in index["toolsets"].items()]
    return sorted([r for r in rows if r[1] >= over_tokens], key=lambda r: -r[1])
