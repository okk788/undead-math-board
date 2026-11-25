 # 手写备忘录 (Handwritten Memo)

 > ⚠️ **接手开发请先读 [`PROJECT.md`](PROJECT.md)** —— 那里有完整的架构说明、实现细节、踩坑记录和行为准则。
 > 本 README 是早期的简单版本，功能列表已过时。

 一个基于 Capacitor 的手写笔记 Android 应用，支持手写/画笔/橡皮擦，画布可缩放拖动。

 ## 技术栈

 - **框架**: Capacitor 8 + Android
 - **前端**: 纯 HTML/CSS/JS（Canvas 2D）
 - **构建**: Gradle 8 + Android SDK 34
 - **Java**: OpenJDK 21 (Temurin)

 ## 项目结构

 ```
 ├── www/index.html      # 主应用（手写画布 + UI）
 ├── android/            # Android 原生项目（Capacitor 生成）
 ├── capacitor.config.json
 ├── package.json
 └── .gitignore
 ```

 ## 环境搭建

 需要安装：
 - Node.js
 - Java JDK 21 (Temurin)
 - Android SDK (platform-tools, build-tools 34, platform 34)

 环境变量：
 - `JAVA_HOME` = `C:\Program Files\Eclipse Adoptium\jdk-21.0.13.10002-hotspot`
 - `ANDROID_HOME` = `D:\Android\sdk`

 ## 开发

 修改 `www/index.html`，然后：

 ```bash
 npm install
 npx cap sync android
 ```

 浏览器预览：直接打开 `www/index.html`

 ## 构建 APK

 ```bash
 cd android
 gradlew assembleDebug
 ```

 APK 输出：`android/app/build/outputs/apk/debug/app-debug.apk`

 ## 当前功能 (v1.0)

 - 左侧可收起工具栏
 - 画笔模式（单指写字，颜色/粗细可调）
 - 橡皮擦模式（圆形半透明光标，粗细独立调节）
 - 拖动模式（单指平移画布）
 - 双指缩放 + 拖动
 - 鼠标滚轮缩放
 - 浅浅的 1cm 校准网格线
 - 保存为 PNG 图片
 - 偏黄色暖色调背景

 ## 已知问题

 - 手机端触摸可能不灵敏（待验证）
 - `node_modules` 被误提交到 Git，可后续清理
 - 构建路径含中文需 `android.overridePathCheck=true`

 ## Git 仓库

 用户名：okk
 邮箱：3536057198@qq.com
 分支：master
