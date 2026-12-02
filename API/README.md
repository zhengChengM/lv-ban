# 旅伴 · 完整使用文档

「旅伴」是一个城市地陪预约平台，包含 **服务端 API**、**PC 运营中台**、**APP 移动端** 三部分。本文档覆盖环境准备、启动步骤、测试账号、完整体验路径与常见问题。

- 服务端：Python 3.12 + FastAPI + SQLAlchemy 2.0 + SQLite
- PC 中台：Vue 3 + Vite（端口 5180）
- APP 移动端：uni-app H5（端口 5175）
- 数据库：单文件 SQLite（`API/data/lvban.db`），首次启动自动建表并写入演示数据
- 鉴权：JWT Bearer Token，用户与管理员两套身份，有效期 7 天

---

## 一、30 秒快速开始

如果只想先把系统跑起来看效果：

1. 双击项目根目录下的 `start-all.bat`（与 `API` / `PC` / `APP` 同级）
2. 等待约 15 秒，会自动打开三个浏览器标签页
3. 用下面任一账号登录

| 端 | 地址 | 账号 | 验证码 |
| --- | --- | --- | --- |
| PC 运营中台 | <http://localhost:5180> | `18600186000` | `123456` |
| APP 移动端 | <http://localhost:5175> | `13800138000`（游客）<br>`13900139000`（地陪） | `123456` |
| 接口文档 | <http://127.0.0.1:8000/docs> | 无需登录 | — |

详细说明见后续章节。

---

## 二、目录结构

```
旅伴/
├── start-all.bat            # 一键启动三端
├── start-api.bat            # 只启动后端
├── start-pc.bat             # 只启动 PC 中台
├── start-app.bat            # 只启动 APP 移动端
├── reset-db.bat             # 重置演示数据库
├── API/                     # 服务端（本文档所在目录）
│   ├── app/
│   │   ├── main.py          # FastAPI 入口：异常处理、静态资源、启动建表播种
│   │   ├── models.py        # 22 张数据表
│   │   ├── schemas.py       # 请求体校验模型
│   │   ├── services.py      # 订单号生成、分佣结算、审计日志
│   │   ├── api/
│   │   │   ├── auth.py      # 用户 / 管理员登录
│   │   │   ├── client.py    # C 端接口（APP 使用）
│   │   │   ├── admin.py     # B 端接口（PC 中台使用）
│   │   │   └── serialize.py # 统一出参序列化
│   │   ├── core/            # 配置、JWT、统一响应
│   │   └── db/              # 会话管理与种子数据
│   ├── static/art/          # 演示图片（SVG）
│   ├── uploads/             # 用户上传的图片
│   ├── data/lvban.db        # SQLite 数据库
│   ├── .runtime/python/     # 内置便携版 Python 3.12（免安装）
│   ├── .env.development     # 开发环境配置
│   ├── requirements.txt
│   └── run.py               # 本地启动脚本（带热重载）
├── PC/                      # PC 运营中台（Vue 3 + Vite）
└── APP/                     # APP 移动端（uni-app）
```

---

## 三、环境准备

### 方式 A：使用内置便携版 Python（推荐，免安装）

`API\.runtime\python\` 已内置 Python 3.12 与全部依赖，**无需任何安装**。启动脚本会自动优先使用它。

### 方式 B：使用系统 Python 3.10+

```powershell
cd C:\Users\Administrator\Desktop\旅伴\API
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
python run.py
```

### 前端依赖

PC 与 APP 需要 Node.js 18+。首次运行前安装依赖：

```powershell
cd C:\Users\Administrator\Desktop\旅伴\PC  ; npm install
cd C:\Users\Administrator\Desktop\旅伴\APP ; npm install
```

> 启动脚本检测到缺少 `node_modules` 时会自动执行 `npm install`，也可手动提前安装。

---

## 四、启动步骤

### 4.1 一键启动（推荐）

双击项目根目录下的 **`start-all.bat`**（与 `API` / `PC` / `APP` 同级）。

脚本会依次完成：

1. 检查并释放 8000 / 5180 / 5175 端口上的残留进程
2. 打开三个独立窗口，分别启动后端、PC 中台、APP 移动端
3. 等待服务就绪后，自动打开三个浏览器标签页

| 脚本 | 作用 |
| --- | --- |
| `start-all.bat` | 一键启动全部三个服务并打开浏览器 |
| `start-api.bat` | 只启动后端（8000） |
| `start-pc.bat` | 只启动 PC 中台（5180），缺依赖自动安装 |
| `start-app.bat` | 只启动 APP 移动端 H5（5175），缺依赖自动安装 |
| `reset-db.bat` | 清空数据库并重写演示数据（需输入 Y 二次确认） |

脚本均位于项目根目录（三端之外），以自身所在目录为基准定位 `API` / `PC` / `APP`，可双击，也可在任意路径下调用。**关闭对应窗口即停止该服务。**

### 4.2 分步启动（手动命令）

建议按 **后端 → PC 中台 → APP 移动端** 的顺序，每个服务单独开一个终端窗口。

**第一步：启动后端（端口 8000）**

```powershell
cd C:\Users\Administrator\Desktop\旅伴\API
.\.runtime\python\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

