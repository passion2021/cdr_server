from db.cdr import CdrData  # 按你的模块结构引入
from db.conn import connect

# 执行批量更新
updated = CdrData.objects.update(set__cus_hangup_cause_reason="正常结束")

print(f"更新完成，共更新了 {updated} 条记录。")