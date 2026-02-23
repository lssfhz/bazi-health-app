import random
import logging
from datetime import datetime, timedelta

# ====================== 核心理念说明（融合正统古籍框架） ======================
# 本代码算法根基：
# 1. 八字命理核心：《渊海子平》（八字体系源头）、《三命通会》（脏腑/疾病/部位对应）、《穷通宝鉴·拦江网》（五行旺衰/寒暖燥湿）、《滴天髓》（格局/病药）
# 2. 命理-身体对应：《命理探源》《子平真诠》《神峰通考》（五行→脏腑、十神→疾病、四柱→部位）
# 3. 中医落地：《黄帝内经》《难经》（五行失衡→调理方案、治未病）
# 核心逻辑：八字排盘 → 五行旺衰/寒热燥湿判定（穷通宝鉴） → 脏腑/疾病定位（三命通会） → 个性化养生调理（黄帝内经）
# =============================================================================

# ====================== 基础配置（新增年龄段饮食/运动差异 + 命理-中医核心映射） ======================
random.seed()
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

CONFIG = {
    "TIAN_GAN": ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"],
    "DI_ZHI": ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"],
    "GAN_WUXING": {
        "甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土",
        "己": "土", "庚": "金", "辛": "金", "壬": "水", "癸": "水"
    },
    "ZHI_WUXING": {
        "子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土",
        "巳": "火", "午": "火", "未": "土", "申": "金", "酉": "金",
        "戌": "土", "亥": "水"
    },
    "JIAZI_60": [
        "甲子","乙丑","丙寅","丁卯","戊辰","己巳","庚午","辛未","壬申","癸酉",
        "甲戌","乙亥","丙子","丁丑","戊寅","己卯","庚辰","辛巳","壬午","癸未",
        "甲申","乙酉","丙戌","丁亥","戊子","己丑","庚寅","辛卯","壬辰","癸巳",
        "甲午","乙未","丙申","丁酉","戊戌","己亥","庚子","辛丑","壬寅","癸卯",
        "甲辰","乙巳","丙午","丁未","戊申","己酉","庚戌","辛亥","壬子","癸丑",
        "甲寅","乙卯","丙辰","丁巳","戊午","己未","庚申","辛酉","壬戌","癸亥"
    ],
    "FIXED_GANZHI": {
        "1967-11-23": "辛卯",
        "2026-01-30": "甲辰",
        "2026-02-10": "乙卯",
        "2025-12-XX": "戊辰"
    },
    "SHENGKE": {
        "木": {"生": "火", "克": "土"},
        "火": {"生": "土", "克": "金"},
        "土": {"生": "金", "克": "水"},
        "金": {"生": "水", "克": "木"},
        "水": {"生": "木", "克": "火"}
    },
    "WUHU_MAP": {
        "甲": "丙", "己": "丙",
        "乙": "戊", "庚": "戊",
        "丙": "庚", "辛": "庚",
        "丁": "壬", "壬": "壬",
        "戊": "甲", "癸": "甲"
    },
    "WUSHU_MAP": {
        "甲": "甲", "己": "甲",
        "乙": "丙", "庚": "丙",
        "丙": "戊", "辛": "戊",
        "丁": "庚", "壬": "庚",
        "戊": "壬", "癸": "壬"
    },
    "SEASON_WUXING": {
        # 理念融合：《穷通宝鉴》核心——四季五行旺衰+调候用神（寒暖燥湿判定）
        "春": {"wuxing": "木", "tiaohou": ["水", "火"], "nature": "温", "health_tip": "木旺易肝旺，需疏肝理气"},
        "夏": {"wuxing": "火", "tiaohou": ["水", "土"], "nature": "热", "health_tip": "火旺易心火旺，需清心降火"},
        "秋": {"wuxing": "金", "tiaohou": ["水", "木"], "nature": "燥", "health_tip": "金旺易肺燥，需润肺润燥"},
        "冬": {"wuxing": "水", "tiaohou": ["火", "土"], "nature": "寒", "health_tip": "水旺易肾虚，需温肾散寒"},
        "四季末": {"wuxing": "土", "tiaohou": ["火", "金"], "nature": "湿", "health_tip": "土旺易脾虚湿盛，需健脾祛湿"}
    },
    "SEASON_MONTH_MAP": {
        1: "冬", 2: "春", 3: "春", 4: "春",
        5: "夏", 6: "夏", 7: "夏", 8: "秋",
        9: "秋", 10: "秋", 11: "冬", 12: "冬"
    },
    "SOLAR_TERM_DAY": {
        "小寒": (1, 6),    "立春": (2, 4),    "惊蛰": (3, 6),
        "清明": (4, 5),    "立夏": (5, 6),    "芒种": (6, 6),
        "小暑": (7, 7),    "立秋": (8, 8),    "白露": (9, 8),
        "寒露": (10, 8),   "立冬": (11, 7),   "大雪": (12, 7)
    },
    "TERM_TO_LUNAR_ZHI": {
        "大雪-小寒": "子",   "小寒-立春": "丑",   "立春-惊蛰": "寅",
        "惊蛰-清明": "卯",   "清明-立夏": "辰",   "立夏-芒种": "巳",
        "芒种-小暑": "午",   "小暑-立秋": "未",   "立秋-白露": "申",
        "白露-寒露": "酉",   "寒露-立冬": "戌",   "立冬-大雪": "亥"
    },
    "HOUR_TO_SHI": {
        23: "子", 0: "子",   1: "丑", 2: "丑",    3: "寅", 4: "寅",
        5: "卯", 6: "卯",    7: "辰", 8: "辰",    9: "巳", 10: "巳",
        11: "午", 12: "午",  13: "未", 14: "未",  15: "申", 16: "申",
        17: "酉", 18: "酉",  19: "戌", 20: "戌",  21: "亥", 22: "亥"
    },
    # ====================== 理念融合：新增《三命通会》核心映射表 ======================
    "WUXING_TO_ZANGFU": {  # 五行→脏腑（《三命通会》+《黄帝内经》）
        "木": {"脏": "肝", "腑": "胆", "部位": "筋脉、眼睛、四肢", "易发病": "肝郁、失眠、关节痛"},
        "火": {"脏": "心", "腑": "小肠", "部位": "血脉、心脏、口舌", "易发病": "心悸、上火、高血压"},
        "土": {"脏": "脾", "腑": "胃", "部位": "脾胃、腹部、肌肉", "易发病": "消化不良、湿气重、腹胀"},
        "金": {"脏": "肺", "腑": "大肠", "部位": "呼吸道、皮肤、鼻子", "易发病": "咳嗽、过敏、便秘"},
        "水": {"脏": "肾", "腑": "膀胱", "部位": "腰肾、关节、耳朵", "易发病": "腰酸、水肿、耳鸣"}
    },
    "SHISHEN_TO_DISEASE": {  # 十神→疾病（《命理探源》）
        "比肩/劫财": "四肢、筋骨、外伤",
        "食神/伤官": "脾胃、呼吸道、消化",
        "正官/七杀": "心血管、情绪、压力相关",
        "正印/偏印": "脑部、免疫、睡眠",
        "正财/偏财": "脾胃、生殖、代谢"
    },
    "SI_ZHU_TO_BODY": {  # 四柱→身体部位（《神峰通考》）
        "年柱": "头部、祖辈健康",
        "月柱": "胸部、父母健康、肝胆",
        "日柱": "腹部、自身核心脏腑",
        "时柱": "四肢、子女、晚年健康"
    },
    # ====================== 1. 扩充时令菜品库（适配年龄段+《黄帝内经》食养逻辑） ======================
    "CAIPU": {
        "春": {
            "荤菜": [
                "春笋焖排骨（升发阳气）", "香椿炒鸡蛋（养肝明目）", 
                "清蒸鲈鱼（健脾益气）", "酱焖春笋鸡（温补肝脾）",
                "韭菜炒虾仁（补肾益肝）", "春笋炒腊肉（开胃消食）",
                "清炖鸽子汤（补气血）", "荠菜炒肉丝（清热平肝）"
            ],
            "素菜": [
                "清炒春笋（升发阳气）", "荠菜豆腐羹（清润疏肝）", 
                "枸杞叶炒青菜（清肝明目）", "马兰头拌香干（清热利湿）",
                "油焖春笋（健脾消食）", "清炒豌豆苗（清肝解毒）",
                "香椿拌豆腐（滋阴润燥）", "春笋炒木耳（疏肝理气）"
            ],
            "荤素搭配": [
                "春笋木耳炒肉片（疏肝健脾）", "荠菜丸子汤（补气健脾）",
                "韭菜豆干炒肉丝（温肾养肝）", "春笋香菇炒鸡丁（益气健脾）",
                "枸杞叶蛋花汤（清肝明目）", "香椿芽炒鸡丝（养肝补血）",
                "豌豆苗炒牛肉丝（补肝益气）", "春笋烧牛腩（温补脾胃）"
            ],
            "汤品": [
                "枸杞红枣乌鸡汤（养肝补血）", "山药薏米粥（健脾祛湿）",
                "银耳百合莲子羹（滋阴润肺）", "春笋老鸭汤（清热利湿）",
                "玫瑰花茶（疏肝理气）", "菊花枸杞茶（清肝明目）",
                "茯苓山药排骨汤（健脾安神）", "薄荷绿豆汤（清热解暑）"
            ],
            "fruits": ["草莓", "樱桃", "枇杷", "菠萝", "芒果", "桑葚"]
        },
        "夏": {
            "荤菜": [
                "冬瓜薏米炖老鸭（祛湿解暑）", "苦瓜炒牛肉（清热泻火）",
                "清蒸鲫鱼（健脾利湿）", "荷叶蒸鸡（清热解暑）",
                "丝瓜炒虾仁（清热养阴）", "泡椒牛蛙（清热祛湿）",
                "清蒸黄骨鱼（健脾开胃）", "冬瓜焖排骨（利水消肿）"
            ],
            "素菜": [
                "苦瓜炒蛋（泻火解毒）", "清炒冬瓜片（利水消肿）",
                "凉拌黄瓜（清热解暑）", "蒜蓉丝瓜（清热养阴）",
                "清炒空心菜（清热利湿）", "凉拌秋葵（滋阴润燥）",
                "冬瓜烧木耳（利水健脾）", "清炒苦瓜（清心泻火）"
            ],
            "荤素搭配": [
                "冬瓜薏米排骨汤（祛湿）", "苦瓜炒蛋（泻火）",
                "丝瓜肉片汤（养阴）", "番茄炒蛋（健脾开胃）",
                "青椒炒肉丝（开胃消食）", "冬瓜虾仁汤（清热利湿）",
                "苦瓜炒五花肉（清热润燥）", "丝瓜炒鸡蛋（滋阴清热）"
            ],
            "汤品": [
                "绿豆汤（清热解暑）", "酸梅汤（生津止渴）",
                "冬瓜海带排骨汤（祛湿消肿）", "百合莲子粥（清心安神）",
                "荷叶粥（清热解暑）", "冰糖雪梨汤（润肺止咳）",
                "茯苓绿豆汤（清热祛湿）", "银耳莲子羹（滋阴润燥）"
            ],
            "fruits": ["西瓜", "哈密瓜", "荔枝", "龙眼", "桃子", "葡萄"]
        },
        "秋": {
            "荤菜": [
                "川贝雪梨炖瘦肉（润肺）", "白萝卜牛腩汤（顺气）",
                "山药木耳炒虾仁（健脾润肺）", "清蒸大闸蟹（滋阴补肾）",
                "板栗烧鸡（健脾补肾）", "红烧鲈鱼（健脾益气）",
                "清炖排骨（滋阴润燥）", "香菇蒸鸡（补气健脾）"
            ],
            "素菜": [
                "清炒白萝卜丝（顺气化痰）", "凉拌藕片（清热生津）",
                "清炒西兰花（滋阴润燥）", "蒜蓉娃娃菜（健脾养胃）",
                "清炒山药片（健脾益肺）", "凉拌木耳（滋阴润肺）",
                "清炒菠菜（养血润燥）", "冬瓜炒木耳（润肺化痰）"
            ],
            "荤素搭配": [
                "山药木耳炒虾仁（健脾润肺）", "萝卜丝炒牛肉（温中散寒）",
                "香菇青菜炒肉片（补气健脾）", "藕片炒肉丝（滋阴润燥）",
                "西兰花炒虾仁（滋阴补肾）", "菠菜炒鸡蛋（养血润燥）",
                "山药炒鸡丁（健脾益气）", "木耳炒肉片（润肺止咳）"
            ],
            "汤品": [
                "冰糖炖雪梨（润肺止咳）", "百合莲子粥（滋阴安神）",
                "银耳百合汤（润肺养阴）", "白萝卜排骨汤（顺气化痰）",
                "枸杞红枣粥（补气血）", "杏仁露（润肺止咳）",
                "蜂蜜柚子茶（润肺化痰）", "山药小米粥（健脾养胃）"
            ],
            "fruits": ["雪梨", "苹果", "柚子", "柿子", "石榴", "冬枣"]
        },
        "冬": {
            "荤菜": [
                "黑豆核桃炖猪腰（补肾）", "当归生姜羊肉汤（温阳）",
                "陈皮老姜炖鸡汤（暖胃）", "清炖羊肉汤（温中散寒）",
                "红烧羊肉（温补脾肾）", "板栗炖排骨（补肾健脾）",
                "香菇炖鸡（温中益气）", "萝卜炖牛腩（温补脾胃）"
            ],
            "素菜": [
                "清炒大白菜（养胃散寒）", "凉拌海带丝（软坚散结）",
                "清炒胡萝卜（补肝明目）", "蒜蓉菠菜（养血润燥）",
                "山药炒木耳（健脾补肾）", "清炒土豆丝（健脾益气）",
                "冬瓜烧木耳（利水消肿）", "清炒西兰花（补肾益精）"
            ],
            "荤素搭配": [
                "萝卜炖羊肉（温补脾肾）", "山药排骨粥（健脾补肾）",
                "胡萝卜炒肉片（补肝益气）", "香菇炒肉片（温中健脾）",
                "菠菜炒鸡蛋（养血安神）", "木耳炒肉丝（补肾益精）",
                "西兰花炒牛肉（温补脾肾）", "土豆炖排骨（健脾益气）"
            ],
            "汤品": [
                "红枣桂圆粥（温补气血）", "生姜红糖水（温中散寒）",
                "羊肉萝卜汤（温中补肾）", "核桃芝麻糊（补肾益脑）",
                "当归红枣鸡汤（补血活血）", "桂圆莲子粥（养心安神）",
                "黑豆粥（补肾益精）", "枸杞羊肉汤（温补肝肾）"
            ],
            "fruits": ["橙子", "香蕉", "山楂", "红枣", "橘子", "猕猴桃"]
        }
    },
    # ====================== 2. 新增：年龄段饮食差异规则 ======================
    "AGE_DIET_RULE": {
        "儿童(0-12岁)": {
            "特点": "营养均衡、易消化、少辛辣、高钙高蛋白",
            "禁忌": "过油、过咸、刺激性食物",
            "优先菜品": ["清蒸鲈鱼", "清炖鸽子汤", "山药薏米粥", "番茄炒蛋"]
        },
        "青少年(13-18岁)": {
            "特点": "高能量、高蛋白、补气血、强筋骨",
            "禁忌": "油炸、高糖、生冷",
            "优先菜品": ["春笋焖排骨", "板栗烧鸡", "枸杞红枣乌鸡汤", "西兰花炒虾仁"]
        },
        "青年(19-30岁)": {
            "特点": "均衡营养、兼顾代谢、适度温补",
            "禁忌": "熬夜饮食、暴饮暴食",
            "优先菜品": ["香椿炒鸡蛋", "苦瓜炒牛肉", "荷叶蒸鸡", "清炒春笋"]
        },
        "中年(31-45岁)": {
            "特点": "控脂控糖、健脾祛湿、疏肝理气",
            "禁忌": "高油高盐、高胆固醇",
            "优先菜品": ["冬瓜薏米炖老鸭", "茯苓山药排骨汤", "马兰头拌香干", "凉拌黄瓜"]
        },
        "中老年(46-60岁)": {
            "特点": "易消化、低油低盐、补肝肾、护心肺",
            "禁忌": "硬、黏、不易消化食物",
            "优先菜品": ["清炖羊肉汤", "白萝卜排骨汤", "山药炒木耳", "蒜蓉娃娃菜"]
        },
        "老年(60岁+)": {
            "特点": "软烂、温补、少纤维、补气血",
            "禁忌": "生冷、坚硬、过甜",
            "优先菜品": ["清炖排骨", "桂圆莲子粥", "银耳百合莲子羹", "枸杞羊肉汤"]
        }
    },
    # ====================== 3. 新增：年龄段运动差异规则（细化） ======================
    "AGE_SPORT_RULE": {
        "儿童(0-12岁)": {
            "高得分(≥70)": "户外活动：跳绳20分钟、踢毽子、游泳、儿童篮球（趣味为主）",
            "中得分(50-69)": "温和运动：快走15分钟、亲子瑜伽、拍球、平衡训练",
            "低得分(<50)": "静养：拉伸、讲故事、慢走、晒太阳（避免过度活动）"
        },
        "青少年(13-18岁)": {
            "高得分(≥70)": "中等强度：慢跑30分钟、篮球、羽毛球、引体向上（增强体能）",
            "中得分(50-69)": "温和运动：快走25分钟、瑜伽、跳绳、平板支撑（兼顾耐力）",
            "低得分(<50)": "静养：拉伸、冥想、短散步、八段锦（避免剧烈运动）"
        },
        "青年(19-30岁)": {
            "高得分(≥70)": "中高强度：慢跑40分钟、游泳、力量训练、球类运动（增强代谢）",
            "中得分(50-69)": "中等强度：快走30分钟、瑜伽、普拉提、骑行（维持体能）",
            "低得分(<50)": "静养：拉伸、冥想、慢走、呼吸训练（恢复精力）"
        },
        "中年(31-45岁)": {
            "高得分(≥70)": "中等强度：快走30分钟、游泳、太极、椭圆机（控脂护心）",
            "中得分(50-69)": "温和运动：快走25分钟、瑜伽、八段锦、拉伸（舒缓压力）",
            "低得分(<50)": "静养：深呼吸、关节活动、短散步、静坐（保护脏腑）"
        },
        "中老年(46-60岁)": {
            "高得分(≥70)": "低中等强度：快走25分钟、八段锦、室内游泳、太极拳（护心肺）",
            "中得分(50-69)": "温和运动：散步20分钟、靠墙静蹲、手指操、关节拉伸（护关节）",
            "低得分(<50)": "静养：慢走、深呼吸、穴位按摩、静坐（避免劳累）"
        },
        "老年(60岁+)": {
            "高得分(≥70)": "低强度：慢走20分钟、太极剑、甩手操、晒太阳（护筋骨）",
            "中得分(50-69)": "极温和：室内慢走、关节活动、深呼吸、静坐（保精力）",
            "低得分(<50)": "完全静养：卧床拉伸、按摩、听音乐（避免活动）"
        }
    },
    "FIXED_YEAR_GANZHI": {
        2025: "乙巳",
        2026: "丙午"
    }
}