看到 `Application startup complete` 与 `Uvicorn running on http://127.0.0.1:8000` 即成功。
首次启动会打印「种子数据写入完成」，之后启动打印「数据库已有数据，跳过初始化」。

**第二步：启动 PC 运营中台（端口 5180）**

```powershell
cd C:\Users\Administrator\Desktop\旅伴\PC
npm run dev
```

浏览器访问 **<http://localhost:5180>**（必须用 `localhost`，不要用 `127.0.0.1`）。

> PC 端通过 Vite 代理把 `/api`、`/static`、`/uploads` 转发到 `http://127.0.0.1:8000`，无需额外配置 CORS。

**第三步：启动 APP 移动端 H5（端口 5175）**

```powershell
cd C:\Users\Administrator\Desktop\旅伴\APP
npm run dev:h5
```

浏览器访问 **<http://localhost:5175>**，建议开启开发者工具的「手机预览」模式（iPhone 尺寸）查看。

> APP 端直接请求 `http://127.0.0.1:8000`（可通过环境变量 `VITE_API_BASE` 修改），后端已开启 CORS。

### 4.3 验证启动是否成功

逐项对照下表，全部通过即可开始使用：

| 检查项 | 预期结果 |
| --- | --- |
| 打开 <http://127.0.0.1:8000/> | 返回 `{"health":"ok", ...}` |
| 打开 <http://127.0.0.1:8000/docs> | 显示 Swagger 接口文档 |
| 打开 <http://localhost:5180> | 显示 PC 登录页 |
| 打开 <http://localhost:5175> | 显示 APP 首页（城市列表、地陪推荐） |
| PC 登录后进入数据概览 | GMV、订单数等指标有数值，不是空白 |

命令行快速探测（可选）：

```powershell
Invoke-WebRequest http://127.0.0.1:8000/ -UseBasicParsing | Select-Object StatusCode
```

### 4.4 打包（可选）

```powershell
cd C:\Users\Administrator\Desktop\旅伴\PC  ; npm run build      # 产物 PC/dist/
cd C:\Users\Administrator\Desktop\旅伴\APP ; npm run build:h5   # 产物 APP/dist/build/h5/
```

### 4.5 重置演示数据

双击项目根目录下的 **`reset-db.bat`**，按提示输入 `Y` 确认。它会清空全部数据表并重新写入种子数据，订单、审核、提现记录全部复位。

等价命令行写法（先停止后端）：

```powershell
cd C:\Users\Administrator\Desktop\旅伴\API
.\.runtime\python\python.exe -m app.db.seed --reset
```

完成后重新启动后端即可。

### 4.6 停止服务

- 一键启动：直接关闭对应的三个命令行窗口
- 分步启动：在对应终端按 `Ctrl + C`
- 强制释放端口（PowerShell）：

```powershell
foreach ($p in 8000, 5180, 5175) {
  Get-NetTCPConnection -LocalPort $p -State Listen -ErrorAction SilentlyContinue |
    Select-Object -ExpandProperty OwningProcess -Unique |
    ForEach-Object { Stop-Process -Id $_ -Force }
}
```

---

## 五、测试账号

验证码统一为演示码 **`123456`**（由 `.env.development` 的 `DEMO_SMS_CODE` 控制）。演示环境下任意手机号配该验证码都能登录，未注册的手机号会自动创建新账号。

| 端 | 角色 | 手机号 | 验证码 | 说明 |
| --- | --- | --- | --- | --- |
| PC 中台 | 平台管理员 | `18600186000` | `123456` | 周予安（平台运营负责人），登录页已预填手机号 |
| APP | 游客 | `13800138000` | `123456` | 沈知夏，已有多笔历史订单，可走完整下单流程 |
| APP | 地陪 | `13900139000` | `123456` | 林小满（guideId `g_lin`），可用钱包、提现、发布服务 |

