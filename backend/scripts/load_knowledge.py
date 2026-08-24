"""
汽修知识库种子数据
包含常见故障症状、解决方案、车型信息
"""
from datetime import datetime
from models.database import get_db
import json

NOW = datetime.now().isoformat()

# 常见汽修故障知识条目
KNOWLEDGE_ITEMS = [
    {
        "id": "k001",
        "title": "发动机打火异响",
        "symptom": "车辆启动时发动机发出哒哒哒或咚咚咚的异响，冷车时明显，热车后减轻或消失",
        "solution": "1. 检查正时链条/皮带是否松弛磨损 2. 检查液压挺柱是否漏油 3. 检查发动机机油油位和油质 4. 检查火花塞是否积碳 5. 检查排气系统是否有松动",
        "car_models": json.dumps(["丰田", "大众", "本田", "别克", "宝马", "奔驰", "日产", "通用"], ensure_ascii=False),
        "tags": json.dumps(["发动机", "异响", "打火", "正时"], ensure_ascii=False),
        "created_at": NOW,
        "updated_at": NOW,
    },
    {
        "id": "k002",
        "title": "刹车时方向盘抖动",
        "symptom": "高速行驶时踩刹车，方向盘出现明显抖动，制动距离变长，刹车片磨损不均",
        "solution": "1. 检查刹车盘是否变形（厚度不均超过0.05mm需更换） 2. 检查刹车片是否磨损不均 3. 检查轮毂轴承间隙 4. 检查悬挂摆臂球头磨损 5. 必要时进行四轮定位",
        "car_models": json.dumps(["丰田", "大众", "本田", "别克", "宝马", "奔驰"], ensure_ascii=False),
        "tags": json.dumps(["刹车", "抖动", "方向盘", "制动"], ensure_ascii=False),
        "created_at": NOW,
        "updated_at": NOW,
    },
    {
        "id": "k003",
        "title": "发动机故障灯亮",
        "symptom": "仪表盘发动机故障灯亮起，车辆动力下降，油耗增加，有时伴有加速无力或怠速不稳",
        "solution": "1. 使用OBD诊断仪读取故障码 2. 检查氧传感器是否失效 3. 检查节气门积碳情况 4. 检查点火线圈/火花塞 5. 检查空气流量计 6. 检查燃油压力",
        "car_models": json.dumps(["丰田", "大众", "本田", "别克", "宝马", "奔驰", "日产", "通用"], ensure_ascii=False),
        "tags": json.dumps(["发动机", "故障灯", "故障码", "传感器"], ensure_ascii=False),
        "created_at": NOW,
        "updated_at": NOW,
    },
    {
        "id": "k004",
        "title": "空调不制冷",
        "symptom": "空调出风口温度高，制冷效果差或完全不制冷，有时伴随异味",
        "solution": "1. 检查制冷剂（雪种）压力是否正常 2. 检查冷凝器是否堵塞 3. 检查空调压缩机是否正常工作 4. 检查膨胀阀/节流孔是否堵塞 5. 检查空调滤芯是否需要更换 6. 检查空调皮带",
        "car_models": json.dumps(["丰田", "大众", "本田", "别克", "宝马", "奔驰", "日产", "通用"], ensure_ascii=False),
        "tags": json.dumps(["空调", "不制冷", "制冷", "压缩机"], ensure_ascii=False),
        "created_at": NOW,
        "updated_at": NOW,
    },
    {
        "id": "k005",
        "title": "变速箱换挡顿挫",
        "symptom": "自动挡换挡时出现明显顿挫感，加速不顺畅，有时伴随异响，油耗增加",
        "solution": "1. 检查变速箱油油位和油质 2. 检查变速箱电磁阀是否正常工作 3. 检查变速箱滤网是否堵塞 4. 检查变速箱控制模块 5. 检查离合器片/制动带磨损情况",
        "car_models": json.dumps(["丰田", "大众", "本田", "别克", "宝马", "奔驰"], ensure_ascii=False),
        "tags": json.dumps(["变速箱", "换挡", "顿挫", "自动"], ensure_ascii=False),
        "created_at": NOW,
        "updated_at": NOW,
    },
    {
        "id": "k006",
        "title": "车辆跑偏",
        "symptom": "方向盘不回正，车辆直线行驶时自动偏向一侧，轮胎磨损不均",
        "solution": "1. 检查轮胎气压是否一致 2. 进行四轮定位检查（前束、外倾角、主销后倾角） 3. 检查悬挂部件是否变形或磨损 4. 检查轮胎是否偏磨 5. 检查刹车分泵是否回位正常",
        "car_models": json.dumps(["丰田", "大众", "本田", "别克", "宝马", "奔驰", "日产", "通用"], ensure_ascii=False),
        "tags": json.dumps(["跑偏", "四轮定位", "悬挂", "轮胎"], ensure_ascii=False),
        "created_at": NOW,
        "updated_at": NOW,
    },
    {
        "id": "k007",
        "title": "车辆亏电无法启动",
        "symptom": "按下启动按钮或拧钥匙时，起动机无反应或转动无力，仪表盘灯光暗淡，喇叭声音微弱",
        "solution": "1. 检查电瓶电压（正常12.6V以上） 2. 检查电瓶桩头是否氧化松动 3. 检查发电机是否正常发电（13.5-14.5V） 4. 检查起动机是否卡滞 5. 检查是否有漏电设备（大灯、音响等忘关）",
        "car_models": json.dumps(["丰田", "大众", "本田", "别克", "宝马", "奔驰", "日产", "通用"], ensure_ascii=False),
        "tags": json.dumps(["亏电", "启动", "电瓶", "发电机", "亏电"], ensure_ascii=False),
        "created_at": NOW,
        "updated_at": NOW,
    },
    {
        "id": "k008",
        "title": "发动机漏油",
        "symptom": "发动机底部或侧面有油渍，停车位地面出现油滴，机油消耗量异常增大",
        "solution": "1. 检查油底壳放油螺丝和密封圈 2. 检查气门室盖垫是否老化 3. 检查前后油封是否渗漏 4. 检查涡轮增压器油管路 5. 检查变速箱油底壳 6. 使用荧光剂定位漏油点",
        "car_models": json.dumps(["丰田", "大众", "本田", "别克", "宝马", "奔驰"], ensure_ascii=False),
        "tags": json.dumps(["漏油", "发动机", "密封圈", "油封"], ensure_ascii=False),
        "created_at": NOW,
        "updated_at": NOW,
    },
    {
        "id": "k009",
        "title": "车辆过热（水温高）",
        "symptom": "水温表接近或超过红线，仪表盘过热警告灯亮起，水箱蒸汽冒出，动力下降",
        "solution": "1. 检查冷却液液位 2. 检查散热器（水箱）是否堵塞 3. 检查节温器是否卡死 4. 检查水泵是否正常转动 5. 检查散热风扇是否正常启动 6. 检查皮带是否断裂",
        "car_models": json.dumps(["丰田", "大众", "本田", "别克", "宝马", "奔驰", "日产", "通用"], ensure_ascii=False),
        "tags": json.dumps(["过热", "水温", "冷却", "节温器"], ensure_ascii=False),
        "created_at": NOW,
        "updated_at": NOW,
    },
    {
        "id": "k010",
        "title": "底盘异响",
        "symptom": "过减速带或坑洼路面时底盘发出咯吱咯吱或咚咚的异响，方向盘松旷",
        "solution": "1. 检查悬挂避震器是否失效 2. 检查下摆臂衬套是否老化开裂 3. 检查平衡杆胶套和胶衬 4. 检查稳定杆拉杆球头 5. 检查发动机机脚胶是否老化",
        "car_models": json.dumps(["丰田", "大众", "本田", "别克", "宝马", "奔驰", "日产", "通用"], ensure_ascii=False),
        "tags": json.dumps(["底盘", "异响", "悬挂", "避震"], ensure_ascii=False),
        "created_at": NOW,
        "updated_at": NOW,
    },
]


def load_knowledge():
    """加载汽修知识库种子数据"""
    with get_db() as conn:
        # 检查是否已有数据
        count = conn.execute("SELECT COUNT(*) FROM knowledge").fetchone()[0]
        if count > 0:
            print(f"[知识库] 已有 {count} 条数据，跳过加载")
            return

        for item in KNOWLEDGE_ITEMS:
            conn.execute(
                """INSERT INTO knowledge (id, title, symptom, solution, car_models, tags, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    item["id"],
                    item["title"],
                    item["symptom"],
                    item["solution"],
                    item["car_models"],
                    item["tags"],
                    item["created_at"],
                    item["updated_at"],
                ),
            )

        print(f"[知识库] 已加载 {len(KNOWLEDGE_ITEMS)} 条汽修知识")


if __name__ == "__main__":
    load_knowledge()