# 手写备忘录 —— 项目说明（给接手的模型/AI 看）

> 这份文档是**唯一权威的项目上下文**。读完它就能接手开发，不需要问用户。
> 最后更新：2026-11-26（v3.3），对应 `www/index.html` 8615 行 / 373,814 字节。

---

## 一、这是什么

一个**安卓平板手写数学画板 App**（应用名「亡灵数学画板」），对标 **MyScript Notes（原 Nebo）**：笔迹书写、函数公式、函数图像、图片标注。

- 包名：`com.memo.handwritten`，应用名「亡灵数学画板」（2026-11-25 从「手写备忘录」改名，三处需同步：`www/index.html` 的 `<title>`、`capacitor.config.json` 的 `appName`、`android/app/src/main/res/values/strings.xml` 的 `app_name` + `title_activity_main`）
- 目标设备：**联想小新 Pad Pro（国行，无 Google 服务）**，也兼容手机
- 当前状态：**v4.0**（versionName `4.0`，versionCode 11292126）。v3.1 为 `76d2921`，v3.0 为 `c75e722`（11261800），v2.0 为 `367d894`（11251282），v1.1 为 `9ee459d`，v1.0 为 `628ff44`。仓库发布在 GitHub（公开）
- v4.0 新增：①「仅手写笔书写」开关（椭圆拨杆样式，适配联想二代手写笔，开启后手指不落墨、单指变平移画板，状态存 `hm_pen_only_v1`）②套索/仅笔模式下**手指双击笔迹直接弹识别卡片**（自动聚簇整簇笔迹送识别，手写笔双击不触发）③卡片内可直接「求导 / 求积分 / 画图」，不必先插入（识别出积分号时主按钮自动变「求积分」）④蓝色选中框改为**点框外任意处即关闭**
- 用户是中文使用者，**必须用简体中文交流**

---

## 二、技术栈与关键约束

| 项 | 内容 |
|---|---|
| 壳 | Capacitor 8 + Android（`android/` 目录由 Capacitor 生成） |
| 前端 | **纯 HTML/CSS/JS，单文件，无框架、无构建步骤** |
| 绘图 | Canvas 2D API |
| 数学 | MathLive 0.111.4（公式渲染/虚拟键盘）+ math.js 15.3.0（求解/画图） |
| 依赖位置 | `www/vendor/mathlive/`、`www/vendor/math.js`（**本地打包，不走 CDN**） |
| JDK | OpenJDK 21（Temurin） |
| Android SDK | `D:\Android\sdk` |

### 硬性约束（违反会出事）

1. **所有代码都在 `www/index.html` 一个文件里**（约 365 KB，8615 行）。不要拆文件、不要引入构建工具。
2. **不要自己改版本号文件**。用户明确说过"你不要随便改版本我让你直接覆盖"。`www/` 里不许放版本号。
3. **只有 git commit 才算一个正式版本**。现在是开发阶段，改动不需要 commit。
4. 中文注释，风格与现有代码保持一致（紧凑、少空行）。

---

## 三、目录结构

```
D:\手写备忘录开发\
├── www\index.html          # ★ 整个应用（HTML + CSS + JS 全在这）
├── www\vendor\             # MathLive + math.js 本地依赖（1.8 MB）
│   ├── mathlive\mathlive.min.js
│   ├── mathlive\mathlive-static.css
│   ├── mathlive\fonts\*.woff2   (20 个字体)
│   └── math.js
├── android\                # Capacitor 生成的安卓工程
│   └── app\src\main\java\com\memo\handwritten\MainActivity.java
├── capacitor.config.json   # webDir: "www"
├── package.json
├── PROJECT.md              # ← 本文档
├── README.md               # 旧的简单说明（内容已过时，以本文档为准）
└── _collab\                # 历史备份（**不要删**，用户用来回滚）
    ├── backup\             # 每个危险改动前的手工备份
    └── 2026-11-24_v2.0改版.txt   # 早期与 codex 的协作记录
```

---

## 四、构建与部署（每次改完 `www/index.html` 必做）

用户要求**自动打包**，不用问。**一次改动要出三个包**，只更新一个用户会装错包以为没修好。

```bash
cd "D:/手写备忘录开发"

# 0. 改 android/app/build.gradle（versionCode 用「月日时分」递增，例如 11262145；
#    versionName 用正式版号 "3.3"）。不递增的话平板上装不上 —— 用户报过"安装包没更新"。

# ── A. 通用版（不含密钥，可分发）──
npx cap sync android
cd android && ANDROID_HOME="D:\\Android\\sdk" ./gradlew assembleDebug && cd ..
cp android/app/build/outputs/apk/debug/app-debug.apk "D:/亡灵数学画板-通用版.apk"

# ── B. 内置密钥版（仅自己用）──
python _collab/scripts/inject-recog-key.py .        # 生成 www/recog-default.js（读 D:\api\*.txt）
npx cap sync android
cd android && ANDROID_HOME="D:\\Android\\sdk" ./gradlew assembleDebug && cd ..
cp android/app/build/outputs/apk/debug/app-debug.apk "D:/亡灵数学画板-内置密钥版.apk"
cp android/app/build/outputs/apk/debug/app-debug.apk "D:/手写备忘录.apk"

# ── C. 收尾：必须清空密钥 + 重新生成电脑端单文件版 ──
printf '' > www/recog-default.js                     # ★ 不清空就等于把密钥留在仓库里
python _collab/scripts/make-desktop-html.py .       # 重新生成 www/亡灵数学画板-带密钥.html
```

**打包后必须校验**（三包内的 `index.html` 应与源码逐字节一致，密钥文件大小也要对）：

```bash
md5sum www/index.html
for f in "D:/亡灵数学画板-内置密钥版.apk" "D:/亡灵数学画板-通用版.apk" "D:/手写备忘录.apk"; do
  echo "== $(basename "$f")"
  unzip -p "$f" assets/public/index.html | md5sum
  unzip -p "$f" assets/public/recog-default.js | wc -c   # 内置版 178，通用版 0
done
```

**为什么必须递增 versionCode**：用户曾反馈"安装包没更新"，原因是 versionCode 恒为 1，安卓直接跳过安装。

### 密钥相关（安全红线）

- 密钥明文在 `D:\api\百度密钥.txt`、`D:\api\智谱密钥.txt`，**不要打印、不要提交**。
- 注入必须走用户自己的脚本 `_collab/scripts/inject-recog-key.py`，脚本只输出长度校验，不回显密钥。
- `www/recog-default.js`、`www/亡灵数学画板-带密钥.html`、`_collab/` 都已进 `.gitignore`。
- **打包完 `recog-default.js` 必须是 0 字节**，否则密钥会一直躺在工作区。

### 语法自检（改完必跑）

文件没有构建步骤，一个括号错误就整页白屏。用 acorn 检查：

```bash
node -e "
const fs=require('fs'),acorn=require('acorn');
const s=fs.readFileSync('www/index.html','utf8');
const m=[...s.matchAll(/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g)];
m.forEach(x=>{try{acorn.parse(x[1],{ecmaVersion:'latest'});console.log('OK');}
catch(e){console.log('FAIL',e.message);}});
"
```

### 浏览器调试环境

- 静态服务器：`cd www && python -m http.server 8931 --bind 127.0.0.1`
- 调试浏览器：Edge 带 `--remote-debugging-port=9222 --user-data-dir=<独立目录>`
- Playwright MCP 通过 9222 连接

**⚠️ 血泪教训**：调试 Edge 窗口**必须在后台时 `document.visibilityState === 'hidden'`**，此时 Playwright 的 `page.mouse.*` 真实鼠标事件**根本不会派发**。测交互前先 `page.bringToFront()` 并确认 `visibilityState==='visible'`，否则会得到一堆假的失败结果。

---

## 五、代码结构（`www/index.html` 内部分区）

文件是 `(function(){ 'use strict'; ... })()` 包裹的 IIFE。**所有变量都是函数作用域，外部拿不到**（调试时 `window.xxx` 是 undefined，这是正常的）。

### CSS 分区（`<style>` 约 7–665 行）
- 主题变量在 `:root`：白纸 + 浅灰面板 + 紫色强调 `--accent:#6C4CF1`（贴 MyScript 官网浅色）
- 三层布局：`.notes-panel`（侧边栏 272px，可收起）+ `.main`（`.topbar` 52px / `.toolbar` 52px / `.canvas-area`）

### HTML 结构（`<body>` 约 672 行起）
```
.app
 ├ .notes-panel          笔记列表（可收起）
 └ .main
    ├ .topbar            标题 / 撤销 / 重做 / 保存 / + / 更多
    ├ .toolbar           文字 图片 笔 荧光笔 橡皮 套索 | 颜色 | 清空
    │   └ #mathPanel     ★ 插入面板（文字/公式，面板本体挂在这里）
    └ .canvas-area
       └ .canvas-wrap#canvasWrap
          ├ .img-layer#imgLayer    z=0  图片（★ 选中的时候临时提到 z=3）
          ├ .grid-canvas#gridCanvas z=1  网格
          ├ #canvas                 z=2  笔迹
          └ .obj-layer#objLayer     z=3  文字/公式/函数图
```