### 5.1 各角色能做什么

| 角色 | 可访问 | 典型操作 |
| --- | --- | --- |
| 平台管理员 | PC 全部页面 | 看板、订单管理、地陪审核、商品审核、社区审核、提现打款、城市与系统配置 |
| 游客 | APP 首页、城市、地陪、商品、下单、订单、社区、我的 | 浏览 → 预约 → 支付 → 查看订单时间线 → 评价 |
| 地陪 | 游客全部页面 + 钱包 / 我的服务 / 入驻状态 | 查看收入与流水、申请提现、发布或编辑服务 |

### 5.2 登录说明

- 手机号未注册时会**自动创建账号**，无需单独注册。
- 管理员手机号必须已开通运营权限（种子数据中仅 `18600186000`），否则提示「该手机号未开通运营权限」。
- Token 存在浏览器本地存储，键名 `lvban_token`（PC 在 `localStorage`，APP 在 uni 存储中），有效期 7 天。
- 游客访问钱包页会提示「请先切换为地陪视角」，需换成 `13900139000` 登录。
- APP 登录页勾选「用户协议」后才能点登录，未勾选会提示「请先阅读并同意用户协议」。

### 5.3 演示数据规模

用于核对页面数字是否正常：

| 数据 | 数量 |
| --- | --- |
| 城市 | 25 个（含热门城市，部分未开通） |
| 地陪 | 5 位 |
| 用户 | 27 位（26 位游客 + 1 位地陪账号） |
| 地陪入驻申请 | 6 份（其中 4 份待审核） |
| 服务商品 | 7 个（其中 4 个在售，1 个待审核） |
| 社区动态 | 10 条（4 条待审核） |
| 订单 | 96 笔（覆盖全部 6 种状态） |
| 提现申请 | 7 笔（3 笔待处理） |
| 平台配置 | 分佣比例 15%、起提金额 50 元、打款周期 T+1 |

---

## 六、完整体验路径

按下面的顺序操作，可以一次性验证全部核心链路（已实测通过）。

### 6.1 PC 管理员流程

1. 打开 <http://localhost:5180>，用 `18600186000` / `123456` 登录
2. **数据概览**：查看 GMV、订单数、趋势图、城市排行、地陪排行、待办事项
3. **地陪审核**（`/#/guides/audit`）：找一条「待审核」申请 → 点「通过审核」 → 确认
   - 预期：待审核数减少，已通过数增加；该地陪立即出现在 APP 地陪列表中
4. **提现审核**（`/#/finance/withdrawals`）：找一条「待处理」→ 点「打款」
   - 预期：状态变为「已打款」，**资金流水**页新增一条打款记录
5. **订单管理**（`/#/orders`）：切换状态标签筛选，查看订单详情与时间线
6. 任意列表页点「刷新」按钮，可重新拉取最新数据

### 6.2 APP 游客流程

1. 打开 <http://localhost:5175>，进入「我的」→ 登录，用 `13800138000` / `123456`
2. **首页**：查看推荐城市、地陪、热门服务
3. 点击某个服务（如「成都深夜食堂」）→ 进入**商品详情**
4. 点「立即预约」→ 选择日期与服务人数 → 进入**确认订单**
5. 提交订单 → 选择支付方式（微信 / 支付宝）→ 支付
   - 预期：订单状态变为「待服务」，生成订单号 `LB + 日期 + 4 位随机数`，如 `LB202610291718`
6. 进入**订单详情**：可看到完整时间线（订单创建 → 支付成功 → 地陪已确认）
7. 服务结束后可对订单**评价**

### 6.3 APP 地陪流程

1. 退出登录后，用 `13900139000` / `123456` 重新登录
2. 进入**我的钱包**（`/#/pages/mine/wallet`）
   - 预期：显示可用余额、累计收入、收支明细；分佣规则显示平台 15% / 地陪 85%
3. 点「提现」，输入不低于 50 元的金额并提交
   - 预期：余额减少、冻结金额增加，记录状态为「审核中」
4. 回到 PC 端提现审核列表，可看到刚才的申请
5. 进入**我的服务**（`/#/pages/mine/goods`），可发布或编辑服务
   - 预期：新发布的服务为「待审核」，PC 审核通过后才在 C 端展示

### 6.4 跨端联动验证

