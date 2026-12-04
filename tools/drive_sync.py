#!/usr/bin/env python3
"""Synchroniseer de MC-vragen uit Google Drive-map 'Cursus_aanbestedingsrecht/MC'
naar de lokale map mc/.

Authenticatie (een van beide environment variables):
  GOOGLE_DRIVE_TOKEN   OAuth2 access token met drive.readonly scope
                       (Authorization: Bearer ...)
  GOOGLE_DRIVE_API_KEY API key (alleen voor publiek gedeelde bestanden)

Zonder credentials valt het script terug op de lokale mc/ (cache) en meldt dat.

Gebruik:
    python3 tools/drive_sync.py
"""
import io, json, os, sys, urllib.request, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MC_DIR = os.path.join(ROOT, "mc")
API = "https://www.googleapis.com/drive/v3/files"


def _headers():
    token = os.environ.get("GOOGLE_DRIVE_TOKEN")
    if token:
        return {"Authorization": f"Bearer {token}"}
    key = os.environ.get("GOOGLE_DRIVE_API_KEY")
    if key:
        return {"X-Api-Key": key}
    return None


def _get(url, headers):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def _download(url, headers):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def find_folder_id(headers, name, parent_id=None):
    q = f"name = '{name}' and mimeType = 'application/vnd.google-apps.folder' and trashed = false"
    if parent_id:
        q += f" and '{parent_id}' in parents"
    url = f"{API}?q={urllib.parse.quote(q)}&fields=files(id,name)&pageSize=10"
    data = _get(url, headers)
    files = data.get("files", [])
    return files[0]["id"] if files else None


def list_json_files(headers, folder_id):
    q = f"'{folder_id}' in parents and name contains '.json' and trashed = false"
    url = f"{API}?q={urllib.parse.quote(q)}&fields=files(id,name,mimeType)&pageSize=100"
    return _get(url, headers).get("files", [])


def sync():
    os.makedirs(MC_DIR, exist_ok=True)
    headers = _headers()
    if not headers:
        print("Geen Google-credentials (GOOGLE_DRIVE_TOKEN/GOOGLE_DRIVE_API_KEY) gevonden; "
              f"gebruik lokale cache in {MC_DIR}.")
        return 0
    cursus_id = find_folder_id(headers, "Cursus_aanbestedingsrecht")
    if not cursus_id:
        print("Map 'Cursus_aanbestedingsrecht' niet gevonden in Drive.")
        return 1
    mc_id = find_folder_id(headers, "MC", cursus_id)
    if not mc_id:
        print("Submap 'MC' niet gevonden onder Cursus_aanbestedingsrecht.")
        return 1
    files = list_json_files(headers, mc_id)
    if not files:
        print("Geen .json-bestanden in MC-map.")
        return 0
    n = 0
    for f in files:
        content = _download(f"{API}/{f['id']}?alt=media", headers)
        json.loads(content.decode("utf-8"))  # valideer JSON
        with open(os.path.join(MC_DIR, f["name"]), "wb") as out:
            out.write(content)
        n += 1
        print(f"  gesynchroniseerd: {f['name']}")
    print(f"Klaar: {n} bestand(en) naar {MC_DIR} gekopieerd.")
    return 0


if __name__ == "__main__":
    sys.exit(sync())