**层级设计意图**：图片在最下面 → 笔可以画在图片上；文字/公式在最上面 → 永远可点。

### JS 主要模块（函数名 → 行号约数）

| 模块 | 关键函数 |
|---|---|
| 工具切换 | `activateTool()` / `closeAllPanels()` / `positionPanel()` |
| 颜色 | `applyColor()` / `syncPresets()` |
| 撤销重做 | `pushUndo()` `undo()` `redo()` `applyState()` `applySnapshot()` `serializeObjs()` `restoreObjs()`，上限 30 步 |
| 画布调度 | `resizeCanvas()` `drawGrid()` `drawCursor()` `redraw()` `redrawAll()` `commitStroke()` |
| 坐标 | `worldToScreen()` `screenToWorld()` `placeObj()` `syncObjs()` |
| 笔迹事件 | `onDown()` `onMove()` `onUp()` |
| 笔迹重放 | `renderStroke()`（所有非橡皮笔迹都走它）/ `readPressure()` `widthFromPressure()` `widthFromSpeed()` |
| 对象系统 | `selectObj()` `createTextObj()` `createImageObj()` `createMathObj()` `createPlotObj()` `attachObjBehavior()` |
| 拖动缩放 | `startDrag()` `onDragMove()` `onDragEnd()` `startResize()` `onResizeEnd()` |
| 图片带墨 | `imgWorldRect()` `grabInkUnder()` `bakeDragInk()` `hitImgObjAt()` |
| 数学 | `latexToExpr()` `findVars()` `parsePoly()` `extractCoeffs()` `solveEquation()` `numericSolve()` |
| 求导 | `addDerivButton()` `deriveFromEl()` `parseFuncText()` `beautifyExpr()` `isFiniteExpr()` `updateDerivGroup()` |
| 画图 | `drawPlotToCanvas()` `drawFunctionPlot()` `chooseStep()` `fmtNum()` |
| 插入面板 | `openMathPanelFrom()` `openMathPanelAt()` `positionPanelAtPoint()` `setInputType()` `currentInputText()` `applyInputColor()` `resetInputPanel()` |
| 数学键盘 | `ensureKbdCloseBtn()` `showMathKeyboard()`（MathLive 虚拟键盘配置在此附近） |
| 笔记 | `loadNotes()` `saveNotes()` `renderNotes()` `createNote()` `switchNote()` `saveCurrentNote()` `deleteNote()` `clearAllObjects()` |

---

## 六、核心实现细节（改代码前必须理解）

### 1. 笔迹是矢量的（★ 旧文档里的「双缓冲」方案已废弃，别照着实现）

**唯一的数据源是 `strokes[]`**，每个元素是
`{mode, brush, color, size, alpha, pts:[{x,y,w}], owner?}`，坐标全是**世界坐标**。

- `redraw()`（≈line 1618）：清屏 → `ctx.translate(offsetX,offsetY)` → `ctx.scale(scale,scale)`
  → 遍历 `strokes` 逐笔重放。缩放/平移只是改变换矩阵，**笔迹本身不重算**，所以永不丢失、永不模糊。
- `commitStroke()`（≈line 1733）：**纯 JS 数据操作，不烘焙任何像素** ——
  橡皮「整笔擦除」模式走 `eraseStrokesAlongPath`，否则 `strokes.push(curStroke)` 就完事。
- `buffer` / `bctx`（line 1045）**只用于导出 PNG 时的离屏合成**，跟日常绘制无关。
  看到它别误以为还在双缓冲。

**为什么再也不能回到「把视口画布烘焙回底图」**：v1.0 时期「双指缩放后字迹消失」修了五六次都复发，
最后探针抓到根因 —— 缩到 0.375 后写一笔，底图墨点从 613 涨到 4082（放大 6.7 倍），
因为烘焙写回等于按当前 scale 放大一次，且超出底图范围被裁掉。
**旧的 `buffer` 双缓冲 + `BUF_MULT` 体系已整体删除**（曾占 89MB 显存），不要再引回来。

### 2. 指针事件（平板能用的关键）

- 统一用 **Pointer Events**（`pointerdown/move/up/cancel`），不用 mouse/touch 单独处理
- `.obj` 必须有 **`touch-action:none`**，否则手指拖动会被浏览器当成滚动，`pointermove` 中途被 cancel
- 拖动/缩放要用 `setPointerCapture`，手指滑出元素范围后事件才连续
- **双指捏合缩放**用 touch 事件（`touches.length>=2`）
- 压力值：`e.pressure`；鼠标恒定 0.5 要当"无压力"处理（`readPressure()` 返回 -1 哨兵）
- **触摸双击判定模板**（图片/文字对象各有一份）：只认 `pointerType==='touch'`，pointerdown 记起点、pointerup 判定（位移<12px 且按住<320ms 算 tap；两 tap 间隔<420ms 且相距<40px 算双击）。**双击触发时不要 `stopPropagation`**——document 上的 `onDragEnd` 还得跑，否则 `dragState` 泄漏

### 3. 互动手势分工（用户明确定过）

| 输入 | 行为 |
|---|---|
| **笔（pointerType === 'pen'）** | 写字/画线，**永远**不会拖动对象 |
| **单指 / 触摸滑动** | **画画**（和笔一样）。平移画板改用双指 |
| **双指捏合** | 以双指中点为锚缩放（缩小/放大都不位移内容）。捏合期间不会开新笔画 |
| **按住已有对象后滑动** | 拖动该对象（只移动按到的那个，不产生笔迹） |
| **双指** | 捏合缩放，锚点在双指中点 |
| **滚轮** | 以指针为锚点缩放 |
| **双击图片** | 进入图片拖动/缩放模式 |
| **套索工具 + 点图片** | 选中并拖动图片 |

### 4. 图片带墨拖动（`grabInkUnder` / `bakeDragInk`）

这是本项目最巧的一块。**笔迹是烘焙在像素里的，不是对象**，所以拖图片时笔迹本来会留在原地。

解决思路——"切墨片"：

1. 拖动**真正开始移动**时（`pendingInk` 标志，阈值 2px）：`grabInkUnder()`
   - 把图片覆盖区域从 `buffer` 和 `canvas` 里 `clearRect` 掉
   - 那块像素另存为 `dragInk.spr`
2. 拖动过程中：`redraw()` 里把 `dragInk` 画在图片当前世界坐标
3. 拖动结束：`bakeDragInk()` 把墨片 `drawImage` 回 `buffer` 的新位置

**注意**：`pendingInk` 必须等到真正移动才触发，否则只点一下图片也会把笔迹切走并压入空撤销点。

### 5. 图片可见性与点击

图片在 z=0、画布 z=2 且整层接收点击 → **图片天然收不到任何指针事件**。

所以：
- 选中图片时给 `#imgLayer` 加 `.raised`（z-index:3），`raiseImgLayer(true)`
- 取消选中 / 点空白时降回 z=0
- `hitImgObjAt(x,y)` 用 `document.elementsFromPoint()` **穿透**画布找到底下的图片

**大坑**：全局 `document.addEventListener('pointerdown', ...)` 里"点空白取消选中"的逻辑，双击时 `e.target` 是画布而不是 `.obj`，会把刚选中的图片立刻取消。已经加了 `if(hitImgObjAt(...)) return;`。

### 6. 数学输入：两套输入框（历史包袱，别乱合并）

- `#textInput` — 普通 `<textarea>`，走系统输入法，输入**文字**
- `#mathInput` — 隐藏的 `<math-field>`，走 MathLive 虚拟键盘和公式渲染
- **所有 math-field 必须 `virtual-keyboard-mode="manual"`**（面板的和画布公式对象的都是）。auto 模式（默认值）下 MathLive 会在键盘 hide 后因为有聚焦的 math-field 又自动弹回来，表现为"键盘收不住"。manual 模式改为显式控制：双击公式对象时 `showMathKeyboard()`，退出编辑时 `blur()+hide()`

切换逻辑：
- 手动点「公式」标签 / 点数学键盘按钮 → `.math-input-wrap` 加 `show-math`，textarea 隐藏、math-field 显示
- `currentInputText()` **按当前模式决定读哪个框**
- math-field 必须常驻 `inputmode="none"`，否则安卓会同时弹系统输入法，两个键盘抢输入

**历史 bug**（已修）：数学键盘把符号写进 math-field，但插入时读的是 textarea → 点了没反应。

### 7. 插入面板定位

`#mathPanel` 在 `.toolbar` 内部，而 toolbar 是 `position:relative`。所以面板坐标以 toolbar 为原点，但边界用 `window.innerWidth` 算 → 侧边栏展开时会偏出屏幕。

修法：点画布位置弹出的面板加 `.at-point` 类（`position:fixed`），用 `positionPanelAtPoint()` 按**视口坐标**定位，先试右下、放不下翻左侧/上方，最后钳制在视口内。`resize` 时重定位。

### 8. 对象系统约定