| 操作 | 验证点 |
| --- | --- |
| APP 提交地陪入驻申请 → PC 审核通过 | APP 地陪列表出现新地陪 |
| APP 地陪申请提现 → PC 打款 | APP 钱包余额与记录同步变化 |
| APP 游客下单支付 → PC 订单管理 | 新订单出现，状态与金额一致 |
| PC 修改系统设置的分佣比例 → APP 钱包页 | 分佣说明文案同步更新 |

---

## 七、页面入口

### PC 运营中台（<http://localhost:5180>）

| 页面 | 地址 |
| --- | --- |
| 登录 | `/#/login` |
| 数据概览 | `/#/dashboard` |
| 订单管理 | `/#/orders` |
| 地陪审核 | `/#/guides/audit` |
| 地陪管理 | `/#/guides` |
| 服务商品 | `/#/goods` |
| 社区内容 | `/#/community` |
| 用户管理 | `/#/users` |
| 提现审核 | `/#/finance/withdrawals` |
| 退款管理 | `/#/finance/refunds` |
| 资金流水 | `/#/finance/flows` |
| 城市运营 | `/#/cities` |
| 系统设置 | `/#/settings` |
| 管理员账号 | `/#/accounts` |
| 审计日志 | `/#/logs` |

### APP 移动端（<http://localhost:5175>）

| 页面 | 路由 |
| --- | --- |
| 首页 | `/#/` |
| 登录 | `/#/pages/login/index` |
| 城市列表 | `/#/pages/city/index` |
| 商品详情 | `/#/pages/goods/detail?id=svc_3` |
| 确认订单 | `/#/pages/order/confirm` |
| 订单列表 / 详情 / 评价 | `/#/pages/order/index`、`detail?id=LB...`、`rate` |
| 社区广场 / 详情 / 发布 | `/#/pages/community/index`、`detail`、`publish` |
| 我的 | `/#/pages/mine/index` |
| 我的钱包 | `/#/pages/mine/wallet`（仅地陪） |
| 地陪入驻申请 | `/#/pages/mine/apply` |
| 我的服务 | `/#/pages/mine/goods` |
| 消息通知 | `/#/pages/mine/notifications` |
| 隐私与安全 | `/#/pages/mine/privacy` |
| 我的收藏 | `/#/pages/mine/favorites` |
| 月度对账单 | `/#/pages/mine/statement` |
| 全站搜索 | `/#/pages/search/index` |
| 地陪主页 | `/#/pages/guide/detail?id=g_lin` |
| 全部评价 | `/#/pages/goods/reviews?id=svc_1` |

---

## 八、接口速览

所有接口前缀 `/api`，除公开接口外均需请求头 `Authorization: Bearer <token>`。统一响应体 `{ code, message, data }`，`code=0` 表示成功。

### 认证（auth.py）

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| POST | `/api/auth/sms-code` | 发送验证码（演示环境直接返回 123456） |
| POST | `/api/auth/login` | 手机号 + 验证码登录，未注册自动创建 |
| POST | `/api/auth/logout` | 退出登录 |
| GET | `/api/auth/me` | 当前用户信息 |
| PUT | `/api/auth/profile` | 修改昵称、头像、城市等资料 |
| POST | `/api/admin/auth/login` | 管理员登录 |
| GET | `/api/admin/auth/me` | 当前管理员信息 |

