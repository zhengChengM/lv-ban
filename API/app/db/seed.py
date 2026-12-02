"""初始化数据库并写入种子数据：python -m app.db.seed"""
import random

from app.db.session import Base, SessionLocal, engine
from app.models import (
    Admin,
    AuditLog,
    City,
    Comment,
    CouponTemplate,
    Feedback,
    Footprint,
    Goods,
    GoodsReview,
    Guide,
    GuideApplication,
    Notification,
    Order,
    OrderTimeline,
    Post,
    Setting,
    Transaction,
    User,
    UserCoupon,
    Wallet,
    WalletRecord,
    Withdrawal,
)
from app.utils import date_text, days_ago_text, money, now_text

ART = "/static/art"


def art(name: str) -> str:
    return f"{ART}/{name}.svg"


RAW_CITIES = [
    ("北京", "B", "beijing", False),
    ("成都", "C", "chengdu", True),
    ("重庆", "C", "chongqing", True),
    ("长沙", "C", "changsha", False),
    ("大理", "D", "dali", True),
    ("大连", "D", "dalian", False),
    ("广州", "G", "guangzhou", False),
    ("桂林", "G", "guilin", False),
    ("杭州", "H", "hangzhou", True),
    ("哈尔滨", "H", "haerbin", False),
    ("昆明", "K", "kunming", False),
    ("丽江", "L", "lijiang", False),
    ("南京", "N", "nanjing", False),
    ("青岛", "Q", "qingdao", False),
    ("三亚", "S", "sanya", True),
    ("上海", "S", "shanghai", False),
    ("苏州", "S", "suzhou", True),
    ("深圳", "S", "shenzhen", False),
    ("天津", "T", "tianjin", False),
    ("武汉", "W", "wuhan", False),
    ("乌鲁木齐", "W", "wulumuqi", False),
    ("厦门", "X", "xiamen", True),
    ("西安", "X", "xian", True),
    ("西宁", "X", "xining", False),
    ("扬州", "Y", "yangzhou", False),
]

GOODS_COUNTS = [12, 8, 6, 3, 5, 2, 7, 4]
GUIDE_COUNTS = [18, 12, 9, 4, 6, 3, 11, 5]
GMV_VALUES = [286400, 198200, 152600, 68400, 97200, 42800, 176300, 81200]

GUIDES = [
    {
        "id": "g_lin",
        "name": "林小满",
        "avatar": art("avatar-lin"),
        "city": "成都",
        "phone": "13900139000",
        "rating": 4.9,
        "reviews": 128,
        "years": 5,
        "orders": 326,
        "income": 12860,
        "status": "active",
        "verified": True,
        "tags": ["本地土著", "美食探店", "会拍照"],
        "slogan": "在老巷子里长大，带你吃遍成都的清晨与深夜",
        "joined_at": "2024-03-12",
        "service_count": 5,
    },
    {
        "id": "g_zhe",
        "name": "阿哲",
        "avatar": art("avatar-zhe"),
        "city": "杭州",
        "phone": "13700137000",
        "rating": 4.8,
        "reviews": 86,
        "years": 4,
        "orders": 214,
        "income": 9320,
        "status": "active",
        "verified": True,
        "tags": ["骑行", "茶文化", "人文讲解"],
        "slogan": "骑车绕西湖十三年，知道每个季节最好的那一段路",
        "joined_at": "2024-06-08",
        "service_count": 2,
    },
    {
        "id": "g_aluo",
        "name": "阿洛",
        "avatar": art("avatar-lu"),
        "city": "大理",
        "phone": "13600136000",
        "rating": 4.9,
        "reviews": 64,
        "years": 3,
        "orders": 158,
        "income": 7540,
        "status": "active",
        "verified": True,
        "tags": ["摄影跟拍", "小众路线", "本地生活"],
        "slogan": "苍山洱海之间，帮你留下真正好看的照片",
        "joined_at": "2025-01-19",
        "service_count": 3,
    },
    {
        "id": "g_su",
        "name": "苏远",
        "avatar": art("avatar-review1"),
        "city": "西安",
        "phone": "13500135000",
        "rating": 4.7,
        "reviews": 42,
        "years": 2,
        "orders": 96,
        "income": 4320,
        "status": "active",
        "verified": True,
        "tags": ["历史讲解", "城墙骑行", "夜游"],
        "slogan": "在城墙根下讲长安，把历史说成故事",
        "joined_at": "2025-04-02",
        "service_count": 2,
    },
    {
        "id": "g_wen",
        "name": "温野",
        "avatar": art("avatar-tourist"),
        "city": "厦门",
        "phone": "13300133000",
        "rating": 4.6,
        "reviews": 31,
        "years": 2,
        "orders": 74,
        "income": 3180,
        "status": "paused",
        "verified": True,
        "tags": ["海岛路线", "咖啡地图", "亲子"],
        "slogan": "带你在环岛路慢慢走，吹一整个下午的风",
        "joined_at": "2025-06-21",
        "service_count": 1,
    },
]