# ====================== 全局变量：记录已选菜品（保证一周不重复） ======================
used_dishes = {
    "春": {"荤菜": [], "素菜": [], "荤素搭配": [], "汤品": []},
    "夏": {"荤菜": [], "素菜": [], "荤素搭配": [], "汤品": []},
    "秋": {"荤菜": [], "素菜": [], "荤素搭配": [], "汤品": []},
    "冬": {"荤菜": [], "素菜": [], "荤素搭配": [], "汤品": []}
}

# ====================== 工具函数（不变） ======================
def is_valid_date(year, month, day):
    try:
        datetime(year, month, day)
        return True
    except ValueError:
        return False

def split_ganzhi(ganzhi):
    if len(ganzhi) != 2 or ganzhi not in CONFIG["JIAZI_60"]:
        raise ValueError(f"无效干支：{ganzhi}（需为60甲子）")
    return ganzhi[0], ganzhi[1]

def get_term_date(year, term_name):
    month, day = CONFIG["SOLAR_TERM_DAY"][term_name]
    return datetime(year, month, day)

def get_lunar_info(solar_date):
    year = solar_date.year
    lidong = get_term_date(year, "立冬")
    daxue = get_term_date(year, "大雪")
    xiaohan = get_term_date(year, "小寒")
    lichun = get_term_date(year, "立春")
    jingzhe = get_term_date(year, "惊蛰")
    
    if solar_date.month == 1:
        xiaohan_prev = get_term_date(year-1, "小寒")
        lichun_prev = get_term_date(year, "立春")
        if solar_date < lichun_prev:
            if solar_date < xiaohan_prev:
                lunar_zhi = "子"
            else:
                lunar_zhi = "丑"
        else:
            lunar_zhi = "寅"
    elif solar_date.month == 12:
        daxue_curr = get_term_date(year, "大雪")
        xiaohan_next = get_term_date(year+1, "小寒")
        if solar_date >= daxue_curr:
            lunar_zhi = "子"
        else:
            lunar_zhi = "亥"
    else:
        term_order = [
            ("立春", "惊蛰", "寅"), ("惊蛰", "清明", "卯"),
            ("清明", "立夏", "辰"), ("立夏", "芒种", "巳"),
            ("芒种", "小暑", "午"), ("小暑", "立秋", "未"),
            ("立秋", "白露", "申"), ("白露", "寒露", "酉"),
            ("寒露", "立冬", "戌"), ("立冬", "大雪", "亥")
        ]
        lunar_zhi = "寅"
        for start_term, end_term, zhi in term_order:
            start_date = get_term_date(year, start_term)
            end_date = get_term_date(year, end_term)
            if start_date <= solar_date < end_date:
                lunar_zhi = zhi
                break
    
    lichun = get_term_date(solar_date.year, "立春")
    year_base = solar_date.year if solar_date >= lichun else solar_date.year - 1

    return {
        "year_base": year_base,
        "lunar_month_zhi": lunar_zhi
    }

