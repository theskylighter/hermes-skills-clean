#!/usr/bin/env python3
"""Minimal CDP controller for the running Ungoogled Chromium."""
import json
import time
import urllib.request
import websocket

CDP_PORT = 9222
msg_id = 0

def get_ws_url():
    with urllib.request.urlopen(f"http://localhost:{CDP_PORT}/json/version") as r:
        return json.loads(r.read())["webSocketDebuggerUrl"]

def get_targets():
    with urllib.request.urlopen(f"http://localhost:{CDP_PORT}/json") as r:
        return json.loads(r.read())

def find_or_create_tab(url="about:blank"):
    targets = get_targets()
    page_targets = [t for t in targets if t["type"] == "page"]
    if page_targets:
        return page_targets[0]["webSocketDebuggerUrl"]
    with urllib.request.urlopen(f"http://localhost:{CDP_PORT}/json/new?{url}") as r:
        return json.loads(r.read())["webSocketDebuggerUrl"]

def send_cdp(ws, method, params=None):
    global msg_id
    msg_id += 1
    msg = {"id": msg_id, "method": method, "params": params or {}}
    ws.send(json.dumps(msg))
    while True:
        raw = ws.recv()
        data = json.loads(raw)
        if data.get("id") == msg_id:
            return data

def navigate_and_get_content(url):
    ws_url = find_or_create_tab()
    ws = websocket.create_connection(ws_url, timeout=15)
    try:
        send_cdp(ws, "Page.enable")
        result = send_cdp(ws, "Page.navigate", {"url": url})
        time.sleep(3)
        info = send_cdp(ws, "Runtime.evaluate", {
            "expression": "JSON.stringify({title: document.title, url: location.href, bodyLen: document.body?.innerText?.length || 0})",
            "returnByValue": True
        })
        page_info = json.loads(info["result"]["result"]["value"])
        return page_info
    finally:
        ws.close()

def click_element(selector):
    ws_url = find_or_create_tab()
    ws = websocket.create_connection(ws_url, timeout=15)
    try:
        result = send_cdp(ws, "Runtime.evaluate", {
            "expression": f"document.querySelector('{selector}')?.click(); 'clicked'",
            "returnByValue": True
        })
        return result["result"]["result"]["value"]
    finally:
        ws.close()

def type_text(selector, text):
    ws_url = find_or_create_tab()
    ws = websocket.create_connection(ws_url, timeout=15)
    try:
        result = send_cdp(ws, "Runtime.evaluate", {
            "expression": f"""
                const el = document.querySelector('{selector}');
                if (el) {{ el.focus(); el.value = '{text}'; el.dispatchEvent(new Event('input', {{bubbles: true}})); 'typed' }}
                else 'not found'
            """,
            "returnByValue": True
        })
        return result["result"]["result"]["value"]
    finally:
        ws.close()

def get_page_text(max_chars=3000):
    ws_url = find_or_create_tab()
    ws = websocket.create_connection(ws_url, timeout=15)
    try:
        result = send_cdp(ws, "Runtime.evaluate", {
            "expression": "document.body?.innerText?.substring(0, " + str(max_chars) + ") || ''",
            "returnByValue": True
        })
        return result["result"]["result"]["value"]
    finally:
        ws.close()

def list_tabs():
    targets = get_targets()
    return [{"title": t["title"], "url": t["url"], "id": t["id"]} for t in targets if t["type"] == "page"]

def new_tab(url):
    with urllib.request.urlopen(f"http://localhost:{CDP_PORT}/json/new?{url}") as r:
        data = json.loads(r.read())
        return {"title": data.get("title", ""), "url": data.get("url", ""), "id": data["id"]}

def close_tab(target_id):
    with urllib.request.urlopen(f"http://localhost:{CDP_PORT}/json/close/{target_id}") as r:
        return r.read().decode()

if __name__ == "__main__":
    print("Available tabs:", json.dumps(list_tabs(), indent=2))
