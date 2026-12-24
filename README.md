# tailscale-android-cn-abi

把 [tailscale/tailscale-android](https://github.com/tailscale/tailscale-android) 的官方客户端改成**按 CPU 架构拆分发布**、且**默认界面为简体中文**的构建流水线。

本仓库本身不含上游源码，只包含：

| 路径 | 作用 |
| --- | --- |
| `.github/workflows/sync-build.yml` | 定时拉取上游 `main`，打补丁并注入中文翻译，构建 4 个架构的 APK 并发布 Release |
| `patches/0001-abi-splits.patch` | 给上游 `android/build.gradle.kts` 增加 Gradle ABI splits 配置 |
| `scripts/zh_cn.py` | 从上游英文 `strings.xml` 生成完整简体中文翻译，自动校验格式占位符 |
| `scripts/*.sh` | 在 Windows（Git Bash）上本地构建的辅助脚本 |

## 产出的 APK

一次构建产出 4 个只含单一架构原生库的安装包：

```
android-armeabi-v7a-release.apk    # 32 位 ARM
android-arm64-v8a-release.apk      # 64 位 ARM（主流手机）
android-x86-release.apk            # x86
android-x86_64-release.apk         # x86_64
```

包名仍为 `com.tailscale.ipn`，因此与官方版互相冲突：安装自编译版前需要先卸载官方版。

## 自动构建的工作方式

0. **先检查上游是否有更新**（定时触发默认启用 `check_only` 语义）：用 `git ls-remote` 取上游最新 commit，若对应的 Release `upstream-<上游短哈希>` 已存在且 4 个 APK 齐全，则直接跳过整个构建 job（几秒完成，不消耗构建时间）；上游有新提交时才构建。手动 Run workflow 默认强制构建，方便在修改补丁或翻译后重新出包；
1. 需要构建时，`git clone --depth 1` 拉取上游最新 `main`；
2. 应用 `patches/0001-abi-splits.patch`（用 `git apply --3way`，上游小改动可自动三方合并）；
3. 运行 `scripts/zh_cn.py`，把上游英文 `strings.xml` 全文译成简体中文并覆盖默认资源（原英文备份到 `values-en/`），使 app 无论系统语言是什么都默认显示中文；
4. 用 `sdkmanager` 安装所需 SDK 组件（platform、build-tools、NDK 23.1）；
5. `make libtailscale` 用 gomobile 把 Go 核心编成含全部 ABI 的 `libtailscale.aar`；
6. `./gradlew assembleRelease -PsplitAbis=armeabi-v7a,arm64-v8a,x86,x86_64` 打出 4 个 APK；
7. 用 `apksigner`（v2/v3 签名方案）签名，产物上传为 workflow artifact；
8. 若配置了签名密钥，同时发布到 GitHub Release，tag 形如 `upstream-<上游短哈希>`。

## 简体中文界面

上游源码只有一份英文 `strings.xml`，因此官方客户端即使装在中文系统上也显示英文。本流水线在每次构建时由 `scripts/zh_cn.py` 注入简体中文翻译：

- 完整翻译上游全部可翻译字符串（约 348 条），原文保留在 `values-en/`；
- 脚本按字符串名逐一映射，并校验 `%s`、`%1$s`、`%d` 等格式占位符与英文原文完全一致，占位符不匹配会直接报错中断构建，避免运行时崩溃；
- 中文写入默认 `values/strings.xml`，所以默认语言就是中文；把系统语言切到英文（values-en）仍可显示英文；
- 上游新增但字典里尚无对应翻译的字符串会保留英文原样，不会破坏编译；需要时把新条目补进 `scripts/zh_cn.py` 的映射表即可。

## 需要配置的仓库 Secret

在仓库 `Settings → Secrets and variables → Actions` 中新增：

| Secret | 说明 |
| --- | --- |
| `JKS_BASE64` | 签名用的 keystore（`.jks`）的 base64 编码 |
| `JKS_PASSWORD` | keystore 密码 |
| `JKS_KEY_ALIAS` | 密钥别名，默认 `tailscale`（可省略） |

生成 keystore 与 base64：

```bash
keytool -genkeypair -v -keystore release.jks -alias tailscale \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -storepass '<你的密码>' -keypass '<你的密码>' \
  -dname "CN=Your Name, O=Your Org, C=CN"

base64 -w0 release.jks
```

没有配置密钥时流水线仍会运行，但只产出**未签名**的 APK（无法直接安装）。

> 注意：更换 keystore 后，已安装旧签名的应用无法原地升级，需要先卸载。

## 手动触发

仓库首页的 **Actions → Sync upstream & build APKs → Run workflow**，可指定上游 ref（例如 `main`、某个 tag）、是否发布 Release，以及 `check_only`：

- 默认（不勾 `check_only`）：强制构建，忽略上游是否更新；
- 勾选 `check_only`：只执行与定时任务相同的上游更新检查，几秒出结论，不启动构建（可用来确认上游有没有新提交）。定时触发始终按此语义运行，无需手动勾选。

## 本地构建（Windows）

`scripts/` 下是本机验证过的 Windows 构建脚本，需要 Go 1.27.5、JDK 21、Android SDK 与 NDK 23.1.7779620：

```bash
bash scripts/build-all-windows.sh arm64-v8a
```

脚本会依次执行 `gomobile bind` → 剥离符号 → Gradle 打包 → 收集/签名到 `dist/`。
仓库内的脚本假定源码位于本仓库的同级目录（即上游源码 checkout 放在上一级），必要时按注释调整路径即可。

## 许可与致谢

补丁与脚本基于 Tailscale Android 开源客户端开发，沿用上游的 BSD 3-Clause 许可证（见上游仓库 `LICENSE` 与 `PATENTS`）。
Tailscale 与 WireGuard 是 Jason A. Donenfeld / Tailscale Inc. 的注册商标，本仓库与 Tailscale 官方无关。
