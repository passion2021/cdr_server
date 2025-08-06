from db.cdr import CdrData
from db.conn import connect

for obj in CdrData.objects.all():
    print(obj.content.get("cdr").get("variables").get("hangup_cause"))