### C 端（client.py，APP 使用）

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/search` | 全站搜索（城市 / 地陪 / 服务，支持 `keyword`、`city`） |
| GET | `/api/cities` | 城市列表（`hot` / `online` 可选过滤） |
| GET | `/api/guides` | 地陪列表 |
| GET | `/api/guides/{guide_id}` | 地陪详情 |
| GET | `/api/guides/{guide_id}/schedules` | 地陪档期（`month` 可选） |
| POST | `/api/guides/schedules` | 地陪设置某天可服务 / 休息 |
| GET | `/api/guides/me/summary` | 地陪数据看板（本月收入、待办、近 7 天趋势） |
| POST | `/api/guides/apply` | 提交入驻申请 |
| GET | `/api/guides/apply/status` | 我的入驻申请状态 |
| GET | `/api/goods` | 商品列表（`city` / `type` / `keyword` / `guideId` / `mine` / 分页） |
| GET | `/api/goods/{goods_id}` | 商品详情 |
| GET | `/api/goods/{goods_id}/reviews` | 商品评价（仅展示未隐藏评价，含商家回复） |
| POST | `/api/reviews/{review_id}/reply` | 地陪回复自己商品下的评价 |
| GET / POST | `/api/goods`、`/api/goods/{goods_id}` | 地陪发布 / 编辑服务 |
| POST | `/api/goods/{goods_id}/favorite` | 收藏 / 取消收藏 |
| GET | `/api/favorites` | 我的收藏 |
| POST | `/api/feedback` | 提交客服留言（落库为工单，进入运营端通知） |
| GET | `/api/feedback/mine` | 我的反馈记录与客服回复 |
| POST | `/api/footprints/{goods_id}` | 记录浏览足迹（同一商品只保留最近一次） |
| GET | `/api/footprints` | 我的浏览足迹（按最近浏览倒序） |
| DELETE | `/api/footprints` | 清空浏览足迹 |
| GET | `/api/posts` | 社区动态列表 |
| GET | `/api/posts/{post_id}` | 动态详情（含评论与回复） |
| POST | `/api/posts` | 发布动态（进入待审核） |
| POST | `/api/posts/{post_id}/like` | 点赞 / 取消点赞 |
| POST | `/api/posts/{post_id}/comments` | 发表评论 / 回复 |
| POST | `/api/posts/{post_id}/report` | 举报动态（累加举报次数与原因） |
| GET / POST | `/api/orders` | 我的订单列表 / 创建订单 |
| GET | `/api/orders/{order_id}` | 订单详情（含时间线） |
| POST | `/api/orders/{order_id}/pay` | 支付（`channel` 传微信支付 / 支付宝） |
| POST | `/api/orders/{order_id}/cancel` | 取消订单 |
| POST | `/api/orders/{order_id}/start` | 地陪开始服务 |
| POST | `/api/orders/{order_id}/finish` | 地陪结束服务（触发分佣结算） |
| POST | `/api/orders/{order_id}/review` | 游客评价 |
| POST | `/api/orders/{order_id}/reschedule` | 待服务订单改期 |
| POST | `/api/orders/{order_id}/accept` | 地陪确认接单 |
| GET | `/api/coupons` | 领券中心（登录后返回 `mineCount` / `canClaim`） |
| POST | `/api/coupons/{template_id}/claim` | 领取优惠券（校验库存与每人限领） |
| GET | `/api/coupons/mine` | 我的优惠券（`status=unused/used/expired`） |
| GET | `/api/coupons/usable` | 下单可用券（`amount` 传订单金额，返回抵扣额） |
| GET | `/api/wallet` | 钱包概况（仅地陪） |
| GET | `/api/wallet/records` | 收支明细 |
| GET / POST | `/api/wallet/withdrawals` | 提现记录 / 申请提现 |
| GET | `/api/wallet/statement` | 月度对账单（`month=YYYY-MM`） |
| GET | `/api/notifications` | 消息通知（需登录，仅返回本人与广播通知） |
| POST | `/api/notifications/{id}/read` | 单条标为已读 |
| POST | `/api/notifications/read-all` | 全部标为已读 |
| GET | `/api/settings/public` | 公开配置（平台名、客服电话、分佣比例、起提金额） |
| POST | `/api/uploads` | 上传图片（`multipart/form-data`，返回 `{ url }`） |

### B 端（admin.py，PC 中台使用）

| 模块 | 接口 |
| --- | --- |
| 看板 | `GET /api/admin/dashboard/kpis`、`/daily`、`/status-distribution`、`/city-ranking`、`/guide-ranking`、`/todos` |
| 订单 | `GET /api/admin/orders`（带 `counts`）、`POST /orders/{id}/cancel`、`POST /orders/{id}/finish` |
| 地陪 | `GET /api/admin/guides`、`POST /guides/{id}/toggle-status` |
| 入驻审核 | `GET /api/admin/applications`、`POST /applications/{id}/approve`、`POST /applications/{id}/reject` |
| 商品 | `GET /api/admin/goods`、`POST /goods/{id}/status`、`POST /goods/{id}/recommend` |
| 优惠券 | `GET /api/admin/coupons`、`POST /api/admin/coupons`、`POST /coupons/{id}/toggle` |
| 评价管理 | `GET /api/admin/reviews`、`POST /reviews/{id}/reply`、`POST /reviews/{id}/toggle` |
| 客服工单 | `GET /api/admin/feedback`、`POST /feedback/{id}/reply` |
| 社区 | `GET /api/admin/posts`、`POST /posts/{id}/review`、`POST /posts/{id}/recommend` |
| 用户 | `GET /api/admin/users`、`POST /users/{id}/toggle-status` |
| 财务 | `GET /api/admin/withdrawals`、`POST /withdrawals/{id}/approve`、`POST /withdrawals/{id}/reject`、`GET /api/admin/transactions`、`GET /api/admin/refunds` |
| 城市 | `GET /api/admin/cities`、`POST /cities`、`POST /cities/{id}/toggle-online`、`toggle-hot`、`move` |
| 配置 | `GET /api/admin/settings`、`PUT /api/admin/settings`、`GET /api/admin/accounts`、`POST /api/admin/accounts`、`POST /accounts/{id}/role`、`POST /accounts/{id}/toggle-status` |
| 导出 | `GET /api/admin/export/orders`、`GET /api/admin/export/transactions`（CSV，可直接用 Excel 打开） |
| 通知 / 审计 | `GET /api/admin/notifications`、`POST /notifications/read-all`、`GET /api/admin/audit-logs` |

### 调用示例

```powershell
# 登录拿 Token
$login = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/auth/login `
  -ContentType "application/json" -Body '{"phone":"13800138000","code":"123456"}'
$token = $login.data.token

# 带 Token 请求
Invoke-RestMethod -Uri http://127.0.0.1:8000/api/orders `
  -Headers @{ Authorization = "Bearer $token" }
