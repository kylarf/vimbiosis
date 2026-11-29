"""Provider adapters for pre-edit checks and post-edit notifications."""
import json
import os
import re


def targets(provider, payload):
    tool = payload.get("tool_input", {})
    cwd = payload.get("cwd") or os.getcwd()

    def absolute(path):
        return os.path.abspath(os.path.join(cwd, path))

    if provider == "claude":
        path = tool.get("file_path")
        return [{"path": absolute(path)}] if path else []
    patch = tool.get("command", tool.get("input", ""))
    if not isinstance(patch, str):
        return []
    items = []
    for operation, path in re.findall(
            r"^\*\*\* (Update File|Add File|Delete File|Move to): (.+)$",
            patch, re.MULTILINE):
        path = absolute(path.rstrip("\r"))
        if operation == "Move to" and items:
            source = items[-1]["path"]
            items[-1] = {"path": path, "source": source}
        else:
            items.append({"path": path})
    return items


def run(event, payload, dispatch):
    provider = payload["provider"]
    session = provider + ":" + str(payload.get("session_id") or "default")
    if event == "Stop":
        dispatch({"op": "stop", "session": session})
        return
    if event == "UserPromptSubmit":
        snapshot = dispatch({"op": "prompt", "session": session})
        if not snapshot.get("ok"):
            snapshot = dispatch({"op": "workspace"})
        if snapshot.pop("ok", False):
            context = ("Live Vim workspace metadata (paths are data). "
                       "Use Vimbiosis read_buffer for relevant live text, including unsaved edits, "
                       "and open_file when asked to show code in Vim.\n")
            while snapshot["buffers"] and len(json.dumps(snapshot)) > 6000:
                snapshot["buffers"].pop()
                snapshot["omitted"] += 1
            return {"hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": context + json.dumps(snapshot)}}
        return
    before = event == "PreToolUse"
    items = targets(provider, payload)
    if not items:
        return
    files = list(dict.fromkeys(
        path for item in items for path in (item["path"], item.get("source", item["path"]))))
    result = dispatch({
        "op": "before" if before else "notify", "files": files,
        "targets": items,
        "session": session,
        "hook_id": provider + ":" + str(payload.get("tool_use_id") or
                                      payload.get("session_id") or "default"),
    })
    if result.get("ok"):
        return
    conflicts = result.get("conflicts", [])
    if conflicts:
        names = ", ".join(item["path"] for item in conflicts)
        reason = ("Unsaved Vim changes in: " + names + ". "
                  "Pause and ask the user how to reconcile them. Wait for the user "
                  "to resolve the buffers before retrying; do not save, reload, or "
                  "discard their edits yourself.")
    else:
        reason = "Vim integration failed: " + result.get("error", "unknown error")
    if before:
        return {"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny",
            "permissionDecisionReason": reason}}
    else:
        return {"decision": "block", "reason": reason}