def get_day_ganzhi(dt):
    date_str = dt.strftime("%Y-%m-%d")
    if date_str in CONFIG["FIXED_GANZHI"]:
        return CONFIG["FIXED_GANZHI"][date_str]
    
    base_date = datetime(1967, 11, 23)
    base_ganzhi = "辛卯"
    delta_days = (dt - base_date).days
    base_idx = CONFIG["JIAZI_60"].index(base_ganzhi)
    current_idx = (base_idx + delta_days) % 60
    return CONFIG["JIAZI_60"][current_idx]

def get_year_ganzhi(year_base):
    if year_base in CONFIG["FIXED_YEAR_GANZHI"]:
        return CONFIG["FIXED_YEAR_GANZHI"][year_base]
    base_year = 1900
    base_ganzhi = "庚子"
    base_idx = CONFIG["JIAZI_60"].index(base_ganzhi)
    offset = (year_base - base_year) % 60
    current_idx = (base_idx + offset) % 60
    return CONFIG["JIAZI_60"][current_idx]

def get_month_ganzhi(year_gan, lunar_month_zhi):
    if year_gan not in CONFIG["WUHU_MAP"]:
        raise ValueError(f"无效年干：{year_gan}")
    
    yin_month_gan = CONFIG["WUHU_MAP"][year_gan]
    yin_gan_idx = CONFIG["TIAN_GAN"].index(yin_month_gan)
    
    zhi_order = CONFIG["DI_ZHI"]
    yin_zhi_idx = zhi_order.index("寅")
    target_zhi_idx = zhi_order.index(lunar_month_zhi)
    
    month_offset = (target_zhi_idx - yin_zhi_idx) % 12
    current_gan_idx = (yin_gan_idx + month_offset) % 10
    current_gan = CONFIG["TIAN_GAN"][current_gan_idx]
    
    return current_gan + lunar_month_zhi