- 世界坐标存 `el.dataset.wx / wy`，屏幕坐标由 `syncObjs()` 在每次 `redrawAll()` 时重算
- `el.dataset.baseScale`、`dataset.fontSize`、`dataset.w/h` 都是**世界坐标单位**
- 文字对象用 `.txt-inner` 内层承载 `contenteditable`，手柄/删除按钮挂外层 → 编辑不会破坏结构
- 撤销快照 = `{img: dataURL, objs: 序列化数组}`，**在 `pointerdown` 时压栈**（不是 up，否则存的是画完的状态）

### 9. 笔记系统与启动流程

- `localStorage` 键：`NOTES_KEY='hm_notes_v1'`（笔记）、`RECOG_KEY_STORE='hm_recog_cfg_v1'`（识别密钥配置）。
  笔记结构 `[{id, title, created, updated, strokes, objs, view, ink?}]`
  - `strokes` 是矢量笔迹（`[[x,y,w],…]` 压缩数组），`ink` 只存在于老版本笔记里（兼容读入 `legacyInk`）
  - **画布内容已持久化**：墨迹 + 对象 + 视图（平移缩放）全部保存，切笔记/重开 App 都能恢复
- **启动流程（2026-11-25 改）**：
  1. 无笔记 → `#launchScreen` 全屏空白，正中一个「新建笔记」按钮
  2. 有笔记 → `#libScreen` 笔记库，卡片网格 `grid-template-columns: repeat(auto-fill, minmax(190px,1fr))`，从左上角排开
  3. 点卡片 → `openNote(id)` 进入编辑器（`hideScreens()`）
  4. 编辑器顶栏最左的 `#backToLibBtn` → `showLibrary()` 返回笔记库
  - 新笔记默认标题 = 创建时间，格式 `M月D日 HH:MM`（`noteDefaultTitle()`）
  - 卡片缩略图由 `drawThumb()` 用矢量重放绘制（等比适配、自动求包围盒）；无笔迹时显示占位图标
- 笔记库卡片删除按钮常驻右上角（平板无 hover）

---

## 七、当前功能清单

**已完成**：
- [x] 笔（三种笔刷：圆珠笔/钢笔带笔锋/马克笔）、荧光笔、橡皮（圆形半透明光标）
- [x] 颜色/粗细独立设置，点击展开二级面板
- [x] 单指平移、双指缩放、滚轮锚点缩放
- [x] 撤销/重做（30 步，含对象状态）
- [x] 可收起笔记侧边栏，新建/切换/删除笔记
- [x] 插入文字（8 色 + 自定义取色器，颜色在输入框下方）；**双击进编辑——平板触摸双击自己判定**（见第五节 attachObjBehavior）
- [x] 插入公式（MathLive 渲染，可双击编辑）
- [x] 解方程（一元一次/二次，含复数根、数值解法）
- [x] 函数画图（可插入画布，公式改图像跟着变，可调 x 范围）；**画图时自动把原函数插在图像上方**，与图像共用一个撤销点。标签用 `createMathObj` 渲染（MathLive/KaTeX 数学字体：x 斜体、上标正常），不是纯文本
- [x] **参数滑块**（对齐 GeoGebra）：输入 `a*x^2` 时，除自变量 `x` 外的字母自动当参数，每个参数生成一条滑块（范围 −5~5，步长 0.1），拖动实时重绘。关键实现：**必须锁定 y 范围**（`dataset.ylo/yhi`），否则每次重绘都自适应 y 轴，a=1 和 a=3 会被归一化成同一形状，看着像没反应。滑块面板挂在 `#objLayer`（z=3）跟随图像，因为图像在 `imgLayer`（z=0）会被画布盖住点不到。
- [x] **求导按钮 f′**：函数标签/图像右上角（删除键左侧），点一下在原图下方插入导函数标签（紫色，同样是数学字体）+导函数图像，同一撤销点。用 `math.derivative`+`math.simplify`；`beautifyExpr` 只美化标签显示（2*x→2x），`dataset.expr` 保留可解析式。支持任意阶导（导函数自己也带按钮）。用 `derivGroup` 把源函数标签/图像/导函数绑定，改原函数后 `updateDerivGroup` **递归**让整条导数链跟着重算（x²→x³ 时 2x→3x²、2→6x）。配对查找要兼容两条路径：普通函数靠 `linkId`，导函数没有 linkId 只能靠 `derivOf` 找配对标签
- [x] **y 范围滚动条**（v3.0）：图像右侧竖条 `.yrange-bar`，拖动 / 滚轮平移可见 y 区间，双击恢复自动范围。世界锚定跟随图像，见第八节第 49 条
- [x] **x 区间按钮**（v3.1 恢复）：图像左下角 26×26 斜体「x」，点一下打开坐标范围设置（与双击图像同一入口）。v3.0 改造 y 条时被误删，见第八节第 59 条
- [x] **文字换行上限随缩放放大**（v3.3）：只有 `.text-obj` 的 `max-width` 用 `calc(400px*var(--obj-sc,1))`，padding / min-width / min-height 全部保持 v3.0 原值 —— 碰了它们框就会「变高变宽」。见第八节第 58 条
- [x] 数学键盘「数学」「数字」两个布局都有退格键 `[backspace]`（键盘默认停在「数学」布局，别只改「数字」）
- [x] **数学键盘不会自己弹回来**：控制策略必须用 `math-virtual-keyboard-policy="manual"`（属性 + `mf.mathVirtualKeyboardPolicy` property 都设）。`virtual-keyboard-mode="manual"` 在 MathLive 0.111 **不生效**，策略仍是 `auto` → 输入框一聚焦键盘就弹。全局再设 `mathVirtualKeyboard.mode='manual'`，并用 `MutationObserver` 兜住动态创建的 math-field
- [x] **粘连标识符自动拆分**（`splitGluedName`）：数学键盘按 `x` `2` 时 MathLive 存成字面量 `x2`，按 `sin` `x` 存成 `sinx`。现在 `x2→x^2`、`sinx→sin(x)`、`lnx→log(x)`、`xx→x*x`。**函数名后面必须包成 `sin(x)`，不能写成 `sin*x`** —— math.js 无法对函数对象求乘，会报 `Unexpected type of argument in multiply`
- [x] 插入图片，双击进入拖动/缩放，**拖动时图片上的笔迹跟着走**
- [x] 笔可以穿透图片写字
- [x] 插入面板跟随点击位置弹出，不出界
- [x] 沉浸式全屏（隐藏状态栏/导航栏）+ 屏幕常亮
- [x] **KaTeX 字体本地加载**：必须设 `MathfieldElement.fontsDirectory='vendor/mathlive/fonts'`。不设的话 MathLive 会去 CDN 拉字体，平板离线必然失败 → 静默退回系统字体，公式看着"不是数学字体"（DOM 里 class 还是 `ML__mathit`，但字形是错的，只有比对实际 woff2 请求才能发现）
- [x] **数学键盘避让面板**：键盘占屏幕底部时，把 `.toolbar` 的 z-index 提到 120（面板在 toolbar 的堆叠上下文里，自己的 z-index:300 出不去），并把面板整体推到键盘上沿之上。键盘真实高度看 `.MLK__backdrop`，不是铺满全屏的 `.ML__keyboard`
- [x] 输入法避让：`MainActivity.applyImeInsets()` 把键盘高度作为根视图底部 padding，WebView 变矮触发 resize，面板自动顶到键盘上方（否则沉浸式下键盘会盖住插入面板）
- [x] 工具栏高亮互斥：`activateTool()` 要清 `#toolbar .tool.active` 全集，不能只清 `tools` 表（套索/文字/图片不在表里，否则切到画笔后套索还亮着）

- [x] **搜索笔记**：侧边栏搜索框输入即过滤（标题不区分大小写），无结果显示「没有匹配的笔记」，Esc 清空
- [x] **关于面板**：顶栏「更多」按钮弹出版本与手势说明（原来是 `alert('更多设置')` 占位）
- [x] **画布内容持久化**：墨迹（PNG dataURL）+ 对象（`serializeObjs`）+ 视图（平移缩放）都存进笔记记录，切换笔记和重开 App 都能恢复。写入有 900ms 防抖（`markCanvasDirty`）；**切笔记/新建/删除/切后台/关闭页面都会先 `flushCanvasSave()` 立即落盘**，否则防抖没到就切走 = 丢内容。localStorage 超限时降级为只存对象并提示
- [x] **PNG 导出包含所有图层**：图片层 + 笔迹层 + 文字/公式/函数图像，2 倍分辨率。**旧版只导出笔迹层，图片和文字全丢**

**已知未完成**：
- [x] 套索双击笔迹选中后可拖动（v2.0）；框选多笔整体拖动仍未做
- [x] **手写公式识别**（v2.0 完成）：框选笔迹 → 百度公式识别 → 可编辑 LaTeX 卡片 → 插入。见第八节第 52 条
- [ ] 导出 PDF / 分享

---

## 八、重要历史教训（避免重蹈覆辙）

1. **`_build.py` 事件**：曾用脚本批量替换导致整个文件语法错误 + 另一份文件被覆盖成 `test`（4 字节），丢失未提交改动。**批量替换前必须备份到 `_collab/backup/`，改完立刻 acorn 检查。**

