import boto3, csv, hashlib, io, json, os, time
from datetime import datetime, timezone

s3 = boto3.client("s3")
BUCKET = os.environ["BUCKET"]
MAX_SIZE = 1000000
HEADER = ["sample", "patient", "test", "result", "unit"]

def find_problem(body, signed_sha):
    if hashlib.sha256(body).hexdigest() != signed_sha:
        return "PROCESS", "not the file the link was signed for"
    if b"\x00" in body or body[:2] in (b"MZ", b"PK", b"#!"):
        return "DATA", "program or archive, not a CSV"
    try:
        rows = list(csv.reader(io.StringIO(body.decode())))
    except Exception:
        return "DATA", "cannot be read as CSV text"
    if len(rows) < 2 or rows[0] != HEADER:
        return "DATA", "wrong header or no results"
    for row in rows[1:]:
        if len(row) != 5 or not row[3].replace(".", "", 1).isdigit():
            return "DATA", "invalid result line"
    return None

def alert(kind, reason, key, target):
    now = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    name = "alerts/" + now + "-" + kind + "-" + key[9:15] + ".json"
    text = {"to": "Information Security", "type": kind,
            "reason": reason, "file": key, "moved_to": target}
    s3.put_object(Bucket=BUCKET, Key=name,
                  Body=json.dumps(text, indent=2).encode())

def handle(key, size):
    obj = s3.get_object(Bucket=BUCKET, Key=key)
    if size > MAX_SIZE:
        problem = "DATA", "file is too big"
    else:
        sha = obj["Metadata"].get("sha256")
        problem = find_problem(obj["Body"].read(), sha)

    zone = "quarantine/" if problem else "ready/"
    target = zone + key.split("/", 1)[1]
    s3.copy_object(Bucket=BUCKET, Key=target,
                   CopySource={"Bucket": BUCKET, "Key": key},
                   CopySourceIfMatch=obj["ETag"])
    if problem:
        alert(problem[0], problem[1], key, target)
    s3.delete_object(Bucket=BUCKET, Key=key)
    print("SUSPICIOUS" if problem else "OK", target, problem or "")

print("validator is running")
while True:
    try:
        found = s3.list_objects_v2(Bucket=BUCKET, Prefix="incoming/")
        for item in found.get("Contents", []):
            handle(item["Key"], item["Size"])
    except Exception as error:
        print("will try again:", error)
    time.sleep(5)