def get_hour_ganzhi(day_gan, hour):
    if day_gan not in CONFIG["TIAN_GAN"] or not (0 <= hour <= 23):
        raise ValueError("无效日干/小时")
    
    shi_zhi = CONFIG["HOUR_TO_SHI"][hour]
    zi_hour_gan = CONFIG["WUSHU_MAP"][day_gan]
    zi_gan_idx = CONFIG["TIAN_GAN"].index(zi_hour_gan)
    
    zhi_order = CONFIG["DI_ZHI"]
    zi_zhi_idx = zhi_order.index("子")
    current_zhi_idx = zhi_order.index(shi_zhi)
    shi_offset = (current_zhi_idx - zi_zhi_idx) % 12
    
    current_gan_idx = (zi_gan_idx + shi_offset) % 10
    current_gan = CONFIG["TIAN_GAN"][current_gan_idx]
    
    return current_gan + shi_zhi

def judge_wangshuai(ri_wuxing, current_season, bazi_ganzhi):
    # 理念融合：《穷通宝鉴》核心逻辑—五行旺衰判定（寒暖燥湿的基础）
    season_wuxing = CONFIG["SEASON_WUXING"][current_season]["wuxing"]
    score = 0

    # 月令助身：得令则旺（《穷通宝鉴》核心）
    if ri_wuxing == season_wuxing:
        score += 20  # 降低月令权重

    # 地支助身：得地则旺
    ri_gen = [CONFIG["ZHI_WUXING"][zhi] for zhi in bazi_ganzhi[1::2] if CONFIG["ZHI_WUXING"][zhi] == ri_wuxing]
    score += len(ri_gen) * 10

    # 天干生助：得生则旺
    sheng_wu = None
    for wu, sk in CONFIG["SHENGKE"].items():
        if sk["生"] == ri_wuxing:
            sheng_wu = wu
            break

    # 统计印星（只遍历天干 bazi_ganzhi[::2]）
    sheng_count = [gan for gan in bazi_ganzhi[::2] if CONFIG["GAN_WUXING"].get(gan) == sheng_wu]
    score += len(sheng_count) * 5

    # 统计比劫（同我者），并减去日主自己
    bijie_count = [gan for gan in bazi_ganzhi if CONFIG["GAN_WUXING"].get(gan) == ri_wuxing]
    bijie_count = max(0, len(bijie_count) - 1)  # 减去1，排除日主自己
    score += bijie_count * 5

    # --------------------------
    # 克泄耗：减分（《滴天髓》病药逻辑）
    # --------------------------
    # 先定义 ke_wuxing 和 xie_wuxing
    ke_wuxing = CONFIG["SHENGKE"][ri_wuxing]["克"]
    xie_wuxing = CONFIG["SHENGKE"][ri_wuxing]["生"]

    # 再定义 ke_count 和 xie_count（只遍历天干）
    ke_count = [gan for gan in bazi_ganzhi[::2] if CONFIG["GAN_WUXING"].get(gan) == ke_wuxing]
    xie_count = [gan for gan in bazi_ganzhi[::2] if CONFIG["GAN_WUXING"].get(gan) == xie_wuxing]

    score -= len(ke_count) * 5 + len(xie_count) * 3

    # 总分限制在 0-100
    score = max(0, min(100, score))

    # 旺衰判定
    if score >= 70:
        wangshuai = "旺"
    elif score >= 50:
        wangshuai = "相"
    elif score >= 30:
        wangshuai = "休"
    elif score >= 10:
        wangshuai = "囚"
    else:
        wangshuai = "死"

    return wangshuai, score