```

---

## 九、关键业务规则

### 订单状态机

```
0 待支付 → 1 待服务 → 2 服务中 → 3 待评价 → 4 已完成
     └──── 0/1 ────→ 5 已取消
```

- 创建订单为 `0`，支付成功转 `1`，地陪开始服务转 `2`，结束服务转 `3`，游客评价后转 `4`。
- 仅 `0`、`1` 可取消。每一步都会写入订单时间线（订单创建 / 支付成功 / 地陪已确认 / 开始服务 / 完成服务 / 游客评价 / 订单取消）。
- 订单号格式：`LB + yyyyMMdd + 4 位随机数`，例如 `LB202610291718`。

### 支付、退款与超时

- 支付走网关抽象（`app/payments.py`），当前为 `MockGateway`，接入真实渠道只需新增一个 `PaymentGateway` 子类。
- 每次成功支付写入 `payments` 表（含交易号），同一订单重复支付直接返回，不会重复扣款。
- 取消已支付订单会生成 `refunds` 退款单、回写平台支出流水，并把支付状态改为 `refunded`。
- 未支付订单超过「系统设置 → 超时取消分钟数」会被后台任务自动取消并发通知（默认 30 分钟，每分钟扫描一次）。
- 设置环境变量 `AUTO_CANCEL_ENABLED=0` 可关闭自动取消任务。

### 地陪档期

- 地陪可在 APP「我的 → 档期管理」把某天设为休息；下单与改期都会校验档期，命中休息日直接拒绝。

### 分佣与钱包

- 服务结束（转 `3`）时结算：**地陪得 85%，平台抽佣 15%**（`COMMISSION_RATE=15`，可在 PC「系统设置」修改）。
- 结算写入地陪钱包余额与收入流水，同时生成平台佣金流水；用户累计订单数与消费金额同步更新。
- 提现：单笔不低于 **50 元**且不超过可用余额；提交后金额立即冻结，进入 PC 待处理列表。
- 审核通过 → 扣减冻结金额并生成打款流水；驳回 → 冻结金额退回可用余额。

### 审核流

- **地陪入驻**：APP 提交 → PC 待审核 → 通过后自动创建地陪档案并回写用户角色，随后出现在 APP 地陪列表。
- **商品**：地陪发布后为「待审核」，PC 审核通过才在 C 端展示；被强制下架的商品 C 端不可重新上架。
- **社区**：新动态为「待审核」，通过后进入公开列表；本人审核前可见自己的待审动态。

### 角色权限

运营中台账号分三种角色（`admins.role_key`）：

| 角色 | 权限范围 |
| --- | --- |
| `super` 超级管理员 | 全部权限，含管理员账号的新增、改角色、禁用 |
| `finance` 财务 | 可执行提现打款与驳回 |
| `operator` 运营 | 日常审核与内容管理，不能打款、不能管理账号 |

- 超级管理员始终放行所有校验；其他角色越权访问返回 403。
- 系统禁止禁用自己或修改自己的角色，避免误锁后台。
- 初始超级管理员为 `18600186000`，其余账号需在「管理员账号」页新增。

### 通知机制

通知按受众隔离，两端互不干扰：

| 受众 | 触发场景 | 查看入口 |
| --- | --- | --- |
| 用户（APP） | 订单支付成功、订单取消、服务完成待评价、入驻审核结果、提现打款 / 驳回 | APP「我的 → 消息通知」 |
| 运营（PC） | 入驻待审、提现待处理、社区待审 | PC 右上角通知面板 |

- `/api/notifications` 需要登录，只返回本人专属通知与用户广播通知，未登录返回 401。
- 运营端 `/api/admin/notifications` 只返回运营通知，两端的已读状态互不影响。
- 通知在关键操作发生时由服务端写入，无需前端轮询触发。

---

## 数据库迁移与自动化测试（补充）

### Alembic 迁移

表结构由 Alembic 管理，连接串复用 `.env` 中的 `DATABASE_URL`：

```powershell
cd C:\Users\Administrator\Desktop\旅伴\API
# 查看当前版本
.\.runtime\python\python.exe -m alembic current
# 修改模型后生成迁移
.\.runtime\python\python.exe -m alembic revision --autogenerate -m "描述"
# 应用迁移
.\.runtime\python\python.exe -m alembic upgrade head
```

已有迁移：`initial schema`（19 张基础表）、新增支付 / 退款 / 档期表与订单接单字段。

### pytest

```powershell
.\.runtime\python\python.exe -m pytest tests -q
```

覆盖：分佣拆分（85%/15%）、超时订单自动取消、演示支付网关的支付与退款。测试使用独立的 `data/_test.db`，不会影响开发库。

### 安全基线

- 图片上传限制为 `jpg / jpeg / png / webp / gif`，单文件 ≤ 5MB。
- 验证码与登录接口按手机号限流（验证码 5 次/分钟，登录 10 次/分钟），超限返回 429。

---

## 十、环境变量（`API/.env.development`）

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `HOST` / `PORT` | `127.0.0.1` / `8000` | 后端监听地址 |
| `DATA_DIR` | `data` | 数据库目录 |
| `UPLOAD_DIR` | `uploads` | 上传图片目录 |
| `JWT_SECRET` | `lvban-dev-secret` | Token 签名密钥，**上线必须更换** |
| `JWT_EXPIRE_DAYS` | `7` | Token 有效期（天） |
| `COMMISSION_RATE` | `15` | 平台抽佣百分比 |
| `DEMO_SMS_CODE` | `123456` | 演示环境固定验证码 |
| `DEFAULT_GUIDE_ID` | `g_lin` | 游客未绑定地陪时的默认演示地陪 |
| `DATABASE_URL`（可选） | 空 | 自定义数据库连接串，默认 `sqlite:///data/lvban.db` |