2. **`IndexSizeError: radius -0.5 is negative`**：`readPressure()` 返回的 `-1` 哨兵值漏进了宽度计算。所有宽度都要 `Math.max(0.8, w)`。

3. **撤销看起来没反应**：两个原因叠加 —— (a) 恢复后 `redrawAll()` 又把 buffer 画回去盖掉了；(b) `pushUndo()` 放在 `onUp`。修法：`applySnapshot()` 同时写 canvas 和 buffer，`pushUndo()` 移到 `onDown`。

4. **文本缩放变成竖排**：`.text-obj` 加了 `width:max-content`。

5. **平板上文字拖不动**：`.obj` 缺 `touch-action:none` + `setPointerCapture` 阻止了事件冒泡到 document。两处都要改。

6. **测试环境骗人**：后台窗口下 Playwright 鼠标事件不派发（见第四节）。因此**不要**因为一次测试失败就大改代码，先确认 `visibilityState`。

7. ~~代码里有两个垃圾文件~~（根目录 `{if(mode`、`{initSize()`）—— 已于 2026-11-25 删除。

8. **MathLive 虚拟键盘的退格键不是普通键帽**：`[backspace]` 渲染成 `.MLK__action`（class 含 `action`）元素，里面是 `<svg><use href="#svg-delete-backward">`，**不在 `.MLK__keycap` 列表里**。DOM 断言"有没有退格键"时按 keycap 找会永远找不到、误判为没生效。另外键盘弹出默认停在 `layouts[0]`（「数学」布局），只在「数字」布局加键用户根本看不到。

9. **`page.evaluate` 里跑 `await` 长流程容易 120s 超时**，且窗口失焦（`visibilityState==='hidden'`）时 Chromium 会节流 `img.onload` 等回调，导致撤销这类"异步生效"的逻辑看起来没反应。正确姿势：用 `page.waitForTimeout()`（Playwright 侧等待，不受页面节流）分步操作，每步单独 `evaluate` 查询；PowerShell `SetForegroundWindow` 激活窗口不一定保得住，以 Playwright 侧等待为准。

10. **`overflow:hidden` 会裁掉悬浮按钮**：`.plot-obj` 原本用 `overflow:hidden` 做圆角，而删除叉号(`right/top:-14px`)、求导按钮(`top:-14px`)都定位在容器外 → 被裁掉 13px，"叉号不完整"。圆角改由 canvas 自己 `border-radius` 承担，容器必须 `overflow:visible`。凡是容器外定位的悬浮 UI，祖先一律不能裁切。

11. **面板定位用错参照系**：`.math-panel`/`.subpanel` 的 `offsetParent` 是 `.toolbar`，`left` 是「相对 toolbar 左边缘」的值，但代码里用 `window.innerWidth` 算右边界 → 差一个侧边栏宽度(272px)+工具栏内边距，面板被推到屏幕外 262px。**凡是相对 toolbar 定位的面板，边界必须用 `toolbar.getBoundingClientRect().width`**，统一走 `placePanelInToolbar()`；工具栏比面板还窄时（竖屏手机）退回 `position:fixed` 按视口坐标定位。

12. **导函数链要按 derivOf 配对**：普通函数标签/图像靠 `linkId` 配对，但导函数图像没有 `linkId`、只有 `derivOf`。从一阶导再求导时若只按 `linkId` 找兄弟，一阶导标签不会纳入新组，高阶导链就断（改原函数后二阶导永远不更新）。`updateDerivGroup` 还需**递归**更新下游，否则只更新一阶。

13. **`let` 声明位置引发 TDZ**：`lastPanelPoint` 原本声明在 `openMathPanelFrom` 之后，但函数体里给它赋值 → 首次点「插入文字」就报 `Cannot access 'lastPanelPoint' before initialization`，整个面板打不开。**IIFE 内的 `let`/`const` 一旦被靠前的函数引用，声明必须提前。** 这类错误会连带让后续代码看起来"全坏了"（当时还伴随键盘不弹），排查时先看控制台第一条报错。

14. **MathLive 音效 404**：`mathVirtualKeyboard.sounds=false` 不生效，MathLive 认的是 `MathfieldElement.soundsDirectory`。不关的话会反复 404 请求 `vendor/mathlive/sounds/keypress-standard.wav`（本地没打包音效文件）。

15. **MathLive 的 `visibilitychange` 在本版本不派发**：监听它做键盘避让永远不触发。改用 `setInterval` 轮询 `mathVirtualKeyboard.visible` 检测显隐变化。

16. **对象类型切换会丢交互兜底**：函数标签从 `createTextObj` 改成 `createMathObj` 后，"平板触摸双击自判定"那套逻辑没有跟着搬过去（只有 `dblclick` 监听），平板不派发 `dblclick` → 双击改不了函数。**任何对象改成新类型时，检查文字/图片那两套触摸兜底是否也需要复制。** 同理，`restoreObjs` 里各类型的属性恢复、求导按钮补挂也要同步。

17. **导出 PNG 容易只导笔迹**：`#canvas` 只是笔迹层，图片在 `#imgLayer`、文字/公式/图像在 `#objLayer`。导出必须按屏幕坐标把所有层合成（图片和函数图的内层 canvas/img 可 `drawImage`，文字用 `fillText`，公式取 `math-field.value` 用 KaTeX 字体重绘）。

18. **写 JS 字符串里的 `
` 特别容易踩坑**：用 Python 批量替换时 `'
'` 会被解释成真换行，把 JS 字符串截断成两行 → `Unterminated string constant`。批量改写含转义的 JS 后必须立刻 acorn 检查。

19. **启动时恢复内容必须放在文件末尾的初始化块**：`loadCanvasFromNote()` 内部会读写 `selectedObj`/`insertMode`，而这两个 `let` 声明在文件中段。如果在 `loadNotes()` 之后立刻调用，会触发 `Cannot access 'X' before initialization`（TDZ），整个 App 白屏。**IIFE 里越晚声明的 `let/const`，越不能在被靠前的代码调用到。**

20. **防抖保存必须配 flush**：画布写入用 900ms 防抖避免频繁写 localStorage，但「切笔记 / 新建 / 删除 / 切后台 / 关闭页面」这些时刻必须立刻 `flushCanvasSave()`。只靠防抖会在用户快速切换时丢掉最后几笔（实测：画完 80ms 内切走，不 flush 就丢）。

21. **单指改成画画后，捏合会污染笔迹**：`onUp` 里的 `commitStroke()` 是按「当前 scale/offset 的逆变换」把整块画布重新烘焙进底图的。如果捏合时 `drawing` 还是 true（第一根手指已经起笔），捏合改了 scale/offset 后再松手，就会用**新的**变换去烘焙旧像素 → 位移叠加两次，整页内容飞出屏幕。修法三件套：
    - `onDown` 的双指分支先调 `abortStroke()`（丢弃半截笔画 + 回滚那次 pushUndo + 还原 redo 栈）
    - 加全局 `pinching` 状态闸门：`onDown` / `onMove` / `pointerdown` 都检查，捏合中一律不接笔画
    - `pointerup` 捏合中直接 return，**不要**走 `onUp`；`pinchStartDist` 只在 `touchend`（全部手指抬起）时清零，否则抬一根手指就把捏合打断

22. **`.plot-obj` 内层 canvas 不跟容器缩放**：`drawPlotToCanvas()` 会写死 `canvasEl.style.width='380px'`（行内样式），优先级高于 CSS 的 `.plot-obj canvas{width:100%}`。捏合缩小后容器变 114px、canvas 仍是 380px → 溢出，表现成「函数图像错位 + 一片空白」。修法：`syncObjs()` 的 plot 分支里同时把 canvas 设成 `100%`，并在捏合结束/滚轮缩放后调 `redrawPlotsCrisp()` 按新尺寸重绘一次（只靠 CSS 拉伸会糊）。

23. **`pointercancel` 捏合时必须 abortStroke**：写字中途第二根手指落下，系统会派发 `pointercancel`。原来的处理器无条件 `onUp()` → `commitStroke()` 用变化中的 `scale/offset` 把整块画布重新烘焙，已写好的内容会被错误位移、甚至整页错乱。现在捏合中直接 `abortStroke()` 丢弃半截笔画并 return。

24. **测前端改动一定要带 cache-buster**：`page.goto('http://.../index.html')` 会命中浏览器缓存，拿到旧文件，导致「明明改了但测试没变化」的假失败。统一用 `index.html?v=Date.now()`，并先用 `fetch` 校验新代码特征字符串确实存在，再开始测。这一坑在修函数图像缩放时白费了一轮。

25. **触摸/滚轮监听必须绑在 `.canvas-wrap`，不能绑 `#canvas`**：`#objLayer`(z=3) 与 `#canvas`(z=2) 是**兄弟节点**，文字/公式/函数图像都是 `.objLayer` 的子元素。手指落在这些对象上时，事件冒泡路径是「对象 → #objLayer → .canvas-wrap → …」，**不经过 #canvas**。监听绑在 `#canvas` 上就永远收不到 → 在图像/文字上双指缩放完全失效、图像不跟着缩放（用户看到的就是「错位 + 空白」）。同理 `wheel` 也一并绑到 wrap 上。诊断方法：在 `#canvas` 上加捕获阶段 `touchstart` 探针，若在对象区域内一次都不触发，就是这个原因。