APPLICATIONS = [
    {
        "id": "AP20261029001",
        "name": "陈屿",
        "avatar": art("avatar-review1"),
        "phone": "18600186001",
        "city": "成都",
        "years": 3,
        "tags": ["川菜探店", "古镇路线", "会拍照"],
        "intro": "成都本地人，做餐饮行业七年，熟悉城区里大部分开了十年以上的老店。周末常带朋友走街串巷。",
        "experience": "2023 年至今累计接待 60+ 组自由行客人，擅长 2-6 人小团。",
        "submitted_at": "2026-10-29 09:12",
        "status": "pending",
        "docs": [
            {"label": "身份证人像面", "verified": True},
            {"label": "身份证国徽面", "verified": True},
            {"label": "健康证", "verified": False},
            {"label": "服务案例", "verified": True},
        ],
    },
    {
        "id": "AP20261028006",
        "name": "何一诺",
        "avatar": art("avatar-tourist"),
        "phone": "18600186002",
        "city": "杭州",
        "years": 2,
        "tags": ["茶文化", "骑行", "亲子"],
        "intro": "在龙井村长大，家里有茶园。可以带客人体验采茶与手工炒茶，也熟悉西湖周边的骑行路线。",
        "experience": "经营本地茶室三年，接待过多个亲子研学团。",
        "submitted_at": "2026-10-28 16:40",
        "status": "pending",
        "docs": [
            {"label": "身份证人像面", "verified": True},
            {"label": "身份证国徽面", "verified": True},
            {"label": "茶艺师资格证", "verified": True},
            {"label": "服务案例", "verified": False},
        ],
    },
    {
        "id": "AP20261028005",
        "name": "唐棠",
        "avatar": art("avatar-review2"),
        "phone": "18600186003",
        "city": "大理",
        "years": 4,
        "tags": ["摄影跟拍", "旅拍", "小众路线"],
        "intro": "自由摄影师，常驻大理四年。熟悉洱海沿线的光线与机位，擅长自然不摆拍的旅拍风格。",
        "experience": "累计拍摄 200+ 组旅拍，合作过三家民宿。",
        "submitted_at": "2026-10-28 11:05",
        "status": "pending",
        "docs": [
            {"label": "身份证人像面", "verified": True},
            {"label": "身份证国徽面", "verified": False},
            {"label": "摄影师资格证", "verified": True},
            {"label": "作品集", "verified": True},
        ],
    },
    {
        "id": "AP20261027009",
        "name": "周予",
        "avatar": art("avatar-lu"),
        "phone": "18600186004",
        "city": "西安",
        "years": 3,
        "tags": ["历史讲解", "博物馆", "夜游"],
        "intro": "历史系毕业，在西安做讲解六年。擅长把博物馆里的器物讲成生活现场，路线可定制。",
        "experience": "陕西历史博物馆志愿讲解 6 年，接待过 100+ 组客人。",
        "submitted_at": "2026-10-27 20:18",
        "status": "pending",
        "docs": [
            {"label": "身份证人像面", "verified": True},
            {"label": "身份证国徽面", "verified": True},
            {"label": "导游资格证", "verified": True},
            {"label": "服务案例", "verified": True},
        ],
    },
    {
        "id": "AP20261023002",
        "name": "林小满",
        "avatar": art("avatar-lin"),
        "phone": "13900139000",
        "city": "成都",
        "years": 5,
        "tags": ["本地土著", "美食探店", "会拍照"],
        "intro": "在老巷子里长大，五年地陪经验，专注成都老城与深夜食堂路线。",
        "experience": "累计服务 326 单，好评率 99.2%。",
        "submitted_at": "2026-10-23 10:20",
        "status": "approved",
        "docs": [
            {"label": "身份证人像面", "verified": True},
            {"label": "身份证国徽面", "verified": True},
            {"label": "健康证", "verified": True},
            {"label": "服务案例", "verified": True},
        ],
        "reviewer": "周予安",
        "reviewed_at": "2026-10-23 15:02",
    },
    {
        "id": "AP20261019003",
        "name": "罗晴",
        "avatar": art("avatar-review2"),
        "phone": "18600186005",
        "city": "三亚",
        "years": 1,
        "tags": ["潜水", "海岛", "旅拍"],
        "intro": "潜水教练，想提供海岛一日游服务。",
        "experience": "潜水教学两年，暂无地陪服务经验。",
        "submitted_at": "2026-10-19 09:36",
        "status": "rejected",
        "docs": [
            {"label": "身份证人像面", "verified": True},
            {"label": "身份证国徽面", "verified": True},
            {"label": "潜水教练证", "verified": True},
            {"label": "服务案例", "verified": False},
        ],
        "reviewer": "周予安",
        "reviewed_at": "2026-10-20 11:12",
        "reason": "服务案例不足，且未提供可落地的城市陪游路线，建议补充 3 条完整路线后重新提交。",
    },
]