def get_xiyong_jishen(ri_wuxing, season, wangshuai):
    # 理念融合：《穷通宝鉴》调候+《滴天髓》病药逻辑（喜用神=药，忌神=病）
    season_config = CONFIG["SEASON_WUXING"][season]
    tiaohou = season_config["tiaohou"]  # 调候用神（寒暖燥湿调节，《穷通宝鉴》核心）
    
    ke_wu = CONFIG["SHENGKE"][ri_wuxing]["克"]   
    xie_wu = CONFIG["SHENGKE"][ri_wuxing]["生"]   
    sheng_wu = None                              
    for wu, sk in CONFIG["SHENGKE"].items():
        if sk["生"] == ri_wuxing:
            sheng_wu = wu
            break
    bi_jie = ri_wuxing                            
    
    xiyong = tiaohou.copy()  # 优先调候（寒则暖之，热则凉之）
    jishen = []
    
    # 病药逻辑：弱则补，旺则泄
    if wangshuai in ["囚", "死"]:
        add_xiyong = [bi_jie, sheng_wu]  # 弱则生助
        add_jishen = [ke_wu, xie_wu]     # 忌克泄
    else:
        add_xiyong = [ke_wu, xie_wu]     # 旺则克泄
        add_jishen = [bi_jie, sheng_wu]  # 忌比劫生助
    
    for wu in add_xiyong:
        if wu not in xiyong and wu not in jishen:
            xiyong.append(wu)
    for wu in add_jishen:
        if wu not in jishen and wu not in xiyong:
            jishen.append(wu)
    
    xiyong = list(dict.fromkeys(xiyong))[:3]
    jishen = list(dict.fromkeys(jishen))[:2]
    if not xiyong:
        xiyong.append(ri_wuxing)
    
    return xiyong, jishen

