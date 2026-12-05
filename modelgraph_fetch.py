#!/usr/bin/env python3
"""
Download the ModelGraph raw dataset and export a compact repo list.

Usage:
    python3 modelgraph_fetch.py                    # find links on the dataset page, download, export
    python3 modelgraph_fetch.py --list             # only list the links found on the page
    python3 modelgraph_fetch.py --url <direct-url> # download a specific file
    python3 modelgraph_fetch.py --db <file.db>     # skip download, export from a local SQLite file

Outputs (in --out, default ./modelgraph):
    schema.txt                 all tables and columns of the database
    modelgraph_projects.csv    one row per project (+ full_name if repo_info exists)
    modelgraph_repo_ext.csv    distinct (project, file extension) pairs
Only the Python standard library is used.
"""
import argparse, csv, gzip, os, re, shutil, sqlite3, sys, tarfile, urllib.parse, urllib.request, zipfile

PAGE = "https://models-lab.inf.um.es/files/modelgraph-dataset/"
DATA_EXT = (".db", ".sqlite", ".sqlite3", ".zip", ".gz", ".tgz", ".tar", ".7z", ".xz", ".bz2")
UA = {"User-Agent": "Mozilla/5.0 (research data download)"}


def find_links(page):
    html = urllib.request.urlopen(urllib.request.Request(page, headers=UA), timeout=60).read().decode("utf-8", "replace")
    hrefs = re.findall(r'href=["\']([^"\']+)["\']', html, flags=re.I)
    links = []
    for h in hrefs:
        u = urllib.parse.urljoin(page, h)
        if urllib.parse.urlparse(u).path.lower().endswith(DATA_EXT) and u not in links:
            links.append(u)
    return links


def download(url, out_dir):
    name = os.path.basename(urllib.parse.urlparse(url).path) or "download.bin"
    dest = os.path.join(out_dir, name)
    if os.path.exists(dest):
        print(f"[skip] {dest} already exists")
        return dest
    print(f"[get ] {url}")
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, open(dest + ".part", "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
            pct = f" {100 * done / total:5.1f}%" if total else ""
            print(f"\r       {done / 1e6:8.1f} MB{pct}", end="", flush=True)
    print()
    os.replace(dest + ".part", dest)
    return dest


def unpack(path, out_dir):
    """Return list of files after unpacking archives (or the file itself)."""
    low = path.lower()
    if low.endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            z.extractall(out_dir)
            return [os.path.join(out_dir, n) for n in z.namelist()]
    if low.endswith((".tar.gz", ".tgz", ".tar", ".tar.xz", ".tar.bz2")):
        with tarfile.open(path) as t:
            t.extractall(out_dir, filter="data") if sys.version_info >= (3, 12) else t.extractall(out_dir)
            return [os.path.join(out_dir, n) for n in t.getnames()]
    if low.endswith(".gz"):
        dest = path[:-3]
        with gzip.open(path, "rb") as src, open(dest, "wb") as dst:
            shutil.copyfileobj(src, dst)
        return [dest]
    if low.endswith(".7z"):
        print(f"[warn] {path} is a .7z archive; extract it manually, then rerun with --db <file>")
        return []
    return [path]


def is_sqlite(path):
    try:
        with open(path, "rb") as f:
            return f.read(16) == b"SQLite format 3\x00"
    except (OSError, IsADirectoryError):
        return False


def export(db, out_dir):
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    cols = {t: [c[1] for c in con.execute(f'PRAGMA table_info("{t}")')] for t in tables}

    with open(os.path.join(out_dir, "schema.txt"), "w", encoding="utf-8") as f:
        f.write(f"database: {db}\n")
        for t in tables:
            n = con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
            f.write(f"\n{t} ({n} rows)\n  " + "\n  ".join(cols[t]) + "\n")
    print(f"[ok  ] schema.txt ({len(tables)} tables)")

    if "projects" not in cols:
        print("[warn] no 'projects' table here; this is probably not the raw dataset. Send me schema.txt.")
        return

    pkey = "project_path" if "project_path" in cols["projects"] else cols["projects"][0]
    if "repo_info" in cols and "full_name" in cols["repo_info"]:
        q = f'SELECT p."{pkey}", r.full_name FROM projects p LEFT JOIN repo_info r ON r.id = p."{pkey}"'
        header = ["project_path", "full_name"]
    else:
        q = f'SELECT "{pkey}" FROM projects'
        header = ["project_path"]
    rows = con.execute(q).fetchall()
    with open(os.path.join(out_dir, "modelgraph_projects.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"[ok  ] modelgraph_projects.csv ({len(rows)} projects)")

    ftab = "files" if "files" in cols else next((t for t in tables if "extension" in cols[t]), None)
    if not ftab or "extension" not in cols[ftab]:
        print("[warn] no table with an 'extension' column found; send me schema.txt.")
        return
    pcol = next((c for c in cols[ftab] if c == "project_path"), None) or next((c for c in cols[ftab] if "project" in c.lower()), None)
    if not pcol:
        print(f"[warn] cannot find the project column in '{ftab}'; send me schema.txt.")
        return
    extra = ', "type"' if "type" in cols[ftab] else ""
    rows = con.execute(f'SELECT DISTINCT "{pcol}", extension{extra} FROM "{ftab}"').fetchall()
    with open(os.path.join(out_dir, "modelgraph_repo_ext.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["project_path", "extension"] + (["type"] if extra else []))
        w.writerows(rows)
    print(f"[ok  ] modelgraph_repo_ext.csv ({len(rows)} rows, from table '{ftab}', column '{pcol}')")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="modelgraph")
    ap.add_argument("--url", help="direct download URL")
    ap.add_argument("--db", help="local SQLite file, skip download")
    ap.add_argument("--list", action="store_true", help="only list links on the dataset page")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    if a.db:
        dbs = [a.db]
    else:
        urls = [a.url] if a.url else find_links(PAGE)
        if not urls:
            print("[warn] no dataset links found on the page. Open it in a browser, copy the link of the raw dataset, "
                  "and rerun with --url <link>.")
            return
        print("Links found:\n  " + "\n  ".join(urls))
        if a.list:
            return
        files = []
        for u in urls:
            files += unpack(download(u, a.out), a.out)
        dbs = [f for f in files if is_sqlite(f)]
        if not dbs:
            print("[warn] no SQLite database found after download. Check the files in", a.out)
            return

    for db in dbs:
        sub = a.out if len(dbs) == 1 else os.path.join(a.out, os.path.splitext(os.path.basename(db))[0] + "_export")
        os.makedirs(sub, exist_ok=True)
        print(f"\n== {db}")
        export(db, sub)
    print("\nDone. Please upload modelgraph_projects.csv, modelgraph_repo_ext.csv and schema.txt.")


if __name__ == "__main__":
    main()