GOODS = [
    {
        "id": "svc_1",
        "guide_id": "g_lin",
        "guide_name": "林小满",
        "title": "成都老城烟火 · 一日陪游",
        "type": "城市漫步",
        "price": 368,
        "unit": "/ 天",
        "duration": "8 小时",
        "city": "成都",
        "region": ["成都"],
        "cover": art("alley"),
        "images": [art("alley"), art("breakfast"), art("teahouse")],
        "tags": ["含本地早餐", "街巷深度", "可拍照"],
        "sold": 56,
        "rating": 4.9,
        "reviews_count": 42,
        "status": "online",
        "recommended": True,
        "created_at": "2026-03-18",
        "description": "从望平街的清晨开始，吃一碗刚出锅的豆花，顺着府南河走到老茶馆。不赶景点，只走本地人每天会走的路。",
        "includes": ["地陪讲解 8 小时", "本地早餐一份", "行程拍照 20 张", "路线规划与预约协助"],
        "excludes": ["景点门票", "交通费用", "正餐费用"],
        "rules": ["服务时间 09:00 - 18:00", "可提前 24 小时免费取消", "单次最多 6 人"],
        "notice": "行程以步行为主，请穿舒适的鞋子；雨天会调整为室内茶馆与博物馆路线。",
        "service_area": "成都 · 锦江区 / 青羊区",
        "distance": "2.4km",
    },
    {
        "id": "svc_2",
        "guide_id": "g_lin",
        "guide_name": "林小满",
        "title": "川西小环线 · 3 日私享包车",
        "type": "周边包车",
        "price": 1980,
        "unit": "/ 人",
        "duration": "3 天 2 晚",
        "city": "成都",
        "region": ["成都", "重庆"],
        "cover": art("sichuan-road"),
        "images": [art("sichuan-road"), art("snow-village")],
        "tags": ["含包车", "小团 4 人", "含住宿"],
        "sold": 23,
        "rating": 4.9,
        "reviews_count": 18,
        "status": "forced",
        "recommended": False,
        "created_at": "2026-04-02",
        "force_reason": "服务描述中包含未授权的景区门票代购信息，请修改后重新提交审核。",
        "description": "四姑娘山、丹巴藏寨、塔公草原，三天两晚的川西小环线。不赶路，把时间留给风景。",
        "includes": ["全程包车与油费", "两晚精选民宿", "地陪全程陪同", "高原应急氧气"],
        "excludes": ["餐饮费用", "景区门票", "个人消费"],
        "rules": ["4 人成团，最多 6 人", "出发前 72 小时可免费改期", "高原线路不建议 6 岁以下儿童参加"],
        "notice": "川西昼夜温差大，请准备厚外套；行程会根据天气与路况微调。",
        "service_area": "成都出发 · 川西环线",
        "distance": "3.1km",
    },
    {
        "id": "svc_3",
        "guide_id": "g_lin",
        "guide_name": "林小满",
        "title": "成都深夜食堂 · 3 小时美食漫游",
        "type": "美食探店",
        "price": 198,
        "unit": "/ 人",
        "duration": "3 小时",
        "city": "成都",
        "region": ["成都"],
        "cover": art("night-market"),
        "images": [art("night-market"), art("night-bowl")],
        "tags": ["4 家小店", "含餐食", "夜猫子"],
        "sold": 89,
        "rating": 4.8,
        "reviews_count": 67,
        "status": "online",
        "recommended": True,
        "created_at": "2026-05-11",
        "description": "从玉林路的小酒馆走到致民路的串串摊，三家本地人排队的小店，一次吃透成都的夜。",
        "includes": ["4 家小店餐食", "地陪讲解与点单", "夜宵路线规划"],
        "excludes": ["酒水费用", "往返交通"],
        "rules": ["每晚 19:00 出发", "当天 12:00 前可免费取消", "2 人起订"],
        "notice": "含辣度较高的菜品，如有忌口请提前备注。",
        "service_area": "成都 · 武侯区 / 锦江区",
        "distance": "2.4km",
    },
    {
        "id": "svc_4",
        "guide_id": "g_zhe",
        "guide_name": "阿哲",
        "title": "西湖清晨 · 骑行与茶事",
        "type": "城市漫步",
        "price": 299,
        "unit": "/ 人",
        "duration": "5 小时",
        "city": "杭州",
        "region": ["杭州"],
        "cover": art("west-lake"),
        "images": [art("west-lake"), art("teahouse")],
        "tags": ["含单车", "龙井茶席", "清晨人少"],
        "sold": 41,
        "rating": 4.8,
        "reviews_count": 33,
        "status": "online",
        "recommended": False,
        "created_at": "2026-06-07",
        "description": "六点半的苏堤几乎没有游客。骑完一圈，去龙井村喝一席早茶，听茶农讲今年的天气。",
        "includes": ["单车与头盔", "龙井茶席", "地陪讲解"],
        "excludes": ["早餐", "其他个人消费"],
        "rules": ["06:30 集合", "雨天顺延或改期", "需具备基础骑行能力"],
        "notice": "清晨湖边风大，建议带一件薄外套。",
        "service_area": "杭州 · 西湖区",
        "distance": "1.2km",
    },
    {
        "id": "svc_5",
        "guide_id": "g_aluo",
        "guide_name": "阿洛",
        "title": "大理苍山脚下 · 半日摄影跟拍",
        "type": "摄影跟拍",
        "price": 458,
        "unit": "/ 组",
        "duration": "4 小时",
        "city": "大理",
        "region": ["大理"],
        "cover": art("dali-lake"),
        "images": [art("dali-lake")],
        "tags": ["含精修 15 张", "服装建议", "日落档"],
        "sold": 18,
        "rating": 4.9,
        "reviews_count": 12,
        "status": "online",
        "recommended": False,
        "created_at": "2026-07-19",
        "description": "不摆拍，在苍山与洱海之间散步，记录你真正放松下来的样子。",
        "includes": ["4 小时跟拍", "精修 15 张", "原片全送", "路线与服装建议"],
        "excludes": ["服装租赁", "往返交通", "景点门票"],
        "rules": ["建议提前 3 天预约", "改期请提前 24 小时告知", "精修片 5 个工作日内交付"],
        "notice": "日落档光线最佳，如遇阴雨可改期。",
        "service_area": "大理 · 古城 / 洱海沿线",
        "distance": "5.6km",
    },
    {
        "id": "svc_6",
        "guide_id": "g_su",
        "guide_name": "苏远",
        "title": "西安城墙根 · 长安夜游讲解",
        "type": "人文讲解",
        "price": 328,
        "unit": "/ 人",
        "duration": "3.5 小时",
        "city": "西安",
        "region": ["西安"],
        "cover": art("old-town-sunset"),
        "images": [art("old-town-sunset"), art("night-bowl")],
        "tags": ["历史讲解", "城墙夜游"],
        "sold": 12,
        "rating": 4.7,
        "reviews_count": 8,
        "status": "pending",
        "recommended": False,
        "created_at": "2026-10-27",
        "description": "从永宁门出发，沿城墙根走到书院门，把长安的夜讲成一段可以听见的历史。",
        "includes": ["讲解 3.5 小时", "城墙门票代订", "路线手册"],
        "excludes": ["餐食", "往返交通"],
        "rules": ["每晚 18:30 出发", "小雨照常，大雨顺延"],
        "notice": "",
        "service_area": "西安 · 永宁门 / 书院门",
        "distance": "1.8km",
    },
    {
        "id": "svc_7",
        "guide_id": "g_wen",
        "guide_name": "温野",
        "title": "厦门环岛路 · 海边咖啡与日落",
        "type": "城市漫步",
        "price": 268,
        "unit": "/ 人",
        "duration": "4 小时",
        "city": "厦门",
        "region": ["厦门"],
        "cover": art("osmanthus"),
        "images": [art("osmanthus")],
        "tags": ["海边咖啡", "日落"],
        "sold": 6,
        "rating": 4.6,
        "reviews_count": 4,
        "status": "offline",
        "recommended": False,
        "created_at": "2026-08-23",
        "description": "从沙坡尾的咖啡店出发，沿着环岛路慢慢骑到黄厝，把日落留给海面。",
        "includes": ["咖啡一杯", "单车租赁", "地陪讲解"],
        "excludes": ["餐食", "往返交通"],
        "rules": ["15:00 集合", "雨天顺延"],
        "notice": "",
        "service_area": "厦门 · 环岛路",
        "distance": "4.2km",
    },
]