def get_bazi(solar_year, solar_month, solar_day, solar_hour):
    if not is_valid_date(solar_year, solar_month, solar_day):
        raise ValueError("无效日期")
    solar_date = datetime(solar_year, solar_month, solar_day)
    
    lunar_info = get_lunar_info(solar_date)
    year_ganzhi = get_year_ganzhi(lunar_info["year_base"])
    month_ganzhi = get_month_ganzhi(year_ganzhi[0], lunar_info["lunar_month_zhi"])
    day_ganzhi = get_day_ganzhi(solar_date)
    hour_ganzhi = get_hour_ganzhi(day_ganzhi[0], solar_hour)
    
    ri_wuxing = CONFIG["GAN_WUXING"][day_ganzhi[0]]
    season = CONFIG["SEASON_MONTH_MAP"][solar_month]
    
    bazi_ganzhi_list = [
        year_ganzhi[0], year_ganzhi[1],
        month_ganzhi[0], month_ganzhi[1],
        day_ganzhi[0], day_ganzhi[1],
        hour_ganzhi[0], hour_ganzhi[1]
    ]
    wangshuai, wangshuai_score = judge_wangshuai(ri_wuxing, season, bazi_ganzhi_list)
    xiyong, jishen = get_xiyong_jishen(ri_wuxing, season, wangshuai)
    
    # 理念融合：补充四柱-脏腑-疾病提示（《三命通会》）
    zangfu_info = CONFIG["WUXING_TO_ZANGFU"][ri_wuxing]
    return {
        "年柱": year_ganzhi, "月柱": month_ganzhi, "日柱": day_ganzhi, "时柱": hour_ganzhi,
        "八字": f"{year_ganzhi} {month_ganzhi} {day_ganzhi} {hour_ganzhi}",
        "日主天干": day_ganzhi[0], "日主地支": day_ganzhi[1], "日主五行": ri_wuxing,
        "喜用神": xiyong, "忌神": jishen, "出生季节": season,
        "日主旺衰": wangshuai, "旺衰得分": wangshuai_score,
        # 新增：命理-中医核心信息
        "核心脏腑": zangfu_info["脏"],
        "易发病症": zangfu_info["易发病"],
        "四季体质特点": CONFIG["SEASON_WUXING"][season]["health_tip"]
    }

def input_birth_info():
    print("="*50)
    print("📅 请输入出生信息（阳历）")
    print("="*50)
    
    while True:
        try:
            year = int(input("👉 出生年份（4位）："))
            month = int(input("👉 出生月份（1-12）："))
            day = int(input("👉 出生日（1-31）："))
            hour = int(input("👉 出生小时（0-23）："))
            gender = input("👉 性别（男/女）：").strip()
            
            if not is_valid_date(year, month, day):
                print("❌ 日期不合法！")
                continue
            if not (1 <= month <= 12 and 0 <= hour <= 23 and gender in ["男", "女"]):
                print("❌ 输入错误！")
                continue
            
            confirm = input(f"\n✅ 确认信息：{year}年{month}月{day}日 {hour}点 {gender} (Y/N)：").strip().upper()
            if confirm == "Y":
                break
        except ValueError:
            print("❌ 数字输入错误！")
    
    return year, month, day, hour, gender

def input_report_config():
    print("\n" + "="*50)
    print("⚙️  请输入报告配置")
    print("="*50)
    
    while True:
        try:
            total_days_input = input("👉 生成天数（1-365，默认60）：").strip()
            TOTAL_DAYS = int(total_days_input) if total_days_input else 60
            TOTAL_DAYS = TOTAL_DAYS if 1 <= TOTAL_DAYS <= 365 else 60
            
            default_start = datetime(2026, 2, 10)
            start_year = int(input(f"👉 起始年份（默认{default_start.year}）：").strip() or default_start.year)
            start_month = int(input(f"👉 起始月份（默认{default_start.month}）：").strip() or default_start.month)
            start_day = int(input(f"👉 起始日（默认{default_start.day}）：").strip() or default_start.day)
            
            if not is_valid_date(start_year, start_month, start_day):
                print("❌ 起始日期不合法，使用2026-02-10！")
                START_DATE = default_start
            else:
                START_DATE = datetime(start_year, start_month, start_day)
            
            confirm = input(f"\n✅ 确认配置：生成{TOTAL_DAYS}天，起始{START_DATE.strftime('%Y-%m-%d')} (Y/N)：").strip().upper()
            if confirm == "Y":
                break
        except ValueError:
            print("❌ 数字输入错误！")
    
    return TOTAL_DAYS, START_DATE

def yunqi_disease(season, day_gz, xiyong, jishen, ri_wuxing):
    # 理念融合：《三命通会》+《黄帝内经》——五行→脏腑→疾病→调理
    day_gan, day_zhi = split_ganzhi(day_gz)
    g_wu = CONFIG["GAN_WUXING"][day_gan]
    z_wu = CONFIG["ZHI_WUXING"][day_zhi]
    
    # 基础：四季五行旺衰对应疾病（《黄帝内经》治未病）
    season_wuxing_info = CONFIG["SEASON_WUXING"][season]
    zangfu_info = CONFIG["WUXING_TO_ZANGFU"][ri_wuxing]
    season_risk = f"{season_wuxing_info['health_tip']}，重点关注{zangfu_info['脏']}({ri_wuxing})相关问题"
    
    # 细化：当日干支喜忌对脏腑的影响
    add_risk = ""
    if g_wu in jishen or z_wu in jishen:
        add_risk = f"当日干支含忌神({g_wu}/{z_wu})，易加重{zangfu_info['易发病']}，建议按{season_wuxing_info['nature']}性调理（寒则温之，热则凉之）"
    elif g_wu in xiyong or z_wu in xiyong:
        add_risk = f"当日干支含喜用神({g_wu}/{z_wu})，利于改善{zangfu_info['易发病']}，可按{zangfu_info['脏']}的养生要点调理"
    
    return f"{season_risk}｜{add_risk}"

def score_rizhu(day_gz, xiyong, jishen):
    day_gan, day_zhi = split_ganzhi(day_gz)
    g_wu = CONFIG["GAN_WUXING"][day_gan]
    z_wu = CONFIG["ZHI_WUXING"][day_zhi]
    
    score = 50
    score += 12 if g_wu in xiyong else (-12 if g_wu in jishen else 0)
    score += 8 if z_wu in xiyong else (-8 if z_wu in jishen else 0)
    return max(0, min(100, score))