26. **`commitStroke()` 绝不能整块清空底图**（"双指之后字迹消失"的真凶）：底图按世界坐标存储，但 canvas 只有**视口内**内容。原来 `bctx.clearRect(0,0,buffer.width,buffer.height)` 再整块 `drawImage(canvas)`，等于把视口外的笔迹永久擦掉。缩放把内容推出视口后再落一笔，旧笔记就没了。修法：只清理「当前可见的世界矩形」`(0-offset)/scale ~ (w-offset)/scale`，其余保留。`applySnapshot()` 同理。

27. **底图范围必须大于视口**：底图原本尺寸 = 视口尺寸，双指缩小后可见世界范围翻倍，右半边落笔会被裁掉。现在 `BUF_MULT=2`，底图覆盖 `2×视口` 的世界范围，`redraw()` 里按 `BUF_WORLD_W/H` 绘制。

28. **`resizeCanvas()` 改尺寸会清空 buffer**：canvas 的 `width/height` 一赋值就清空。只从 canvas 恢复会丢掉视口外内容（收侧边栏、转屏时踩到）。必须先备份旧 buffer，改尺寸后按世界坐标画回去。

29. **多指针会抢走笔画状态**：笔正在写时手指/手掌落屏，`pointerdown` 会覆盖 `activePointerId` 并二次执行 `onDown`（重复 `ctx.save()` + `pushUndo()`），随后笔的 move 全被丢弃，最后 `commitStroke()` 用状态错乱的 canvas 覆盖底图 → 字迹消失。修法：`pointerdown` 里 `if(drawing)return`；`onDown` 里同样加一道；`pointercancel` 按 `pointerId` 过滤，别让杂散指针终止正在写的那一笔。

30. **笔迹已改为矢量存储（架构级变更）**：旧方案把「视口画布」按逆变换烘焙回底图，缩小后写回等于放大（实测墨点 613→4082，笔迹越提交越粗越糊），且底图范围固定，缩小时可见世界范围超出底图直接被裁 —— 这就是反复修不好的「双指后字迹消失」。现在：
    - `strokes[]` 存世界坐标点列 `{mode,brush,color,size,alpha,pts:[{x,y,w}]}`，`curStroke` 是正在画的那笔
    - `redraw()` 每次按当前 `scale/offset` 重放所有笔迹 —— 缩放平移只改变变换矩阵，笔迹数据不变，**永不丢失、永不模糊**
    - `commitStroke()` 只把 `curStroke` 推进 `strokes`，不做任何像素烘焙
    - 橡皮也矢量化：以 `destination-out` 顺序重放，语义与逐像素擦除一致（注意橡皮必须按顺序参与重放，不能提前合并）
    - 撤销快照存 `strokes` 数组（`snapshotState()`），不再存 `canvas.toDataURL()`（位图会被当前缩放级别固化）
    - 笔记持久化存矢量（体积比 PNG 小得多），旧笔记的 `n.ink` PNG 转为 `legacyInk` 垫在最底层，保证老内容不丢
    - 底图 `buffer` 与 `BUF_MULT` 体系已废弃（曾占 89MB 显存），不要复活
    - 拖动图片带墨改为矢量：按「笔迹重心是否落在图片矩形内」判定整笔归属，松手把位移写进点坐标

31. **存储格式与内存格式字段名必须对齐**：`strokes` 在内存里是 `{mode,brush,color,size,alpha,pts:[{x,y,w}]}`，存进 localStorage 时压缩成 `{m,b,c,s,a,p:[[x,y,w]]}` 省空间。`drawThumb()` 一开始按内存格式去读存储数据，`st.pts` 全是 undefined → 包围盒算不出来 → 直接返回 false，卡片缩略图永远画不出来（表现为「占位图标」）。修法：加 `decodeStoredStroke()` 统一解码后再画。**任何跨「内存/持久化」边界读笔迹的地方都要先解码。**

32. **数学键盘按一下就自己收起，根因在自动识别**：数学键按下 → `mathInput` 的 `input` → 同步进 textarea → `checkAutoType()` → `looksLikeMath()` 判「不是数学」→ `setInputType('text')` → 走文字分支执行 `mathVirtualKeyboard.hide()`。按 `sin`/`cos`/`ln`/`α` 这类纯字母或希腊字母键必然触发（`looksLikeMath` 把「纯字母词」判为文字）。修法：`checkAutoType()` 开头加两道闸门——键盘可见时直接 return；`syncingFromMath` 为真时也 return。

33. **MathLive 键盘的光标键是 `[left]` / `[right]`**：直接写进 `layouts` 的 rows 数组即可，会渲染成 `class="action hide-shift"` + `data-command="performWithFeedback(moveToPreviousChar)"`，自带 SVG 箭头图标。注意它们的 class **不含 `MLK__keycap`**，用 `.MLK__keycap` 选择器查不到，要按 `[data-command*="moveToPreviousChar"]` 定位。测试时按钮必须派发 `pointerdown`+`pointerup`，单纯 `.click()` 对 MathLive 键盘无效。

34. **画布上的公式对象：点虚拟键盘会让 `math-field` 失焦 → 退出编辑**：`createMathObj` 把 `exitEdit` 挂在 `blur`/`focusout` 上，而点 MathLive 键盘必然让输入框失焦，于是「编辑态被取消 + read-only 设回去 + 键盘被 hide()」，按键根本输不进去（实测：双击进编辑后按 `5`，值仍是 `x^2`）。修法：失焦处理里判断 `mathVirtualKeyboard.visible`——键盘可见说明用户正在用键盘，把焦点还回去、不要 exitEdit。

35. **参数滑块必须锁定 y 范围**：`drawPlotToCanvas()` 每次都用采样自适应算 y 轴。带滑块时如果不锁定，`a*x^2` 在 a=1 和 a=3 下会各自归一化 → 曲线形状一模一样，用户拖动滑块"看不出任何变化"（实测像素数 978 vs 978）。修法：首次绘制后把返回的 `{ymin,ymax}` 存进 `dataset.ylo/yhi`，之后所有重绘都把它们作为 `yRange` 传入。序列化/恢复也要带上这两个字段。

36. **滑块面板不能放在 `imgLayer`**：函数图像本身在 `imgLayer`（z=0），而画布 `#canvas` 是 z=2，会盖住面板导致滑块点不到。面板必须挂 `#objLayer`（z=3），并在 `syncObjs()` 末尾调 `syncParamPanels()` 按图像的世界坐标跟随。

37. **文字编辑一次就换行，根因是 `toFixed(1)` 截断 + `overflow-wrap:anywhere`**：`exitEdit()` 原本无条件把当前宽度写进 `dataset.width`，而 `85.3333.toFixed(1) === '85.3'`，少掉 0.03px；`.text-obj` 又有 `max-width:400px` 和 `overflow-wrap:anywhere`，这 0.03px 的缺口足以把最后一个字挤到下一行。修法两条：
    - 没手动拉过宽度的文字**不锁宽度**（`delete dataset.width`，让 `width:max-content` 保持自适）
    - 手动拉过的（`dataset.manualWidth==='1'`）锁宽度时向上取整并留 0.5px 余量；`syncObjs()` 应用宽度时也加 0.5px

38. **公式对象上的按钮是「插入函数图像」，不是打开相册**：`.math-plotbtn`（编辑态 `.math-obj.editing .math-plotbtn` 显示，位于公式上方 `top:-30px`），点击走 `plotFromMathObj(el)`：读 `_mathField` 的 latex → `latexToExpr` → `funcSideOf` 取函数一侧 → 自变量恒为 x、其余字母当参数 → `createPlotObj` 画在公式正下方 16px 处、左边缘对齐，位置经 `clampWorldToViewport` 钳制。复用公式的 `linkId` 绑定（改 id 时同步改滑块 `followId`，否则滑块被当孤儿删掉）；已有绑定时只 `syncLinkedPlots` 重绘，重复点击不会堆叠。手机相册图片只从工具栏「插入图片」进入（`imageFile.onchange` 放到视口中心），`window.__imgAnchorEl` 锚点路径已删除。

39. **等式取哪一侧、自变量是谁——两个独立判定**：
    - `funcSideOf(expr)`：以前固定取等号右边，于是 `ax-1000=y` 被解析成 `y`（右边只有单个字母），既无自变量也无参数 → 滑块不出现。现在按内容判断：一侧是单个字母就取另一侧；否则取含 x 的一侧；都不含 x 取右边。三处调用要同步（`parseFuncText` / 画图按钮 / `syncLinkedPlots`）。
    - 自变量**恒为 x**：旧逻辑是"没有 x 就把第一个字母当自变量"，于是 `y=ln a` 里 `a` 成了自变量、参数为空、一条滑块都没有。现在 `varName` 固定 `'x'`，其余字母一律是参数（没有 x 时画出来是水平线，合法）。