USER_POOL = [
    ("沈知夏", "成都", 42),
    ("一只阿圆", "成都", 31),
    ("Momo", "成都", 26),
    ("陈朝", "杭州", 18),
    ("江野", "上海", 22),
    ("顾清和", "成都", 15),
    ("许知远", "北京", 12),
    ("宋栖", "杭州", 9),
    ("唐小满", "大理", 8),
    ("白露", "厦门", 7),
    ("赵一舟", "西安", 6),
    ("林夕", "成都", 5),
    ("何一诺", "杭州", 4),
    ("温野", "厦门", 3),
    ("苏晚", "南京", 2),
    ("程野", "重庆", 1),
    ("夏至", "上海", 9),
    ("闻舟", "苏州", 7),
    ("沈砚", "南京", 6),
    ("陆遥", "成都", 5),
    ("余笙", "杭州", 4),
    ("南枝", "三亚", 3),
    ("秦川", "西安", 3),
    ("叶知秋", "北京", 2),
    ("周之", "厦门", 2),
    ("林间", "大理", 1),
]

POSTS = [
    {
        "id": "p1",
        "city": "成都",
        "author_name": "林小满",
        "author_avatar": art("avatar-lin"),
        "author_role": "地陪",
        "author_verified": True,
        "content": "清晨六点的望平街，豆花还冒着热气。带两位客人从巷口吃到巷尾，他们说，这才是成都。",
        "images": [art("alley"), art("breakfast"), art("teahouse")],
        "location": "成都 · 望平街",
        "goods_id": "svc_1",
        "likes": 128,
        "status": "published",
        "reports": 0,
        "recommended": True,
        "created_at": "2026-10-28 07:12",
    },
    {
        "id": "p2",
        "city": "杭州",
        "author_name": "阿哲",
        "author_avatar": art("avatar-zhe"),
        "author_role": "地陪",
        "author_verified": True,
        "content": "六点半的苏堤，只有扫落叶的人和骑车的人。秋天的杭州，最好的一段路在这里。",
        "images": [art("west-lake"), art("tea-field")],
        "location": "杭州 · 苏堤",
        "goods_id": "svc_4",
        "likes": 96,
        "status": "published",
        "reports": 0,
        "recommended": False,
        "created_at": "2026-10-27 19:05",
    },
    {
        "id": "p3",
        "city": "成都",
        "author_name": "沈知夏",
        "author_avatar": art("avatar-tourist"),
        "author_role": "游客",
        "author_verified": False,
        "content": "在宽窄巷子拐进一条没有名字的小巷，遇见一家只卖三种面的小店。旅行最好的部分大概就是这种意外。",
        "images": [art("alley-dusk")],
        "location": "成都 · 宽窄巷子",
        "goods_id": "",
        "likes": 54,
        "status": "pending",
        "reports": 0,
        "recommended": False,
        "created_at": "2026-10-27 20:41",
    },
    {
        "id": "p4",
        "city": "成都",
        "author_name": "林小满",
        "author_avatar": art("avatar-lin"),
        "author_role": "地陪",
        "author_verified": True,
        "content": "今晚的夜宵路线加了一个新店，老板的脑花只做九份。想吃要趁早。",
        "images": [art("night-market"), art("night-bowl")],
        "location": "成都 · 致民路",
        "goods_id": "svc_3",
        "likes": 76,
        "status": "published",
        "reports": 0,
        "recommended": False,
        "created_at": "2026-10-26 23:18",
    },
    {
        "id": "p5",
        "city": "大理",
        "author_name": "阿洛",
        "author_avatar": art("avatar-lu"),
        "author_role": "地陪",
        "author_verified": True,
        "content": "今天的日落给了十分钟的粉色，客人说这趟值了。",
        "images": [art("dali-lake"), art("osmanthus")],
        "location": "大理 · 洱海",
        "goods_id": "svc_5",
        "likes": 61,
        "status": "pending",
        "reports": 0,
        "recommended": False,
        "created_at": "2026-10-26 18:52",
    },
    {
        "id": "p6",
        "city": "杭州",
        "author_name": "阿哲",
        "author_avatar": art("avatar-zhe"),
        "author_role": "地陪",
        "author_verified": True,
        "content": "满觉陇的桂花开了，骑车经过的时候整条路都是甜的。这周带了两组客人去，都被香到了。",
        "images": [art("osmanthus")],
        "location": "杭州 · 满觉陇",
        "goods_id": "",
        "likes": 38,
        "status": "hidden",
        "reports": 2,
        "report_reason": "被举报涉嫌为自己商品引流，评论中含外部联系方式",
        "recommended": False,
        "created_at": "2026-10-25 16:20",
    },
    {
        "id": "p7",
        "city": "西安",
        "author_name": "苏远",
        "author_avatar": art("avatar-review1"),
        "author_role": "地陪",
        "author_verified": True,
        "content": "城墙根下的秋天，银杏落了一地。今晚的夜游路线会从永宁门走到书院门。",
        "images": [art("old-town-sunset"), art("night-bowl")],
        "location": "西安 · 永宁门",
        "goods_id": "svc_6",
        "likes": 22,
        "status": "pending",
        "reports": 0,
        "recommended": False,
        "created_at": "2026-10-29 08:40",
    },
    {
        "id": "p8",
        "city": "厦门",
        "author_name": "温野",
        "author_avatar": art("avatar-tourist"),
        "author_role": "地陪",
        "author_verified": True,
        "content": "环岛路的日落今天格外好看，海风有点凉。",
        "images": [art("osmanthus")],
        "location": "厦门 · 黄厝",
        "goods_id": "svc_7",
        "likes": 9,
        "status": "pending",
        "reports": 1,
        "report_reason": "图片与文字内容不相关，疑似搬运",
        "recommended": False,
        "created_at": "2026-10-28 18:10",
    },
    {
        "id": "p9",
        "city": "成都",
        "author_name": "一只阿圆",
        "author_avatar": art("avatar-review1"),
        "author_role": "游客",
        "author_verified": False,
        "content": "跟着小满的路线走了一天，豆花、蛋烘糕、糖油果子，吃到走不动。",
        "images": [art("breakfast"), art("teahouse"), art("alley")],
        "location": "成都 · 望平街",
        "goods_id": "svc_1",
        "likes": 43,
        "status": "published",
        "reports": 0,
        "recommended": False,
        "created_at": "2026-10-28 21:32",
    },
    {
        "id": "p10",
        "city": "大理",
        "author_name": "Momo",
        "author_avatar": art("avatar-review2"),
        "author_role": "游客",
        "author_verified": False,
        "content": "苍山脚下的风把云吹开了，阿洛帮我们拍了很多照片。",
        "images": [art("dali-lake")],
        "location": "大理 · 古城",
        "goods_id": "svc_5",
        "likes": 17,
        "status": "published",
        "reports": 0,
        "recommended": False,
        "created_at": "2026-10-24 17:05",
    },
]