def impact_relation(day_gz, ri_wuxing):
    day_gan, day_zhi = split_ganzhi(day_gz)
    g_wu = CONFIG["GAN_WUXING"][day_gan]
    z_wu = CONFIG["ZHI_WUXING"][day_zhi]
    
    def judge(wu):
        sheng_wu = None
        for w, sk in CONFIG["SHENGKE"].items():
            if sk["生"] == ri_wuxing:
                sheng_wu = w
                break
        ke_wu = CONFIG["SHENGKE"][ri_wuxing]["克"]
        
        if wu == sheng_wu:
            return f"生助日主({ri_wuxing})，吉（利于{CONFIG['WUXING_TO_ZANGFU'][ri_wuxing]['脏']}养护）"
        elif wu == ke_wu:
            return f"克制日主({ri_wuxing})，慎（需注意{CONFIG['WUXING_TO_ZANGFU'][ri_wuxing]['脏']}健康）"
        else:
            return "平和（脏腑状态稳定）"
    
    # 修正：将 z_imp 改为 z_wu
    return judge(g_wu), judge(z_wu)

# ====================== 核心优化1：年龄段判定函数 ======================
def get_age_group(age):
    """根据年龄判定所属年龄段"""
    if 0 <= age <= 12:
        return "儿童(0-12岁)"
    elif 13 <= age <= 18:
        return "青少年(13-18岁)"
    elif 19 <= age <= 30:
        return "青年(19-30岁)"
    elif 31 <= age <= 45:
        return "中年(31-45岁)"
    elif 46 <= age <= 60:
        return "中老年(46-60岁)"
    else:
        return "老年(60岁+)"

# ====================== 核心优化2：运动建议（适配年龄段差异 + 《黄帝内经》动养逻辑） ======================
def sport_suggest(season, score, age):
    age_group = get_age_group(age)
    sport_rule = CONFIG["AGE_SPORT_RULE"][age_group]
    
    if score >= 70:
        return f"{sport_rule['高得分(≥70)']}（{age_group}｜{CONFIG['SEASON_WUXING'][season]['health_tip']}）"
    elif score >= 50:
        return f"{sport_rule['中得分(50-69)']}（{age_group}｜{CONFIG['SEASON_WUXING'][season]['health_tip']}）"
    else:
        return f"{sport_rule['低得分(<50)']}（{age_group}｜{CONFIG['SEASON_WUXING'][season]['health_tip']}）"

# ====================== 核心优化3：饮食建议（适配年龄段+两道菜结构 + 《黄帝内经》食养逻辑） ======================
def get_caipu(season, age):
    """
    优化逻辑：
    1. 按年龄段优先推荐适配菜品；
    2. 每日菜品结构：要么「荤菜+素菜」，要么「荤素搭配+素菜」；
    3. 汤品+水果保留，且所有菜品一周不重复；
    4. 适配年龄段饮食特点，避开禁忌；
    5. 融合《黄帝内经》：食饮有节、顺应四时、五味对应五脏。
    """
    season_caipu = CONFIG["CAIPU"].get(season, CONFIG["CAIPU"]["春"])
    age_group = get_age_group(age)
    age_diet = CONFIG["AGE_DIET_RULE"][age_group]
    priority_dishes = age_diet["优先菜品"]
    
    # 步骤1：随机选择菜品组合类型（二选一）
    combo_type = random.choice(["荤菜+素菜", "荤素搭配+素菜"])
    
    # 步骤2：按组合类型选两道菜（优先年龄段适配菜品，且去重）
    dish1, dish2 = "", ""
    if combo_type == "荤菜+素菜":
        # 选荤菜（优先年龄段适配）
        meat_dishes = season_caipu["荤菜"]
        # 优先选年龄段适配的荤菜
        priority_meat = [d for d in meat_dishes if any(p in d for p in priority_dishes)]
        if not priority_meat:
            priority_meat = meat_dishes
        # 去重：从未选过的荤菜中选
        available_meat = [d for d in priority_meat if d not in used_dishes[season]["荤菜"]]
        if not available_meat:
            used_dishes[season]["荤菜"] = []
            available_meat = priority_meat
        dish1 = random.choice(available_meat)
        used_dishes[season]["荤菜"].append(dish1)
        
        # 选素菜（优先年龄段适配）
        veg_dishes = season_caipu["素菜"]
        priority_veg = [d for d in veg_dishes if any(p in d for p in priority_dishes)]
        if not priority_veg:
            priority_veg = veg_dishes
        available_veg = [d for d in priority_veg if d not in used_dishes[season]["素菜"]]
        if not available_veg:
            used_dishes[season]["素菜"] = []
            available_veg = priority_veg
        dish2 = random.choice(available_veg)
        used_dishes[season]["素菜"].append(dish2)
    
    else:  # 荤素搭配+素菜
        # 选荤素搭配菜（优先年龄段适配）
        mix_dishes = season_caipu["荤素搭配"]
        priority_mix = [d for d in mix_dishes if any(p in d for p in priority_dishes)]
        if not priority_mix:
            priority_mix = mix_dishes
        available_mix = [d for d in priority_mix if d not in used_dishes[season]["荤素搭配"]]
        if not available_mix:
            used_dishes[season]["荤素搭配"] = []
            available_mix = priority_mix
        dish1 = random.choice(available_mix)
        used_dishes[season]["荤素搭配"].append(dish1)
        
        # 选素菜（同上）
        veg_dishes = season_caipu["素菜"]
        priority_veg = [d for d in veg_dishes if any(p in d for p in priority_dishes)]
        if not priority_veg:
            priority_veg = veg_dishes
        available_veg = [d for d in priority_veg if d not in used_dishes[season]["素菜"]]
        if not available_veg:
            used_dishes[season]["素菜"] = []
            available_veg = priority_veg
        dish2 = random.choice(available_veg)
        used_dishes[season]["素菜"].append(dish2)
    
    # 步骤3：选汤品（优先年龄段适配+去重）
    soup_dishes = season_caipu["汤品"]
    priority_soup = [d for d in soup_dishes if any(p in d for p in priority_dishes)]
    if not priority_soup:
        priority_soup = soup_dishes
    available_soup = [d for d in priority_soup if d not in used_dishes[season]["汤品"]]
    if not available_soup:
        used_dishes[season]["汤品"] = []
        available_soup = priority_soup
    soup_dish = random.choice(available_soup)
    used_dishes[season]["汤品"].append(soup_dish)
    
    # 步骤4：选水果
    fruit = random.choice(season_caipu["fruits"])
    
    # 步骤5：结构化输出（含年龄段饮食提示 + 《黄帝内经》食养原则）
    return (
        f"【{age_group}饮食】特点：{age_diet['特点']}｜禁忌：{age_diet['禁忌']}\n"
        f"  食养原则（《黄帝内经》）：顺应{season}季，五味对应五脏，食饮有节\n"
        f"  菜品组合：{combo_type}\n"
        f"  1. {dish1}\n"
        f"  2. {dish2}\n"
        f"  汤品/甜品：{soup_dish}\n"
        f"  推荐水果：{fruit}"
    )

