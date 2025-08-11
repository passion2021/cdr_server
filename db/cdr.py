from mongoengine import Document, StringField, DateTimeField, IntField, DictField, ListField


class CdrData(Document):
    # 原始完整话单
    content = DictField()
    # 结构化字段
    caller = StringField()
    callee = StringField()
    status = StringField()
    start_time = DateTimeField()
    end_time = DateTimeField()
    duration = IntField()  # 单位：秒
    recording = StringField()  # 录音文件路径
    province = StringField()  # 省
    city = StringField()  # 市
    location = StringField()  # 省-市
    phone_type = StringField()  # 运营商
    complaint_type = StringField()  # 投诉类型
    call_direction = StringField()  # 呼叫方向
    express_company = StringField()  # 快递公司
    order_number = StringField()  # 快递单号
    cus_hangup_cause_reason = StringField()  # 自定义挂断原因
    point_ids = ListField()  # 该话单可见用户