COMMENTS = [
    ("c1", "p1", "", "", "一只阿圆", art("avatar-review1"), "上次就是跟着这条路线走的，豆花真的绝！", "2026-10-28 08:02"),
    ("c1r1", "p1", "c1", "一只阿圆", "林小满", art("avatar-lin"), "下次来带你去看更local的早市～", "2026-10-28 08:20"),
    ("c2", "p1", "", "", "Momo", art("avatar-review2"), "请问带小朋友合适吗？", "2026-10-28 09:15"),
    ("c3", "p3", "", "", "林小满", art("avatar-lin"), "这家是不是在奎星楼附近？我也常去。", "2026-10-27 21:10"),
    ("c4", "p6", "", "", "Momo", art("avatar-review2"), "桂花味的秋天太好闻了。", "2026-10-25 17:02"),
    ("c5", "p6", "", "", "白露", art("avatar-tourist"), "求具体路线！", "2026-10-25 18:40"),
    ("c6", "p6", "c5", "白露", "阿哲", art("avatar-zhe"), "从满觉陇到九溪，走下来大概两小时。", "2026-10-25 19:05"),
    ("c7", "p7", "", "", "秦川", art("avatar-review2"), "今晚还有名额吗？", "2026-10-29 09:05"),
    ("c8", "p9", "", "", "沈知夏", art("avatar-tourist"), "糖油果子是真的香。", "2026-10-28 22:01"),
    ("c9", "p9", "", "", "林小满", art("avatar-lin"), "下次带你去吃另一家。", "2026-10-28 22:12"),
    ("c10", "p9", "", "", "Momo", art("avatar-review2"), "已经存图准备抄作业了。", "2026-10-28 22:30"),
    ("c11", "p9", "", "", "白露", art("avatar-tourist"), "请问一天走得完吗？", "2026-10-28 23:02"),
]

BASE_ORDERS = [
    {
        "id": "LB202610280012",
        "goods_id": "svc_1",
        "status": 1,
        "amount": 368,
        "people": 2,
        "channel": "微信支付",
        "created_at": "2026-10-28 09:12",
        "appoint_date": "2026-11-02",
        "tourist": 0,
        "note": "希望多走一些老巷子，想吃本地人常去的小店，不太想逛热门景点。",
        "address": "成都市锦江区望平街 12 号",
    },
    {
        "id": "LB202610270008",
        "goods_id": "svc_3",
        "status": 2,
        "amount": 396,
        "people": 2,
        "channel": "支付宝",
        "created_at": "2026-10-27 21:03",
        "appoint_date": "2026-10-28",
        "tourist": 0,
        "note": "一位不吃香菜，另一位可以吃辣。",
        "address": "成都市武侯区玉林西路",
    },
    {
        "id": "LB202610230021",
        "goods_id": "svc_2",
        "status": 3,
        "amount": 7920,
        "people": 4,
        "channel": "微信支付",
        "created_at": "2026-10-23 10:26",
        "appoint_date": "2026-10-24",
        "tourist": 5,
        "note": "想拍星空，希望能安排一晚住在光污染少的地方。",
        "address": "成都市武侯区集合出发",
    },
    {
        "id": "LB202610180006",
        "goods_id": "svc_1",
        "status": 4,
        "amount": 368,
        "people": 1,
        "channel": "微信支付",
        "created_at": "2026-10-18 15:40",
        "appoint_date": "2026-10-19",
        "tourist": 6,
        "note": "",
        "address": "成都市锦江区望平街 12 号",
        "rating": 5,
    },
    {
        "id": "LB202610280015",
        "goods_id": "svc_3",
        "status": 0,
        "amount": 198,
        "people": 1,
        "channel": "微信支付",
        "created_at": "2026-10-28 10:05",
        "appoint_date": "2026-11-05",
        "tourist": 4,
        "note": "想多尝试几家串串。",
        "address": "成都市武侯区玉林西路",
    },
    {
        "id": "LB202610210003",
        "goods_id": "svc_4",
        "status": 5,
        "amount": 598,
        "people": 2,
        "channel": "支付宝",
        "created_at": "2026-10-21 11:12",
        "appoint_date": "2026-10-25",
        "tourist": 7,
        "note": "",
        "address": "杭州市西湖区苏堤",
    },
]

BASE_WALLET_RECORDS = [
    ("w1", "income", "订单分佣 · 成都老城烟火", 294.4, "2026-10-27 18:20", "LB202610180006", ""),
    ("w2", "expense", "提现到支付宝", -1200, "2026-10-26 10:12", "", "已到账"),
    ("w3", "income", "订单分佣 · 川西小环线", 1584, "2026-10-26 19:05", "LB202610230021", ""),
    ("w4", "income", "订单分佣 · 成都深夜食堂", 158.4, "2026-10-24 22:40", "LB202610270008", ""),
    ("w5", "expense", "提现到银行卡", -800, "2026-10-20 09:36", "", "已到账"),
]

WITHDRAWALS = [
    ("WD20261029003", "g_lin", 3200, "支付宝", "139****9000", "2026-10-29 09:02", "pending", "", ""),
    ("WD20261028007", "g_aluo", 1800, "银行卡", "6217****3382", "2026-10-28 16:35", "pending", "", ""),
    ("WD20261028004", "g_zhe", 960, "支付宝", "137****7000", "2026-10-28 10:12", "pending", "", ""),
    ("WD20261027002", "g_su", 1200, "银行卡", "6228****9910", "2026-10-27 14:20", "approved", "2026-10-27 15:02", ""),
    ("WD20261026008", "g_lin", 800, "支付宝", "139****9000", "2026-10-26 09:36", "approved", "2026-10-26 10:11", ""),
    (
        "WD20261024003",
        "g_wen",
        600,
        "银行卡",
        "6217****2210",
        "2026-10-24 11:48",
        "rejected",
        "2026-10-24 13:20",
        "收款账户姓名与实名信息不一致，请更新账户后重新申请。",
    ),
    ("WD20261021006", "g_aluo", 1500, "支付宝", "136****6000", "2026-10-21 17:05", "approved", "2026-10-21 18:00", ""),
]