# ====================== 主程序（调整调用逻辑 + 理念融合输出） ======================
def generate_daily_report():
    print("🎉 八字养生报告生成工具（正统古籍版）")
    print("📚 算法根基：《穷通宝鉴》《三命通会》《黄帝内经》｜核心逻辑：八字→五行→脏腑→养生\n")
    
    # 1. 输入出生信息
    BIRTH_YEAR, BIRTH_MONTH, BIRTH_DAY, BIRTH_HOUR, GENDER = input_birth_info()
    
    # 2. 计算年龄+判定年龄段
    today = datetime.now()
    age = today.year - BIRTH_YEAR
    if today.month < BIRTH_MONTH or (today.month == BIRTH_MONTH and today.day < BIRTH_DAY):
        age -= 1
    age_group = get_age_group(age)
    
    # 3. 排八字
    try:
        bazi_info = get_bazi(BIRTH_YEAR, BIRTH_MONTH, BIRTH_DAY, BIRTH_HOUR)
    except Exception as e:
        logger.error(f"八字排盘失败：{e}")
        print(f"\n❌ 排盘失败：{e}")
        return
    
    # 4. 输入报告配置
    TOTAL_DAYS, START_DATE = input_report_config()
    
    # 5. 提取核心信息
    ri_gan = bazi_info["日主天干"]
    ri_zhi = bazi_info["日主地支"]
    ri_wuxing = bazi_info["日主五行"]
    xiyong = bazi_info["喜用神"]
    jishen = bazi_info["忌神"]
    wangshuai = bazi_info["日主旺衰"]
    wangshuai_score = bazi_info["旺衰得分"]
    core_zangfu = bazi_info["核心脏腑"]
    easy_disease = bazi_info["易发病症"]
    season_health_tip = bazi_info["四季体质特点"]
    
    # 6. 输出头部（含年龄段+命理-中医核心信息）
    print("\n" + "="*85)
    print(f"【生辰八字】：{bazi_info['八字']}（{GENDER}，{age}岁/{age_group}）")
    print(f"【日主】：{ri_gan}{ri_zhi}({ri_wuxing})｜旺衰：{wangshuai}（{wangshuai_score}分）｜出生季节：{bazi_info['出生季节']}")
    print(f"【喜用神】：{xiyong}｜忌神：{jishen}")
    print(f"【核心脏腑】：{core_zangfu}｜易发病症：{easy_disease}｜体质特点：{season_health_tip}")
    
    season = CONFIG["SEASON_MONTH_MAP"][START_DATE.month]
    disease_tip = yunqi_disease(season, bazi_info["日柱"], xiyong, jishen, ri_wuxing)
    if "注意" in disease_tip:
        health_focus = disease_tip.split("｜")[0].split("注意", 1)[1]
    else:
        health_focus = easy_disease
    print(f"【健康重点】：关注{health_focus}｜生成{TOTAL_DAYS}天（{START_DATE.strftime('%Y-%m-%d')}起）")
    print("="*85)
    
    # 7. 生成每日报告
    for i in range(TOTAL_DAYS):
        dt = START_DATE + timedelta(days=i)
        try:
            day_gz = get_day_ganzhi(dt)
            season = CONFIG["SEASON_MONTH_MAP"][dt.month]
            disease_tip = yunqi_disease(season, day_gz, xiyong, jishen, ri_wuxing)
            score = score_rizhu(day_gz, xiyong, jishen)
            gan_imp, zhi_imp = impact_relation(day_gz, ri_wuxing)
            sport = sport_suggest(season, score, age)  # 传入年龄适配运动
            caipu = get_caipu(season, age)  # 传入年龄适配饮食
            
            print(f"\n【第{i+1:2d}天｜{dt.strftime('%Y-%m-%d')}｜{season}季｜日干支：{day_gz}】")
            print(f"  🌟 日主得分：{score}分｜日干影响：{gan_imp}｜日支影响：{zhi_imp}")
            print(f"  🩺 健康提示：{disease_tip}")
            print(f"  🏃 运动建议：{sport}")
            print(f"  🍲 时令养生：{caipu}")
            print("-"*80)
        except Exception as e:
            logger.error(f"生成第{i+1}天报告失败：{e}")
            print(f"\n【第{i+1:2d}天｜{dt.strftime('%Y-%m-%d')}】❌ 生成失败：{e}")
            print("-"*80)

if __name__ == "__main__":
    try:
        generate_daily_report()
        print("\n🎉 报告生成完成！（算法依据：《穷通宝鉴》《三命通会》《黄帝内经》）")
    except Exception as e:
        logger.error(f"程序运行失败：{e}")
        print(f"\n❌ 程序运行失败：{e}")
    # 重置已选菜品记录（避免多次运行重复）
    for season in used_dishes:
        for cate in used_dishes[season]:
            used_dishes[season][cate] = []
