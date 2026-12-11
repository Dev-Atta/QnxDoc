import subprocess, os, re, html, datetime

KEY = os.path.expanduser("~/.ssh/id_ed25519").replace("\\", "/")

def run(cmd):
    r = subprocess.run(
        ["ssh", "-p", "2222", "-i", KEY, "-o", "StrictHostKeyChecking=no",
         "root@localhost", cmd],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout

def to_kb(s):
    s = s.strip()
    if s.endswith("K"): return float(s[:-1])
    if s.endswith("M"): return float(s[:-1]) * 1024
    if s.endswith("G"): return float(s[:-1]) * 1024 * 1024
    try: return float(s) / 1024
    except ValueError: return 0

def get_memory():
    rows = []
    for line in run('pidin -F "%a %N %c %d"').splitlines():
        p = line.split()
        if len(p) == 4 and p[0].isdigit():
            rows.append((p[0], p[1], to_kb(p[2]), to_kb(p[3])))
    rows.sort(key=lambda r: r[2] + r[3], reverse=True)
    return rows[:5]

def get_crashes():
    log = run('slog2info | grep dumper').splitlines()
    cores = {}
    for line in log:
        m = re.search(r"pid (\d+) core file created at (\S+)", line)
        if m: cores[m.group(1)] = m.group(2)
    crashes = []
    for line in log:
        m = re.match(r"^(\w{3} +\d+ [\d:.]+)\s+.*run fault pid (\d+) tid (\d+).* ip (0x[0-9a-f]+) (\S+)", line)
        if m:
            when, pid, tid, ip, prog = m.groups()
            crashes.append((when, prog, pid, ip, cores.get(pid, "none")))
    return crashes

def table(headers, rows):
    out = "<table><tr>" + "".join(f"<th>{h}</th>" for h in headers) + "</tr>"
    for r in rows:
        out += "<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in r) + "</tr>"
    return out + "</table>"

mem = get_memory()
crashes = get_crashes()
mem_rows = [(i + 1, n, pid, f"{c:.0f} KB", f"{d:.0f} KB") for i, (pid, n, c, d) in enumerate(mem)]

page = f"""<html><head><meta charset="utf-8"><title>QnxDoc Report</title>
<style>body{{font-family:Arial;margin:30px}}table{{border-collapse:collapse;margin-bottom:30px}}
th,td{{border:1px solid #999;padding:6px 12px;text-align:left}}th{{background:#222;color:#fff}}</style></head>
<body><h1>QnxDoc Report</h1><p>Created {datetime.datetime.now():%Y-%m-%d %H:%M:%S}</p>
<h2>Top 5 memory users</h2>{table(["#", "Program", "PID", "Code", "Data"], mem_rows)}
<h2>Crashes found ({len(crashes)})</h2>
{table(["Time", "Program", "PID", "Address", "Core file"], crashes) if crashes else "<p>No crashes found.</p>"}
</body></html>"""

with open("report.html", "w", encoding="utf-8") as f:
    f.write(page)
print("Saved report.html")