40. **`ln` 必须先于"纯字母串拆乘法"处理**：`splitGluedName` 末尾有 `if(/^[a-zA-Z]{2,}$/.test(tok)) return tok.split('').join('*')`，而 `GLUED_FUNCS` 的前缀匹配要求 `tok.length > f.length`，`'ln'` 恰好相等、匹配不到 → 被拆成 `l*n`，`ln(a)` 变成 `l*n(a)`。修法：在函数开头加 `if(tok==='ln') return 'log'`。

41. **插入函数图像要做视口钳制**：`clampWorldToViewport(wx,wy,wpx,hpx)` 保证 380×260 的整块图落在可见区内（右边距 8px、顶部安全区 100px）。不做钳制时在画布靠下/靠右处插入，图会跑出屏幕，表现为"点了画图却看不见"。

---

42. **参数（滑块值）挂在图像对象上，不在公式标签上**：`deriveFromEl(host)` 从公式标签求导时，`host` 是 `.math-obj` 标签，`plotParamsOf(host)` 恒为 `null`。`createPlotObj(..., plotParamsOf(host))` 收到空参数 → 首次采样时 `a` 是 undefined，每个点都算出 NaN → 导函数图像整张空白，直到拖一下滑块 `onSlide` 才写入 `dataset.params` 并出现。修法：`const paramHost = plotParamsOf(host) ? host : hostPlot;` 再从 `paramHost` 取参数，并在首次绘制后用同一次绘制的返回值锁 `dataset.ylo/yhi`。判断依据：`.plot-obj[data-deriv-of]` 创建后立刻读 canvas 像素，应有 900+ 个曲线像素，且 `dataset.params` 为 `{"a":1}` 而不是 `null`。

43. **给公式插函数图像要复用公式的 linkId**：`createPlotObj` 每次都自造 `lnk...`，滑块按它挂 `dataset.followId`。要把图绑到既有公式上，就得改 `plot.dataset.linkId`，**并同步把已生成滑块的 `followId` 改成同一个值**，否则 `syncParamPanels` 找不到对应图像，会把滑块当孤儿删掉。

44. **编辑态里的按钮必须挂在 pointerdown 上执行，不能等 click**：函数图像按钮位于公式框外（top:-30px），真实设备上的事件顺序是
   `pointerdown → mousedown → 公式对象被选中 → math-field blur → exitEdit() → 移除 .editing → 按钮 display:none → pointerup/click 收不到`。
   所以 `.math-plotbtn` 在 pointerdown 里直接调 `plotFromMathObj(el)`，并置 `el._plotPress=true`，
   让 `onMfBlur` 提前返回、不退出编辑；`attachObjBehavior` 与触摸双击判定都要排除该按钮，否则按下会被当成拖动。
   **用 `.click()` 做的自动化测试发现不了这个问题**——它绕过了完整的指针序列；必须用 CDP `Input.dispatchMouseEvent`（press/release）或 `Input.dispatchTouchEvent` 复现。

45. **函数图像空白 = 表达式里有字母没有对应的参数值**：参数表缺项时 math.js 求值直接抛异常，采样点全变 NaN，画出来是一张白图（用户描述为"没有线"）。
   三个触发点：①公式从 `y=ln ax` 改成 `y=ln ax-b`，`syncLinkedPlots` 只沿用旧参数表，`b` 没有值；
   ②旧版本存下的笔记本身参数表就缺项，`restoreObjs` 重绘时又用存储里的旧参数；
   ③`log`/`sqrt` 在负区间返回复数对象，旧代码 `typeof v==='number'` 判定为 false → 也是 NaN。
   修法分三层：`createPlotObj` 创建时补齐、`drawPlotToCanvas` 求值作用域里兜底补齐（所有调用方共用）、
   复数结果虚部小于 1e-9 时取实部。**把补齐放在 drawPlotToCanvas 这一层最关键** —— 画图、拖滑块、恢复、导函数、刻度设置都走它。
   `restoreObjs` 里锁 y 范围重绘时必须用 `plotParamsOf(el)`（元素上已补齐的参数），不能用快照里的 `pParams`。

46. **`inputmode="none"` 是"禁止系统输入法"的开关，不能无条件写死**：之前为了不让系统键盘和自绘数学键盘抢输入，在面板 math-field 和每个公式对象上都设了 `inputmode="none"`，并在 focus 时反复设置。结果平板上点公式输入框、双击公式对象、双击文字对象全都弹不出输入法，字母一个都打不进去。
   正确做法是让两者互斥：`syncMathInputIme()` 在数学键盘可见时设 `none`、不可见时 `removeAttribute('inputmode')`，并在键盘显示/隐藏、模式切换、键盘按钮点击处都调用一次。
   数学键盘弹出后要**先 blur 再改属性**，否则已经弹出的系统输入法收不掉。
   另外 `startDrag()` 里的 `ev.preventDefault()` 会让安卓 WebView 认为手势已被消费，随后 `focus()` 也弹不出输入法 —— 所以文字/公式对象不调用 preventDefault（拖动靠 `touch-action:none` 和指针捕获就够了）。

47. **参数滑块可以收起，按钮贴在图像右下角**：`.slider-toggle` 是 26px 的圆形三角按钮，由 `createParamSliders` 创建、`syncParamPanels` 统一定位（和滑块同一套 `worldToScreen`，所以平移缩放自动跟随），收起状态记在图像元素的 `dataset.slidersCollapsed` 上。折叠时只把 `.param-panel` 设成 `display:none`，不删除，参数值不会丢。清理路径（`removeParamSliders`、两处改写 `followId` 的地方）都要同时处理 `.slider-toggle`，否则会留下孤儿按钮。

48. **导函数图要整块留在可视区内（参数滑块不钳制，见 55 条）**：导函数图默认排在原图下方（`+PLOT_H+60`），原图靠下时会直接掉出画布底边（实测导函数图 y 到 979、画布底边只有 795），连它自己的滑块和收起按钮都看不见也点不到。
   修法：求导时先用 `clampWorldToViewport` 判断是否越界，越界就改放到原图右侧，右侧也放不下再钳回视口内。
   **滑块面板曾经也用同样的钳制（超出底边就整体上移到 `maxTop = wrapH - 8 - totalH`），这个做法已废弃** —— 见第 55 条。
   注意 `.slider-toggle` 本身也定位在图像右下角外侧，检查可视性时要把按钮高度算进去。

49. **图像右侧的 y 范围滚动条**：`.yrange-bar`（10px 宽，贴图像右侧外沿 6px，贴边出界时收进内侧）由 `createYRangeBar` 创建、`syncYRangeBars` 定位，拖动 / 滚轮平移可见的 y 区间，双击恢复自动范围。做法是同时改 `dataset.ylo/yhi`（当前窗口）和 `dataset.yoff`（累计平移量，滑块位置靠它算），再 `redrawPlotCanvas` 重绘。
   三个坑：①条刚创建时还没布局，`offsetHeight` 是 0 → 除以它会让拖 1px 平移一整屏（实测 ylo 飞到 -51412），必须 `Math.max(60, offsetHeight)`；②创建后要主动调一次 `syncYRangeBars`（`requestAnimationFrame` 里），否则它停在左上角、高度 1px；③恢复笔记时改写 `linkId` 的同步**不能加 `pParams` 条件**——没有参数的图（如 `x^3`）pParams 是 null，不同步的话滚动条 `followId` 是旧 id，会被当成孤儿删掉。
   **拖动图像、拖手柄缩放图像时都要调用 `syncYRangeBars()`**：`onDragMove` 与拖手柄缩放的匿名 `pointermove` 监听器原本只调了 `syncParamPanels()`，漏了滚动条，表现为「图像移动了，右侧滚动条留在原地」。
   **滚动条位置必须钳进可视区**：放大后图像右边缘可能已在屏幕外，只做「收进图像内侧」仍会算出视口外的 x（实测捏合放大后 left=1296，视口只有 1280，整条看不见）。现在左右上下都夹紧：先贴图像右外沿，出界改贴内沿，再出界贴视口右边界，最后兜底 `margin`。

50. **数学键盘要能输入英文字母（参数 a/b/c 等）**：自绘键盘原本只有数字和函数名，用户点不出参数名。现在「数学」布局多一行常用参数 `a b c d k m n t`，并新增「字母」标签页（完整 a-z + `[backspace]`）。
   **为什么不去修系统输入法**：MathLive 渲染出来的内部编辑元素自带 `inputmode=none`（源码里写死的 `<span inputmode=none tabindex=0>`），在外层 `math-field` 上改 `inputmode` 无效，所以平板系统输入法在公式输入框里始终弹不出来。给自绘键盘补字母是绕开这个限制的最直接做法。
   `[backspace]` 渲染成 `.MLK__action`，不含 `MLK__keycap`，DOM 断言时不能用 keycap 选择器。

