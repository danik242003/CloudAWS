import boto3, hashlib, json, os, sys, uuid
from botocore.config import Config

path = sys.argv[1]
seconds = int(sys.argv[2]) if len(sys.argv) > 2 else 600
sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
key = "incoming/" + uuid.uuid4().hex + ".csv"

s3 = boto3.client("s3", config=Config(signature_version="s3v4"))
ticket = s3.generate_presigned_post(
    os.environ["BUCKET"], key,
    Fields={"x-amz-meta-sha256": sha},
    Conditions=[{"x-amz-meta-sha256": sha},
                ["content-length-range", 1, 1000000]],
    ExpiresIn=seconds)

with open("ticket.json", "w") as f:
    json.dump(ticket, f)
print("link for", key, "valid", seconds, "seconds")