TRANSACTIONS = [
    ("TX20261028010", "income", "订单分佣 · 成都老城烟火", 55.2, "LB202610280012", "2026-10-28 09:14", 3268.5),
    ("TX20261027009", "income", "订单分佣 · 成都深夜食堂", 59.4, "LB202610270008", "2026-10-27 21:05", 3213.3),
    ("TX20261027008", "expense", "提现打款 · 阿洛", -1500, "WD20261021006", "2026-10-27 18:00", 3153.9),
    ("TX20261026007", "income", "订单分佣 · 川西小环线", 1188, "LB202610230021", "2026-10-26 18:32", 4653.9),
    ("TX20261026006", "expense", "提现打款 · 林小满", -800, "WD20261026008", "2026-10-26 10:11", 3465.9),
    ("TX20261024005", "income", "订单分佣 · 大理摄影跟拍", 68.7, "LB202610240001", "2026-10-24 18:20", 4265.9),
    ("TX20261023004", "income", "订单分佣 · 西湖骑行", 44.85, "LB202610230002", "2026-10-23 12:10", 4197.2),
    ("TX20261022003", "expense", "提现打款 · 苏远", -1200, "WD20261027002", "2026-10-22 15:02", 4152.35),
    ("TX20261021002", "income", "订单分佣 · 西安夜游", 49.2, "LB202610210001", "2026-10-21 20:40", 5352.35),
    ("TX20261020001", "income", "订单分佣 · 成都老城烟火", 55.2, "LB202610180006", "2026-10-20 09:12", 5303.15),
]