51. **最右上角的「返回主界面」按钮**：`#backHomeBtn` 放在顶栏 `.topbar` 的末尾（`#moreBtn` 之后），点击与左上角「笔记库」按钮同行为（`showLibrary()`：先 `flushCanvasSave()` 落盘、再 `saveCurrentNote()`、然后 `renderLibrary()` 切到笔记库）。注意 `showLibrary` 里有 flush，直接改 `currentNoteId` 或只切 DOM 会丢内容。

52. **手写识别（框选 → 百度公式识别 → 插入公式/文字）**：工具栏 `#recogTool` 是**独立按钮**，与套索互不影响（套索保持"双击选笔迹拖动 / 点图片 / 拖空白平移"）。点它进入 `mode='select'`，拖出矩形后 `finishSelection()` 直接调 `runRecognition()` 自动识别。
   `pickStrokesInRect()` 按整笔归属判定（重心在框内或 >60% 点在框内，与 `grabInkUnder` 同一规则，橡皮笔迹不参与）。`renderSelectionToPng()` 把选中的笔渲染成白底黑字 PNG（短边至少 80px、长边不超过 2000px），因为百度接口吃图片不吃笔画坐标。
   鉴权两步：`baiduAccessToken()` 用 API Key/Secret Key 调 `https://aip.baidubce.com/oauth/2.0/token` 换 token（有效期 30 天，缓存在 `__bdToken`）；再 `baiduFormula()` 把 base64 图片以 `application/x-www-form-urlencoded` 发到 `https://aip.baidubce.com/rest/2.0/ocr/v1/formula?access_token=...`，取 `formula_result[].words`（没有则拼 `words_result[].words`）。
   请求走 `httpRequest()`：优先 `window.Capacitor.Plugins.CapacitorHttp`（安卓 `native-bridge.js` 自带该插件，天然绕开跨域），浏览器环境退回 `fetch`（会被百度 CORS 拦，属正常）。
   密钥只存 `localStorage` 的 `hm_recog_cfg_v1`；源码里绝不含密钥。可选的内置默认值由 `www/recog-default.js` 提供（该文件在 `.gitignore` 里，打包后清空），`recogCfgGet()` 读不到本地配置时回退到 `window.RECOG_DEFAULT_CFG`。
   结果用可编辑确认卡片（`.recog-card`）预览，可在「公式 / 文字」间切换，确认后才插入。未配置密钥或识别失败时自动退回 `insertEditableFormulaAtSelection()`（放一个空的可编辑公式框），保证不会卡死。
   ⚠️ 百度该接口官方标注「已停止更新且即将下线」，保留离线兜底就是为了防这个。

52b. **手写识别改成智谱 GLM-4V-Flash 优先（v2.0，2026-11-26）**：百度公式接口识别质量差，且只出公式、不出文字。现在 `runRecognition()` 先看 `cfg.zhipuKey`：
   - 有智谱 Key → `zhipuOcr()` 调 `https://open.bigmodel.cn/api/paas/v4/chat/completions`（OpenAI 兼容，`model:'glm-4v-flash'`，`Authorization: Bearer <key>`），图片走 `image_url` 的 `data:image/png;base64,...`。Prompt 要求模型：公式用 `$$…$$` 包 LaTeX、普通文字原样、保持分行、潦草也按最可能读法给。
   - 没智谱 Key 才退回百度（`baiduFormula`）。
   - 401/403 时提示「智谱 Key 无效或已过期，去「更多 → 手写识别设置」换一个」，不是只甩 HTTP 码。

   `splitMixedContent()` 把模型输出切成 `[{type:'text'|'math', value}]`（兼容 `\[…\]`、`\(…\)`、`$$…$$` 三种公式标记），`showRecogCard(parts, anchor)` 按段渲染：每段一个「文字/公式」下拉 + 可编辑框（公式段是真 `math-field`）+「删掉这段」。插入时**纵向重排三次**（`syncObjs` → `relayout` → `rAF` → 120ms → 400ms）：MathLive 排版是异步的，刚建出来的高度偏小，不重排会让含 `\int`/`\frac` 的段压住下一段。CSS 类 `.rc-parts/.rc-part/.rc-part-bar/.rc-part-del/.rc-part-box/.rc-field/.rc-tag`。

   设置面板 `openRecogSettings()` 有「智谱 API Key」+「百度 API Key/Secret Key」两组。`recogCfgSet()` 改成**合并写入**（只改传入字段），否则保存百度会冲掉智谱。百度两项必须成对填，只填一个直接拦住。

   ⚠️ `httpRequest()` 的原生分支（CapacitorHttp）以前只处理 `form`，把 `body` 丢了 —— 安卓上 JSON 请求体会发空。现已补 `else if(body!=null) opts.data=body`。

   密钥注入：`_collab/scripts/inject-recog-key.py` 读 `D:pi\智谱密钥.txt`（整份即 key）和 `D:pi\百度密钥.txt`，有哪个带哪个。电脑端单文件版改用 `_collab/scripts/make-desktop-html.py` 生成（把 `<script src="recog-default.js">` 内联成 `window.RECOG_DEFAULT_CFG={...}`）。

53. **`.sel-box` 的生命周期有两个坑**：①`finishSelection()` 先把 `selDrag` 置空再调 `updateSelBox()`，而旧实现只认 `selDrag` → 框在"选中完成"的瞬间被隐藏，表现成"框选没生效"。现在 `updateSelBox()` 同时读 `selRectWorld`（世界坐标）并按 `worldToScreen` 重算屏幕位置。②选区框必须在 `redrawAll()` 里跟着重画，否则平移缩放后框仍停在旧位置，和笔迹错位。

54. **「整笔擦除」在矢量重构后一直没实现**：`eraseType`（stroke | precise）只在橡皮面板里被赋值，任何地方都没使用，两种橡皮模式行为完全一样（都是 destination-out 像素擦除）。现在 `commitStroke` 里按 `eraseType==='stroke'` 走 `eraseStrokesAlongPath`：橡皮路径不进入 `strokes`，而是把「点列到橡皮折线距离 <= 橡皮半径+笔迹半宽」的笔整笔删掉（`strokeTouchesPath`，复用 `distPointSeg`）。删除整笔靠 undo 栈兜底可撤销。
    **交互分工（v2.0 定稿）**：套索 = 双击笔迹选中后可拖动（`hitStrokeAt` + `selectedStrokes`，`activateTool` 切工具时清空）、点图片选图片、拖空白平移；「框选识别」按钮 = 拖方框圈笔迹，松手自动调百度识别（`finishSelection` → `runRecognition`）。两条路各自独立，别再把它们合并。

55. **参数滑块绝对不能做视口钳制**（和 49 条的滚动条是同一个病）：`syncParamPanels` 原来会把整组面板"压"进画布底边 —— 算出 `maxTop = wrapH - 8 - totalH`，`startTop > maxTop` 就整体上移。后果是**平移画布时图像动了、滑块却钉在屏幕边缘不动**，用户描述为"划屏幕滑块卡在边缘"，和之前 `.yrange-bar` 卡边缘一模一样。
   修法：直接 `let accTop = base.y;`，完全按 `worldToScreen` 世界锚定，图像跑出屏幕滑块就跟着跑出去。
   判断依据：平移后 `plot.getBoundingClientRect().bottom` 与第一个 `.param-panel` 的 `top` 应始终相差约 6px×scale；若面板被钳住，这个差值会随平移不断变大。
   **凡是"跟着画布对象走"的悬浮 UI（滑块、滚动条、收起按钮），一律世界锚定，不得钳进视口。** 只有"插入时一次性定位"的东西（函数图像、导函数图）才用 `clampWorldToViewport`。

56. **图片带墨必须是「落笔时归属」，不能按位置临时判定**（2026-11-26）：`grabInkUnder` 原来在**拖动开始时**按当前位置判断 —— "笔迹重心落在图片矩形内" 或 "超过 60% 的点在矩形内" 就整笔归图片。结果：把图片拖到已写好的笔记上方，那些笔记的重心恰好落进图片范围，**整块被吸走**，用户描述为"笔记附着到图片上"。
   修法：`st.owner` 记录落笔瞬间压在哪张图片上（`markDrawHit` 在 `onDrawStart` 里取 `hitImgObjAt`，`commitStroke` 写进 `curStroke.owner`）；`grabInkUnder` 只收 `st.owner === 图片.ownerId` 的笔迹。图片用 `dataset.ownerId`（`im1`、`im2`…）身份，拖动/重绘都不变。
   **归属必须持久化**：笔迹存 `{o:ownerId}`，图片存 `ownerId`，否则重开笔记归属全断。恢复时还要把 `imgOwnerSeq` 推到已用 id 之后，否则新图会生成重复 id 把别人的墨认走。
   三个易错点：① 橡皮不参与归属；② 函数图像（`plot-obj`）不参与带墨，只有 `img-obj`；③ 老存档没有 `o` 字段 → `owner` 为 `undefined` → 永不跟随图片，这是安全的方向。
   验证方法：在图片外写字 → 存盘看 `strokes[i].o` 应为缺失；在图片内写字 → 应为 `im5`；再拖图，前者坐标不变、后者跟着走。

