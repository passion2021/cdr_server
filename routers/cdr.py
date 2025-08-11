from fastapi import APIRouter, HTTPException, Request
from urllib.parse import unquote
import xmltodict
import json
from datetime import datetime
from loguru import logger
from db.cdr import CdrData
from phone import Phone

router = APIRouter(
    prefix="/cdr",
    tags=["通话话单（前端无需对接）"]
)


def get_phone_location(phone_number: str) -> dict:
    """
    获取手机号码归属地信息。

    参数:
        phone_number (str): 手机号码（如 '13807231249'）

    返回:
        dict: 包含 province, city, phone_type 等信息的字典。
              如果号码长度不合法或发生异常，则返回空字典。
    """
    if not (7 <= len(phone_number) <= 11):
        return {'province': '', 'city': '', 'phone_type': ''}

    try:
        p = Phone()
        return p.find(phone_number)
    except Exception as e:
        # 可以选择打印或记录异常信息
        logger.error(f"查询号码归属地出错: {e}")
        return {'province': '', 'city': '', 'phone_type': ''}


def recursively_decode_values(obj):
    """递归 URL 解码 dict 中的所有字符串值"""
    if isinstance(obj, dict):
        return {k: recursively_decode_values(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [recursively_decode_values(i) for i in obj]
    elif isinstance(obj, str):
        return unquote(obj)
    else:
        return obj


def extract_cdr_info(cdr_json):
    vars = cdr_json["cdr"]["variables"]
    app_log = cdr_json["cdr"].get("app_log", {}).get("application", [])
    caller = vars.get("sip_from_user", "")
    callee = vars.get("sip_to_user", "") or vars.get("destination_number", "")
    status = vars.get("hangup_cause", "")
    cus_hangup_cause_reason = '正常结束'
    if status == "NORMAL_CLEARING":
        status = "已接通"
    else:
        status = "未接通"
    start_time = vars.get("start_stamp", "")
    end_time = vars.get("end_stamp", "")
    duration = int(vars.get("duration", ""))
    phone_msg = get_phone_location(caller)
    province = phone_msg.get("province", "")
    city = phone_msg.get("city", "")
    phone_type = phone_msg.get("phone_type", "")
    complaint_type = vars.get("complaint_type", "")
    call_direction = vars.get("direction", "")
    if province and city:
        location = f"{province}-{city}"
    else:
        location = ""
    express_company = vars.get("lr_express_company", "")
    order_number = vars.get("lr_order_number", "")
    point_ids = json.loads(vars.get("lr_point_ids", ""))

    # 提取录音文件名
    recording_filename = None
    for app in app_log:
        if app.get("@app_name") == "python":
            parts = app.get("@app_data", "").split()
            if len(parts) >= 4:
                recording_filename = f"{caller}." + parts[-1] + ".wav"  # 假设你录音是保存为 .wav

    # 录音文件上传到oss路径
    recording_path = f"recordings/{recording_filename}" if recording_filename else None
    return {
        "caller": caller,
        "callee": callee,
        "status": status,
        "start_time": start_time,
        "end_time": end_time,
        "duration": duration,
        "recording": recording_path,
        "province": province,
        "city": city,
        "phone_type": phone_type,
        "location": location,
        "complaint_type": complaint_type,
        "call_direction": call_direction,
        "express_company": express_company,
        "order_number": order_number,
        "cus_hangup_cause_reason": cus_hangup_cause_reason,
        "point_ids": point_ids,
    }


def save_cdr_to_mongo(cdr_json):
    data = extract_cdr_info(cdr_json)

    # 将字符串转为 datetime 对象
    def to_dt(s):
        return datetime.strptime(s, "%Y-%m-%d %H:%M:%S") if s else None

    record = CdrData(
        content=cdr_json,
        caller=data["caller"],
        callee=data["callee"],
        status=data["status"],
        start_time=to_dt(data["start_time"]),
        end_time=to_dt(data["end_time"]),
        duration=data["duration"],
        recording=data["recording"],
        province=data["province"],
        city=data["city"],
        phone_type=data["phone_type"],
        location=data['location'],
        complaint_type=data['complaint_type'],
        call_direction=data['call_direction'],
        express_company=data['express_company'],
        order_number=data['order_number'],
        cus_hangup_cause_reason=data['cus_hangup_cause_reason'],
        point_ids=data['point_ids'],
    )
    record.save()


@router.post("/report")
async def receive_cdr(request: Request):
    """接收 mod_xml_cdr 插件的 XML """
    form_data = await request.form()
    raw_cdr = form_data.get("cdr")

    if not raw_cdr:
        logger.error("没有找到 cdr 字段")
        return {"status": "error", "message": "没有找到 cdr 字段"}

    parsed_dict = xmltodict.parse(raw_cdr)
    decoded_dict = recursively_decode_values(parsed_dict)
    logger.info(json.dumps(decoded_dict, indent=4, ensure_ascii=False))
    # ✅ 存储到 MongoDB
    save_cdr_to_mongo(decoded_dict)

    return {"status": "success"}