def build_timeline(order: dict) -> list:
    """按订单状态回放进度节点。"""
    tourist_name = order["tourist_name"]
    guide_name = order["guide_name"]
    created = order["created_at"]
    base = [
        {"label": "订单创建", "time": created, "operator": f"游客 · {tourist_name}"},
    ]
    status = order["status"]
    if status == 5:
        base.append({"label": "订单取消", "time": created[:11] + "11:30", "operator": f"游客 · {tourist_name}"})
        return base
    if status >= 1:
        base.append({"label": "支付成功", "time": created, "operator": order["channel"]})
        base.append({"label": "地陪已确认", "time": created, "operator": f"地陪 · {guide_name}"})
    if status >= 2:
        base.append({"label": "开始服务", "time": f"{order['appoint_date']} 09:05", "operator": f"地陪 · {guide_name}"})
    if status >= 3:
        base.append({"label": "服务结束", "time": f"{order['appoint_date']} 17:40", "operator": f"地陪 · {guide_name}"})
    if status == 4:
        base.append({"label": "评价完成", "time": f"{order['appoint_date']} 20:12", "operator": f"游客 · {tourist_name}"})
    return base


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(User).count():
            print("数据库已有数据，跳过初始化。")
            return

        # 城市
        for index, (name, letter, pinyin, hot) in enumerate(RAW_CITIES):
            db.add(
                City(
                    id=f"city_{pinyin}",
                    name=name,
                    letter=letter,
                    pinyin=pinyin,
                    hot=hot,
                    online=hot or index % 3 == 0,
                    sort=index + 1,
                    goods_count=GOODS_COUNTS[index % 8],
                    guide_count=GUIDE_COUNTS[index % 8],
                    gmv=GMV_VALUES[index % 8],
                )
            )

        # 管理员
        db.add(
            Admin(
                id="admin_1",
                phone="18600186000",
                name="周予安",
                role="平台运营负责人",
                role_key="super",
                avatar=art("avatar-review2"),
                status="normal",
                created_at="2025-12-01 09:00",
            )
        )

        # 地陪
        for item in GUIDES:
            db.add(Guide(**item))

        # 用户
        rnd = random.Random(20261029)
        users: list[User] = []
        for index, (name, city, order_count) in enumerate(USER_POOL):
            avatar = art(["avatar-tourist", "avatar-review1", "avatar-review2"][index % 3])
            registered = days_ago_text(110 - int(index * 3.8), 10, 20)
            user = User(
                id=f"u_{1001 + index}",
                phone="13800138000" if index == 0 else f"138{index:04d}{1000 + index:04d}",
                name=name,
                avatar=avatar,
                gender="女" if index % 2 == 0 else "男",
                role="tourist",
                city=city,
                level="资深旅行者" if order_count > 20 else "常旅客" if order_count > 8 else "新用户",
                status="disabled" if index == 12 else "normal",
                badge="旅行者",
                bio="喜欢在陌生城市散步的人",
                registered_at=registered,
                last_active=days_ago_text(rnd.randint(0, 5), 9, 15),
                order_count=order_count,
                spent=money(order_count * (180 + rnd.randint(0, 380))),
            )
            db.add(user)
            users.append(user)

        # 地陪登录账号（APP 切换地陪角色时使用）
        guide_user = User(
            id="u_guide_lin",
            phone="13900139000",
            name="林小满",
            avatar=art("avatar-lin"),
            gender="女",
            role="guide",
            city="成都",
            level="认证地陪",
            status="normal",
            badge="认证地陪",
            bio="成都土著 · 5 年地陪 · 在老巷子里长大",
            guide_id="g_lin",
            registered_at="2024-03-12 10:00",
            last_active=now_text(),
            order_count=326,
            spent=0,
        )
        db.add(guide_user)

        # 入驻申请
        for item in APPLICATIONS:
            db.add(GuideApplication(**{**{"reviewer": "", "reviewed_at": "", "reason": "", "user_id": None}, **item}))

        # 商品
        for item in GOODS:
            db.add(Goods(**item))

        # 商品评价
        for rid, name, avatar, rating, content, created, tags in [
            (
                "r1",
                "一只阿圆",
                art("avatar-review1"),
                5,
                "小满带我们走了很多攻略上没有的巷子，早餐的豆花到现在还记得。全程不赶，很舒服。",
                "2026-10-20 18:12",
                ["讲解专业", "行程贴心"],
            ),
            (
                "r2",
                "Momo",
                art("avatar-review2"),
                5,
                "临时改了路线也很配合，帮我们约到了很难排的茶馆。拍照也好看，超出预期。",
                "2026-10-11 09:40",
                ["响应及时", "会拍照"],
            ),
        ]:
            db.add(
                GoodsReview(
                    id=rid,
                    goods_id="svc_1",
                    user_id="",
                    name=name,
                    avatar=avatar,
                    rating=rating,
                    content=content,
                    tags=tags,
                    reply="谢谢喜欢，下次来成都再带你走另一条巷子～" if rid == "r1" else "",
                    replied_at="2026-10-21 09:00" if rid == "r1" else "",
                    created_at=created,
                )
            )

        # 社区动态
        for item in POSTS:
            db.add(Post(user_id="", comment_count=0, **item))

        for cid, post_id, parent_id, reply_to, user_name, avatar, content, created in COMMENTS:
            db.add(
                Comment(
                    id=cid,
                    post_id=post_id,
                    parent_id=parent_id or None,
                    reply_to=reply_to,
                    user_name=user_name,
                    user_avatar=avatar,
                    content=content,
                    created_at=created,
                )
            )

        db.flush()
        for post in db.query(Post).all():
            post.comment_count = db.query(Comment).filter(Comment.post_id == post.id).count()

        # 订单：基础 6 条 + 生成 90 条
        goods_map = {item["id"]: item for item in GOODS}
        guide_map = {item["id"]: item for item in GUIDES}
        tourist_pool = [users[i] for i in (0, 3, 4, 5, 6, 7, 8, 9, 10, 11)]

        def add_order(payload: dict) -> None:
            goods = goods_map[payload["goods_id"]]
            guide = guide_map[goods["guide_id"]]
            tourist = tourist_pool[payload["tourist"]]
            order = Order(
                id=payload["id"],
                user_id=tourist.id,
                goods_id=goods["id"],
                guide_id=guide["id"],
                guide_name=guide["name"],
                guide_avatar=guide["avatar"],
                guide_phone=guide["phone"],
                tourist_name=tourist.name,
                tourist_avatar=tourist.avatar,
                tourist_phone=tourist.phone,
                title=goods["title"],
                cover=goods["cover"],
                type=goods["type"],
                city=goods["city"],
                unit=goods["unit"],
                amount=payload["amount"],
                people=payload["people"],
                status=payload["status"],
                channel=payload["channel"],
                note=payload.get("note", ""),
                appoint_date=payload["appoint_date"],
                address=payload.get("address", goods["service_area"]),
                rating=payload.get("rating"),
                review=payload.get("review", ""),
                reviewed=payload.get("rating") is not None,
                created_at=payload["created_at"],
            )
            db.add(order)
            meta = {
                "tourist_name": tourist.name,
                "guide_name": guide["name"],
                "created_at": order.created_at,
                "appoint_date": order.appoint_date,
                "channel": order.channel,
                "status": order.status,
            }
            for node in build_timeline(meta):
                db.add(OrderTimeline(order_id=order.id, **node))

        for item in BASE_ORDERS:
            add_order(item)

        goods_ids = list(goods_map.keys())
        channels = ["微信支付", "支付宝"]
        for index in range(90):
            days_ago = rnd.randint(0, 61)
            roll = rnd.random()
            if days_ago == 0:
                status = 0 if roll < 0.34 else 1 if roll < 0.68 else 2
            elif days_ago <= 2:
                status = 2 if roll < 0.4 else 1 if roll < 0.68 else 3
            elif days_ago <= 9:
                status = 4 if roll < 0.5 else 3 if roll < 0.74 else 5
            else:
                status = 4 if roll < 0.84 else 3 if roll < 0.92 else 5

            goods = goods_map[rnd.choice(goods_ids)]
            people = 1 + rnd.randint(0, 2) if goods["unit"] == "/ 人" else 1 + rnd.randint(0, 1)
            amount = money(goods["price"] * people) if goods["unit"] == "/ 人" else goods["price"]
            # 待支付订单保持「刚刚创建」，避免被超时自动取消任务立即清理
            created = (
                now_text()
                if status == 0
                else days_ago_text(days_ago, 8 + rnd.randint(0, 11), rnd.randint(0, 59))
            )
            appoint = date_text(days_ago - (2 + rnd.randint(0, 6)))
            order_id = f"LB{created[:10].replace('-', '')}{1000 + index:04d}"
            payload = {
                "id": order_id,
                "goods_id": goods["id"],
                "status": status,
                "amount": amount,
                "people": people,
                "channel": rnd.choice(channels),
                "created_at": created,
                "appoint_date": appoint,
                "tourist": rnd.randint(0, len(tourist_pool) - 1),
                "note": "",
                "rating": (5 if rnd.random() > 0.22 else 4) if status == 4 else None,
            }
            add_order(payload)

        # 钱包
        wallet_balance = {
            "g_lin": (3268.5, 500, 12860),
            "g_zhe": (1920.0, 0, 9320),
            "g_aluo": (2140.0, 0, 7540),
            "g_su": (860.0, 0, 4320),
            "g_wen": (420.0, 0, 3180),
        }
        for guide_id, (balance, frozen, total) in wallet_balance.items():
            db.add(
                Wallet(
                    guide_id=guide_id,
                    balance=balance,
                    frozen=frozen,
                    total_income=total,
                    withdraw_min=50,
                )
            )

        for rid, rtype, title, amount, created, order_id, status in BASE_WALLET_RECORDS:
            db.add(
                WalletRecord(
                    id=rid,
                    guide_id="g_lin",
                    type=rtype,
                    title=title,
                    amount=amount,
                    order_id=order_id,
                    status=status,
                    created_at=created,
                )
            )

        # 提现
        for wid, guide_id, amount, account, account_no, applied_at, status, handled_at, reason in WITHDRAWALS:
            guide = guide_map[guide_id]
            db.add(
                Withdrawal(
                    id=wid,
                    guide_id=guide_id,
                    guide_name=guide["name"],
                    avatar=guide["avatar"],
                    amount=amount,
                    account=account,
                    account_no=account_no,
                    applied_at=applied_at,
                    status=status,
                    handled_at=handled_at,
                    reason=reason,
                )
            )

        # 平台流水
        for tid, ttype, title, amount, order_id, time, balance in TRANSACTIONS:
            db.add(
                Transaction(
                    id=tid,
                    type=ttype,
                    title=title,
                    amount=amount,
                    order_id=order_id,
                    time=time,
                    balance=balance,
                )
            )

        # 通知
        db.add_all(
            [
                Notification(
                    id="n1",
                    type="audit",
                    audience="admin",
                    title="4 位地陪提交入驻资料",
                    description="陈屿、何一诺、唐棠、周予 等待审核",
                    time="2026-10-29 09:12",
                    read=False,
                    link="/guides/audit",
                ),
                Notification(
                    id="n2",
                    type="finance",
                    audience="admin",
                    title="3 笔提现待处理",
                    description="累计 ¥5,960.00，请在 24 小时内完成打款",
                    time="2026-10-29 09:02",
                    read=False,
                    link="/finance/withdrawals",
                ),
                Notification(
                    id="n3",
                    type="content",
                    audience="admin",
                    title="社区有 4 条内容待审核",
                    description="其中 1 条被举报涉嫌引流",
                    time="2026-10-29 08:40",
                    read=True,
                    link="/community",
                ),
                Notification(
                    id="n4",
                    type="order",
                    audience="user",
                    user_id="u_1001",
                    title="服务已完成，去评价吧",
                    description="成都深夜食堂 · 3 小时美食漫游",
                    time="2026-10-28 20:30",
                    read=False,
                    link="/pages/order/index",
                ),
                Notification(
                    id="n5",
                    type="order",
                    audience="user",
                    user_id="u_1001",
                    title="订单支付成功",
                    description="成都老城烟火 · 一日陪游 · 等待地陪开始服务",
                    time="2026-10-27 09:12",
                    read=True,
                    link="/pages/order/index",
                ),
                Notification(
                    id="n6",
                    type="finance",
                    audience="user",
                    user_id="u_guide_lin",
                    title="提现已到账",
                    description="¥1,200.00 已打款至支付宝",
                    time="2026-10-26 15:40",
                    read=False,
                    link="/pages/mine/wallet",
                ),
            ]
        )

        # 优惠券模板与演示领取记录
        db.add_all(
            [
                CouponTemplate(
                    id="cp_new20",
                    name="新人立减 20 元",
                    type="fixed",
                    value=20,
                    min_amount=99,
                    total=1000,
                    claimed=1,
                    per_user_limit=1,
                    start_at="2026-11-01",
                    end_at="2026-12-31",
                    status="active",
                    description="首次下单可用，满 99 元减 20 元",
                    created_at="2026-11-01 10:00",
                ),
                CouponTemplate(
                    id="cp_weekend88",
                    name="周末出行 8.8 折",
                    type="percent",
                    value=88,
                    min_amount=200,
                    total=500,
                    claimed=1,
                    per_user_limit=2,
                    start_at="2026-11-01",
                    end_at="2026-12-31",
                    status="active",
                    description="周六周日下单享 8.8 折，单笔最高按订单金额抵扣",
                    created_at="2026-11-01 10:05",
                ),
                CouponTemplate(
                    id="cp_city30",
                    name="城市漫游满 299 减 30",
                    type="fixed",
                    value=30,
                    min_amount=299,
                    total=300,
                    claimed=0,
                    per_user_limit=1,
                    start_at="2026-11-01",
                    end_at="2027-01-31",
                    status="active",
                    description="全场城市漫步类商品可用",
                    created_at="2026-11-01 10:10",
                ),
            ]
        )
        db.add_all(
            [
                UserCoupon(
                    id="uc_seed1",
                    template_id="cp_new20",
                    user_id="u_1001",
                    status="unused",
                    received_at="2026-11-01 10:30",
                ),
                UserCoupon(
                    id="uc_seed2",
                    template_id="cp_weekend88",
                    user_id="u_1001",
                    status="unused",
                    received_at="2026-11-02 09:00",
                ),
            ]
        )

        # 客服工单与浏览足迹
        db.add_all(
            [
                Feedback(
                    id="fb_1",
                    user_id="u_1001",
                    name="沈知夏",
                    contact="13800138000",
                    content="希望增加多日行程的打包优惠，另外想问一下发票怎么开？",
                    status="pending",
                    created_at="2026-11-02 14:20",
                ),
                Feedback(
                    id="fb_2",
                    user_id="u_1001",
                    name="沈知夏",
                    contact="13800138000",
                    content="改期之后地陪好像没有收到提醒，麻烦帮忙确认一下。",
                    reply="已修复并补发提醒，感谢你的反馈～",
                    status="replied",
                    created_at="2026-11-01 09:15",
                    handled_at="2026-11-01 16:00",
                ),
                Footprint(user_id="u_1001", goods_id="svc_1", viewed_at="2026-11-02 20:10"),
                Footprint(user_id="u_1001", goods_id="svc_3", viewed_at="2026-11-02 18:40"),
                Footprint(user_id="u_1001", goods_id="svc_4", viewed_at="2026-11-01 11:30"),
            ]
        )

        # 平台配置
        db.add(
            Setting(
                id=1,
                platform_name="旅伴",
                slogan="和本地人一起旅行",
                service_phone="400-820-2026",
                service_email="service@lvban.cn",
                commission_rate=15,
                withdraw_min=50,
                withdraw_cycle="T+1",
                auto_cancel_minutes=30,
                review_sla_hours=24,
                notify_audit=True,
                notify_withdraw=True,
                notify_report=True,
                notify_weekly=False,
            )
        )

        db.commit()
        print("种子数据写入完成。")
    finally:
        db.close()


if __name__ == "__main__":
    import sys

    if "--reset" in sys.argv:
        Base.metadata.drop_all(bind=engine)
        print("已清空数据库表。")
    seed()