57. **图片尺寸存档字段一直是错的**（2026-11-26）：`serializeObjs` 读 `dataset.width`，而 `createImageObj` / `resize` 写的是 `dataset.w` / `dataset.h` —— 图片尺寸**从来没被保存过**，重开笔记就退回自然尺寸。修法是 `kind==='image'` 时读 `dataset.w`。
   另外 `createImageObj` 的 `img.onload` 会按自然尺寸重算宽度，**异步覆盖** `restoreObjs` 刚写回的存档值，所以恢复尺寸必须在 `onload` 之后再写一次（`reapply`，同时挂 `load` 事件和 `setTimeout(…,0)`）。

58. **文字/公式的框尺寸：只有 `max-width` 该跟缩放，其余一律保持原值**（2026-11-26，改错两轮才定稿）
   用户报了两轮：先是「插入的公式包括所有输入的文本放大缩小后会显示不全」，改完变成「放大后字母没多大这个框怎么占地方这么多」，再改又变成「怎么又变长了」。**绕了三圈，根因是我把「一个真 bug」当成了「一类 bug」**。
   **唯一的真 bug**：`.text-obj` 的 `max-width:400px` 是屏幕像素常量，而字号是 `dataset.fontSize * scale` 动态算的。放大 2 倍后字大了一倍、400px 折行上限没变，一行长文字被强行拆成好几行（= 用户说的「显示不全」）。
   **其余尺寸本来都没问题，是 v3.1 把它们改坏的** ——
   - v3.1：一刀切 `calc(Npx * var(--obj-sc,1))`。其中 `padding:calc(6px*var(--obj-sc))` 是缩放平方（font-size 已乘过一次 scale），`min-height:calc(1.6em*var(--obj-sc))` 更是平方（em 本身就随字号），3 倍时单字母框被撑到 240×259px → 用户报「框占地方」。
   - v3.2：改成 `padding:0.22em` + `min-width:32px`。框不再爆炸，但 `em` 跟着字号膨胀，3 倍时上下边距从固定的 8px 涨到 23.8px，框比 v3.0 高出 12–16px → 用户报「又变长了」。
   - v3.3（定稿）：**padding / min-width / min-height 全部恢复 v3.0 原值**（text: `4px 6px` / `60px`；math: `6px 8px` / `80px` / `1.6em`；`math-field{min-width:60px}`），只把 `max-width` 写成 `calc(400px * var(--obj-sc,1))`。公式没有 max-width（数学式不该折行），所以 `.math-obj` 里一个 `--obj-sc` 都不用。
   **结论式的教训**：用户说「显示不全」时，先问「是裁掉了还是被拆行了」，别把可见尺寸一起改；凡是 `padding` / `min-width` 这类跟内容无关的框内衬，一律不要碰缩放。
   **判据**：单字母框尺寸必须与 v3.0 一致 —— text 在 0.3/1/2/3 倍下应为 60×18 / 60×36 / 60×62 / 60×88，math 为 80×34 / 80×51 / 80×77 / 80×103。长文字 `max-width` 应为 120/400/800/1200（行数恒为 2）。**一旦这四个数字和 v3.0 不同，就是又改坏了。**

59. **图像左下角的「x 区间」按钮（`.xrange-btn`）**（2026-11-26）：用户报「左下角的函数x范围调整也没了」。v3.0 的 `c75e722` 把 `.yrange-bar` 整个改造成 y 轴滚动条时，把原来的 x 区间按钮样式和逻辑一起删了（旧实现在 `_collab/backup/index_before_int_engine_1126.html:411`）。
   现在是独立的 26×26 斜体「x」按钮：`createXRangeBtn()` 创建、`syncXRangeBtns()` 按 `worldToScreen` 定位到图像左下角内侧 4px（和 y 条一样**纯世界锚定**，不钳视口），点击走 `openPlotSettings(plot)` —— 和双击图像同一入口。
   `pointerdown` 里必须 `stopPropagation + preventDefault`，否则画布把它当成「开始拖动画板」。
   `linkId` 重绑的三条路径都要带上它：创建后 `requestAnimationFrame` 里主动 `syncXRangeBtns()` 一次（否则停在左上角）、删除图像时连带删除、`restoreObjs` 与 `syncLinkedPlots` 里改写 `followId`。
   验证：图像 (676,484,380×260) → 按钮 (680,711,26×26)；点开面板改 x 为 −5~5 后 `dataset.xmin/xmax` 正确、toast 正确；删图像时按钮与 y 条一起消失；存档重开 `xb/yb` 各 1 个、x 范围保持。


## 九、给接手者的行为准则

1. **全程简体中文**回复用户（代码/命令/路径保持原文）。
2. 改完 `www/index.html` **自动打包覆盖 `D:\手写备忘录.apk`**，不用问。
3. 不要打断用户测试；用户说"慢"时说明他等急了，**直接说结论和进度，少解释**。
4. 用户描述简略（"会错意思了"、"现在插入的图片改不了大小"），要**结合上下文推断真实意图**，必要时先确认再动手。
5. **不要自作主张加功能**。用户说过"不要乱加笔按照官网来"。
6. 改动前备份到 `_collab/backup/`，改完整理清理（移除调试探针、临时文件）。
7. 用户的平板没有 Google 服务，**不要推荐任何依赖 GMS 的方案**。
8. **每次任务结束必须删除本次产生的截图**（Playwright 截图、`.playwright-mcp/`、散落的 `*.png`）和临时脚本。用户已明确要求过两次。
9. **每次打包要同时更新三个 APK**：`D:\手写备忘录.apk`、`D:\亡灵数学画板-内置密钥版.apk`、`D:\亡灵数学画板-通用版.apk`。只更新一个，用户会装错包以为没修好。
10. **改 UI 尺寸类问题前，先确认自己能不能看见截图**。见第十节第 1 条。

---

## 十、交接须知（2026-11-26 v3.3 定稿时补）

### 1. 模型可能没有视觉 —— 这直接导致了三轮返工

2026-11-26 那次「框比字大」的问题，我在 deepseek 模型下**看不到任何截图**
（`Read` 一个 png 返回空、连纯色测试图也读不出来），只能靠 `getBoundingClientRect()` 数字去猜，
结果 v3.1 → v3.2 → v3.3 绕了三圈，用户明确表达了不满（「我服了」「你能不能改好」）。

**接手时先自检**：

```bash
python -c "
from PIL import Image, ImageDraw
im = Image.new('RGB',(300,100),(255,255,255))
d = ImageDraw.Draw(im)
d.rectangle([10,10,140,90], fill=(220,30,30))    # 左：红
d.rectangle([160,10,290,90], fill=(30,80,220))   # 右：蓝
im.save('vis_test.png')
"
```

然后 `Read 'vis_test.png'`：

- 能看出「左边红方块、右边蓝方块」→ **有视觉**，按第一条办。
- 返回 `(no output)`（哪怕文件明明是 403 字节的有效 PNG）→ **没视觉**，按第二条办。

⚠️ 注意：`/model` 切换成 Opus 也**不一定有用** —— 如果环境变量 `ANTHROPIC_MODEL` 还指着
非视觉模型（如 `deepseek-v4.1-flash`），请求仍然走那条链路。先 `echo "$ANTHROPIC_MODEL"` 查一下，
清掉它并**重开进程**（不是 `/model` 切换）才生效。

- **有视觉**：先截图看现象，再动手。用户说的「变长了」一眼就能分辨是高还是宽。
- **没视觉**：**不要靠改参数试**。直接问用户三件事 ——
  ①  是高度变大还是宽度变大？② 大概几倍？③ 这个对象被拖过手柄改宽度吗？
  然后**用测量数字核对**，别改代码。

判断依据写在第八节第 58 条：单字母框尺寸一旦偏离 v3.0 那四组数字，就是改坏了。

### 2. 当前版本状态（v3.3）

- `www/index.html` 8615 行 / 373,814 字节，md5 `c286edd5afb69ddabcbfe946d19cf6ac`
- `versionCode 11262145` / `versionName "3.3"`
- 三个包都已打好并校验一致；`www/recog-default.js` 已清空（0 字节）
- **未解决的疑问**：用户最后一次报「怎么又变长了」，我用测量确认 v3.3 的框尺寸已经和 v3.0 完全一致，
  但因为看不见图，**没有拿到用户的再次确认**。如果接手时用户仍说有问题，
  按第 1 条先确认视觉能力，再问是高度还是宽度。

### 3. 一次改动的完整动作清单

1. 改 `www/index.html`（唯一源码，别拆文件）
2. 备份到 `_collab/backup/`（改前）
3. 递增 `android/app/build.gradle` 的 `versionCode`（月日时分）和 `versionName`
4. 按第四节流程打三个包 + 校验 md5 + 清空密钥 + 重新生成带密钥 HTML
5. 更新 README.md 的版本历史和开发记录
6. 删除本次截图和临时文件

### 4. 用户沟通风格

- 描述极简，常只说一句（「左下角的函数x范围调整也没了」「怎么又变长了」）。
- **讨厌反复**。同一个问题改两次还没对，就该停下来问清楚，而不是继续调参数。
- 说「我换一个」时是换模型，不是换需求 —— 他要的是可交接的文档。
