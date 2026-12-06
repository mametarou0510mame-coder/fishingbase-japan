# Google Search Console の検索の数字（表示回数・クリック・検索語）を集めて data/seo/gsc.json に保存する（分析用）
# 鍵：GitHub Secrets の GSC_SA_JSON（Google Cloud のサービスアカウントの JSON 鍵。Search Console でそのメールを
#     サイトのユーザー（権限「制限付き」でよい）に追加しておく）。鍵が無いあいだは何もせず終わる。
# 手順は docs/setup/search-console.md
import base64, json, os, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
from datetime import date, timedelta

SITE = os.environ.get("GSC_SITE") or "https://tsuredoki-kansai.mametarou0510mame.workers.dev/"
OUT = "data/seo/gsc.json"
raw = (os.environ.get("GSC_SA_JSON") or "").strip()
if not raw:
    print("::notice::GSC_SA_JSON が未設定のため、Search Console の数字は取りません（docs/setup/search-console.md）")
    sys.exit(0)
sa = json.loads(raw)


def b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def call(url, body=None, headers=None):
    data = None
    if body is not None:
        if (headers or {}).get("Content-Type") == "application/json":
            data = json.dumps(body).encode()
        else:
            data = urllib.parse.urlencode(body).encode()
    req = urllib.request.Request(url, data=data, headers=headers or {}, method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code} {e.read().decode(errors='replace')[:400]}") from None


def access_token():
    now = int(time.time())
    head = b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    claim = b64(json.dumps({"iss": sa["client_email"], "scope": "https://www.googleapis.com/auth/webmasters.readonly",
                            "aud": "https://oauth2.googleapis.com/token", "iat": now, "exp": now + 3000}).encode())
    with tempfile.NamedTemporaryFile("w", suffix=".pem", delete=False) as f:
        f.write(sa["private_key"])
        key = f.name
    try:
        sig = subprocess.run(["openssl", "dgst", "-sha256", "-sign", key], input=f"{head}.{claim}".encode(), capture_output=True, check=True).stdout
    finally:
        os.unlink(key)
    return call("https://oauth2.googleapis.com/token", {"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": f"{head}.{claim}.{b64(sig)}"})["access_token"]


H = {"Authorization": f"Bearer {access_token()}", "Content-Type": "application/json"}
API = f"https://www.googleapis.com/webmasters/v3/sites/{urllib.parse.quote(SITE, safe='')}/searchAnalytics/query"


def query(d0, d1, dims, limit=500, page_contains=None):
    body = {"startDate": d0.isoformat(), "endDate": d1.isoformat(), "dimensions": dims, "rowLimit": limit}
    if page_contains:
        body["dimensionFilterGroups"] = [{"filters": [{"dimension": "page", "operator": "contains", "expression": page_contains}]}]
    try:
        rows = call(API, body, H).get("rows") or []
    except Exception as e:
        print(f"::warning::{'+'.join(dims) or 'total'}: {str(e)[:300]}")
        return None
    return [{**{d: r["keys"][i] for i, d in enumerate(dims)}, "clicks": int(r["clicks"]), "impressions": int(r["impressions"]),
             "ctr": round(r["ctr"] * 100, 2), "position": round(r["position"], 1)} for r in rows]


# Search Console の数字は2〜3日おくれて出るので、3日前までの28日間と、その前の28日間をくらべる
end = date.today() - timedelta(days=3)
start = end - timedelta(days=27)
p_end = start - timedelta(days=1)
p_start = p_end - timedelta(days=27)
total = query(start, end, [])
if total is None:
    print("::error::Search Console から数字が取れませんでした。サービスアカウントのメールが Search Console のユーザーに入っているか、Search Console API が有効かを確かめてください")
    sys.exit(1)
out = {
    "date": date.today().isoformat(),
    "site": SITE,
    "range": {"start": start.isoformat(), "end": end.isoformat()},
    "prev_range": {"start": p_start.isoformat(), "end": p_end.isoformat()},
    "total": (total or [{}])[0] if total else {},
    "prev_total": (query(p_start, p_end, []) or [{}])[0],
    "daily": query(start, end, ["date"], 100),
    "queries": query(start, end, ["query"], 500),
    "pages": query(start, end, ["page"], 500),
    "prev_pages": query(p_start, p_end, ["page"], 500),
    # コラム（/column/）だけ：記事ごと、記事×検索語
    "column_total": (query(start, end, [], page_contains="/column/") or [{}])[0],
    "column_pages": query(start, end, ["page"], 500, "/column/"),
    "column_queries": query(start, end, ["page", "query"], 1000, "/column/"),
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
t, c = out["total"], out["column_total"]
print(f"::notice::{start}〜{end} 全体：表示 {t.get('impressions', 0)}・クリック {t.get('clicks', 0)}／コラム：表示 {c.get('impressions', 0)}・クリック {c.get('clicks', 0)}")
