import json, re, sys
import requests

ticket = json.load(open("ticket.json"))
with open(sys.argv[1], "rb") as f:
    r = requests.post(ticket["url"], data=ticket["fields"],
                      files={"file": f}, timeout=60)

if r.ok:
    print("UPLOADED", ticket["fields"]["key"])
else:
    print("REFUSED BY S3", r.status_code)
    print(re.findall("<(?:Code|Message)>(.*?)</", r.text))