切换环境：设置环境变量 `LVBAN_ENV=production` 后会优先读取 `.env.production`。

### 切换数据库（SQLite / MySQL）

同一套代码同时支持 SQLite 与 MySQL，业务代码零改动，只改连接串。数据访问全部经由 SQLAlchemy ORM，模型中没有 SQLite 专属语法。

**第一步：安装驱动**

```powershell
.\.runtime\python\python.exe -m pip install pymysql
```

**第二步：建库与业务账号（MySQL 需先建空库，SQLite 会自动生成文件）**

```sql
CREATE DATABASE lvban DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'lvban_app'@'localhost' IDENTIFIED BY '你的密码';
CREATE USER 'lvban_app'@'127.0.0.1' IDENTIFIED BY '你的密码';
GRANT ALL PRIVILEGES ON lvban.* TO 'lvban_app'@'localhost';
GRANT ALL PRIVILEGES ON lvban.* TO 'lvban_app'@'127.0.0.1';
FLUSH PRIVILEGES;
```

字符集必须是 `utf8mb4`，否则社区动态等文本中的 emoji 无法写入。业务账号只授权 `lvban` 库，不要用 root 跑应用。

**第三步：改连接串**

```
# SQLite（默认）
DATABASE_URL=sqlite:///data/lvban.db

# MySQL（使用业务账号）
DATABASE_URL=mysql+pymysql://lvban_app:你的密码@127.0.0.1:3306/lvban?charset=utf8mb4
```

**第四步：初始化并启动**

