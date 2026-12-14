# Linux 网络原理与实战

这是可本地运行和修改的完整学习网站，包含 20 章、227 页、62 处配图和 58 份实验文件。第十七章是 Kubernetes 网络专题，从第 158 页开始。

新增第 6.4 节与第三阶段之后的附录 A。第二阶段其他节的补讲建议见根目录 `STAGE2.md`。本版不改动 20 章的章号。旧的网页章节链接仍可使用。

- [第二阶段补讲提纲](http://127.0.0.1:3000/assets/stage2.html) 也可以在本地打开 `site/assets/stage2.html`。修改 `STAGE2.md` 后可单独运行 `python3 outline.py` 更新这个页面。
- [第 6.4 节　从 TCP 攻击理解内核防护](http://127.0.0.1:3000/#s6-4)
- [四组离线诊断练习](http://127.0.0.1:3000/#tcpClinic)
- [附录 A　网络内核参数](http://127.0.0.1:3000/#a-1)
- 新增内容单独收在 `site/downloads/linux-network-tcp-sysctl.pdf`。分册保留全书页码，第 48 页后直接接第 125 页。

## 直接阅读

完整解压 ZIP 后，双击 `site/index.html`。请保留旁边的 `assets` 和 `downloads` 文件夹。打开“下载资料”可以下载 PDF、Word 和实验文件。主站内容、搜索、练习、插图和交互推演均在本机运行。点击外部参考资料才需要联网。

日常阅读不需要安装任何开发依赖。若浏览器限制本地文件，推荐按下面的方式启动服务。网页不会自动执行教材中的 Linux 或 Kubernetes 命令。

## 本地启动

安装了 Python 3.8 或更新版本时，在包含 `serve.py` 的项目目录打开终端。启动和使用服务只依赖 Python 标准库。

| 系统 | 启动命令 |
| --- | --- |
| Windows | `py -3 serve.py --open`，也可双击 `start.bat` |
| macOS 或 Linux | `python3 serve.py --open`，也可执行 `sh start.command` |

服务只监听本机回环地址。按 Ctrl+C 关闭服务。去掉 `--open` 可以阻止自动打开浏览器。

- [全书首页](http://127.0.0.1:3000/)
- [第十七章目录](http://127.0.0.1:3000/#p74)
- [Service 报文推演](http://127.0.0.1:3000/#pathLab)
- [共享网卡选路推演](http://127.0.0.1:3000/#eniLab)
- [全局路由推演](http://127.0.0.1:3000/#grLab)

若 3000 端口已被占用，改用 `python3 serve.py --port 3001 --open`。Windows 可将 `python3` 换为 `py -3`。以终端打印的地址为准。明暗主题和部分练习答案由浏览器保存在当前站点，切换端口、从云端迁移到本机或从文件模式切换到 HTTP 后，不会自动同步。

## 项目结构

| 路径 | 用途 |
| --- | --- |
| `site/index.html` | 静态入口和可读正文。直接编辑可即时预览。重新构建会覆盖它。 |
| `site/assets/reader.js` | 原生 JavaScript，控制目录、搜索、主题、图示、习题和转发推演。 |
| `site/assets/style.css` | 桌面、移动端、深色与打印样式。 |
| `site/assets/data.js` | 由讲义生成的索引、习题答案和包回放数据。 |
| `site/assets/images/` | 58 张不同的 PNG 图，部分图在多个页面复用。 |
| `site/downloads/` | 全书与分册 PDF、Word、实验 ZIP。 |
| `serve.py` 与 `archive.py` | 回环地址 HTTP 服务与离线学习包生成逻辑。 |
| `lab/` | Bash、Python、YAML、Dockerfile、规则示例、CSV 与抓包样本。先读 `lab/README.txt`。 |
| `src/` | 教材源稿、Word 排版、网页模板、插图程序、PDF 导出与核对逻辑。 |
| `build.py` | 项目构建入口，支持分别重建网页、讲义、插图及学习包。 |
| `tests/` | 离线资源、本地 HTTP、下载及可选浏览器测试。 |

`site/` 可以单独复制到静态网站目录，也可用自选静态文件服务器托管。CSS、JS、图片和下载文件全部使用相对地址。自带的 `serve.py` 还会在“下载资料”中增加“完整学习包”，在请求时打包网页、文档和实验。该学习包面向读者。保留当前源码 ZIP 可以继续编辑生成器。

## 如何修改

修改 `site/assets/style.css` 或 `site/assets/reader.js` 后刷新浏览器即可。没有 npm、数据库、外部字体 CDN 或云 API 密钥依赖。

要长期维护内容，优先编辑下表中的源文件，然后在项目根目录执行构建。脚本会在临时目录里生成新文件，校验完成后再复制到 `site/`。请先备份对生成文件所做的手工修改。

| 目标 | 编辑位置 |
| --- | --- |
| 页面外壳和下载菜单 | `src/template.html` |
| 网页渲染、目录锚点和交互卡片 | `src/reader.py`，对应模块的 HTML 片段 |
| 页码、章节顺序和兼容旧链接 | `src/build.py`、`src/catalog.py`、`src/kmeta.py` |
| 第 1 至 2 章 | `src/old02.py` 至 `src/old09.py` 以及 `src/build.py` |
| 第 3 至 8 章 | `src/routing.py`、`src/transport.py`、`src/application.py` |
| 第 6.4 节与附录 A | `src/tcp_defense.py`、`src/tcp_clinic.html` 和 `src/sysctls.py` |
| 第 9 至 13 章 | `src/c09.py` 至 `src/c13.py`、`src/core*.py`、`src/format3.py` |
| 第 14 至 16 章 | `src/virtual.py`、`src/policy.py`、`src/docker.py` |
| 第 17 章 | `src/k1.txt` 至 `src/k4.txt`、`src/cluster.py`、`src/kmeta.py` |
| 第 18 至 20 章 | `src/kernel.py`、`src/observe.py`、`src/cases.py` |
| 习题、附录和参考资料 | `src/review.py`、`src/old12.py` 至 `src/old15.py`、`src/appendix.py`、`src/practice.py`、`src/extra.py` |
| 选路与连接跟踪回放 | `src/frames.json` 和 `src/tcp.json` |
| 制图、Word 排版、PDF 书签和表单 | `src/figures/`、`src/base.py`、`src/publish.py` |

例如要修改云网卡策略路由案例，搜索 `src/k2.txt` 中的 `@@175`。双换行分隔内容，`#` 标记小标题，`>` 标记命令，`%` 引用插图，`|` 定义表格，`!` 为补充说明，`~` 为参考链接。网页中配套的计算逻辑在 `reader.js` 的 `drawEniRoute` 中。教材采用固定分页，增减整页时需要同步调整目录、页码映射、导航脚本、PDF 书签和对应测试。

## 可选的重新构建

以下操作仅在修改源稿或需要重新生成讲义时使用。建议使用 Python 3.12 和独立虚拟环境。

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-web.txt
python build.py web
```

Windows 的 PowerShell 可直接调用虚拟环境中的解释器。

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-web.txt
.\.venv\Scripts\python.exe build.py web
```

| 命令 | 更新内容 |
| --- | --- |
| `python build.py web` | 利用现有配图更新 HTML、网页数据、Word 和实验 ZIP。保留现有 PDF。 |
| `python build.py labs` | 只重新打包实验，新增实验时先更新 `src/lab-files.txt`。仅需标准库。 |
| `python build.py bundle` | 将现有静态站和配套实验打包到 `dist/linux-network-01-20.zip`。仅需标准库。 |
| `python build.py figures` | 重画 PNG，按 `src/figures/files.txt` 选用图。 |
| `python build.py pdf` | 更新网页、Word、全书与分册 PDF。复用现有 PNG。 |
| `python build.py all` | 先重画插图，再生成网页、Word、PDF 与实验 ZIP。 |

完整构建在 Linux 上验证过。先安装 `requirements.txt` 里的依赖，并准备 LibreOffice Writer、Noto Sans CJK SC、Liberation Sans、Liberation Mono 与 DejaVu Sans Mono 字体。制图脚本默认读取 Debian 或 Ubuntu 的字体路径，其他系统可以修改 `src/figures/` 下的字体路径，或选择复用现有 PNG。若 LibreOffice 没有加入 PATH，可设置 `SOFFICE` 环境变量指向实际可执行文件。

```sh
python -m pip install -r requirements.txt
python build.py all
```

生成器会检查全书页数、导航书签、选路表答案及表单。不同版本的 LibreOffice 或字体替换可能导致换页变化，若校验中止，应先检查相应字体与分页。项目已经包含构建好的文件，可直接阅读。

## 验证和实验

运行 `python3 tests/smoke.py` 检查本地页面、锚点、所有引用资源和两种 ZIP 下载。测试会临时使用随机回环端口，结束后释放。测试中会检查源码地址返回 404，属于预期行为。

可选浏览器测试需要 Playwright。安装后执行 `python -m playwright install chromium` 和 `python tests/browser.py`，也可将 `CHROMIUM` 环境变量设为已有 Chromium 可执行文件的路径。测试会检查两种窗口宽度、搜索、交互推演与 PDF 下载。

两个无需管理员权限的离线例子可以从项目根目录直接运行。

```sh
python3 lab/cluster/pathlab.py eni --fault missing-local
python3 lab/cluster/pathlab.py gr --fault missing-return
```

讲义中其他实验默认从 `lab/` 目录执行。请先阅读相关 README。涉及路由、防火墙、网络命名空间和 Kubernetes 资源变更的操作，只在专用实验虚拟机或测试集群运行。