```powershell
cd C:\Users\Administrator\Desktop\旅伴\API
.\.runtime\python\python.exe -m app.db.seed    # 建表 + 写入演示数据
.\.runtime\python\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

连接层会按方言自动适配（见 `app/db/session.py`）：

| 行为 | SQLite | MySQL / PostgreSQL |
| --- | --- | --- |
| 线程检查 | 关闭 `check_same_thread` | 不设置 |
| 连接探活 | 不需要 | 开启 `pool_pre_ping` |
| 连接池 | 默认 | `pool_size=10`、`max_overflow=20`、`pool_recycle=3600` |

**已知差异（不影响功能）**

- 时间字段统一以 `"%Y-%m-%d %H:%M"` 字符串存储，两库排序与比较行为一致，但无法使用数据库原生日期函数做聚合。
- 金额字段为 `Float`，两库均为浮点；若用于正式对账，建议后续统一改为 `Numeric(10, 2)`。
- 项目未引入 Alembic，表结构由 `create_all` 生成；切库后如需二次变更字段，建议补充迁移工具。

---

## 十一、常见问题

| 现象 | 原因与处理 |
| --- | --- |
| 访问 5180 打不开 | 用 `http://localhost:5180`，不要用 `127.0.0.1:5180` |
| 页面空白、接口 404 | 后端未启动；先确认 <http://127.0.0.1:8000/> 返回 `health: ok` |
| 接口返回 401 | Token 过期或已清除，重新登录。手动清理：PC 删除 `localStorage.lvban_token`，APP 清除 uni 存储中的 `lvban_token` |
| 双击 `start-all.bat` 后窗口一闪而过 | 多为端口被占用或依赖未装。分别双击根目录的 `start-api.bat` / `start-pc.bat` / `start-app.bat`，窗口会保留并显示具体报错 |
| PC 启动报 `EPERM ... vite.config.js.timestamp-*.mjs` | 已通过 `experimental: { configLoader: 'native' }` 规避。若仍出现：删除 `PC/vite.config.*.mjs` 与 `PC/node_modules/.vite` 后重启 |
| APP 启动报 `EPERM ... node_modules/.vite/deps_temp_*` | 依赖预构建缓存写入受限。删除 `APP/node_modules/.vite` 后重启；该警告通常不影响页面运行 |
| `No module named 'app'` | 不要在子目录执行；确保 `cd API` 后再运行 `python -m app.db.seed` |
| pip 安装超时 | 加国内镜像：`-i https://pypi.tuna.tsinghua.edu.cn/simple --trusted-host pypi.tuna.tsinghua.edu.cn` |
| 图片不显示 | 图片由后端 `/static/art/*.svg` 托管；确认后端在跑，且 PC 的 Vite 代理已转发 `/static` |
| 想回到初始演示数据 | 双击根目录的 `reset-db.bat`，输入 `Y` 确认 |
| 端口被占用 | 一键脚本会自动释放；若手动改了后端端口，需同步修改 `PC/vite.config.js` 中的 `backend` 地址 |
| 手机号登录提示无权限 | 只有 `18600186000` 是管理员；其他号码请走 APP 端登录 |
| 想改用 MySQL | 见「切换数据库（SQLite / MySQL）」：装 `pymysql` → 建 utf8mb4 空库 → 改 `DATABASE_URL` → 执行一次 `python -m app.db.seed` |

---

## 十二、验收清单（已实测通过）

- [x] 管理员登录 → 看板 KPI / 趋势 / 排行 / 待办全部来自接口
- [x] 订单管理列表、状态计数、取消与结束服务
- [x] 地陪入驻审核通过 → 自动生成地陪，APP 端立即可见
- [x] 提现审核打款 → 资金流水与钱包同步
- [x] APP 游客登录 → 浏览商品 → 预约下单 → 支付 → 订单时间线完整
- [x] APP 地陪登录 → 钱包余额 / 流水 / 申请提现 → PC 端出现待处理
- [x] 优惠券：领券 → 下单抵扣 → 支付核销 → 取消/超时返还，PC 端可建券与停用
- [x] 评价管理：平台/地陪回复、隐藏违规评价，APP 端展示回复并同步评分
- [x] 客服工单：APP 提交反馈与查看回复，PC 端处理并站内信通知用户
- [x] 浏览足迹：APP 自动记录、足迹页回看与一键清空
- [x] 无效 Token 返回 401，统一响应体错误提示正常
- [x] PC `npm run build`、APP `npm run build:h5` 均构建通过
- [x] 三个启动脚本与 `reset-db.bat` 均实测可用
