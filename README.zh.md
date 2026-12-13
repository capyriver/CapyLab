<p align="center"><a href="README.md">English</a> &nbsp;·&nbsp; <b>简体中文</b> &nbsp;·&nbsp; <a href="README.ru.md">Русский</a> &nbsp;·&nbsp; <a href="README.kk.md">Қазақша</a></p>

<p align="center">
  <img src="https://raw.githubusercontent.com/capyriver/Capy/main/assets/capy.gif" width="100%" alt="Capy — animated capybara at sunset" />
</p>

<h1 align="center">CapyLab</h1>

<p align="center">
  <b>让本地模型使用真实浏览器。</b><br />
  使用 Chrome、Edge、Brave 或 Chromium 中的任意一个。一条命令，无需 MCP 或连接器。
</p>

<p align="center">
  <a href="#快速开始"><img src="assets/icons/capy-rocket.svg" width="22" height="22" alt="" /> 快速开始</a>
  &nbsp;·&nbsp;
  <a href="#新功能"><img src="assets/icons/capy-window.svg" width="22" height="22" alt="" /> 新功能</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/capyriver/CapyLab/blob/main/docs/capylab-setup.md"><img src="assets/icons/capy-plug.svg" width="22" height="22" alt="" /> 设置</a>
  &nbsp;·&nbsp;
  <a href="#常见问题"><img src="assets/icons/capy-question.svg" width="22" height="22" alt="" /> 常见问题</a>
  &nbsp;·&nbsp;
  <a href="#实用选项与练习任务">命令</a>
  <br />
  <a href="https://github.com/capyriver/CapyLab/releases">Releases</a>
  &nbsp;·&nbsp;
  <a href="https://pypi.org/project/capylab/">PyPI</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/capyriver">CapyRiver</a>
  &nbsp;·&nbsp;
  <a href="https://t.me/CapyRiver">Telegram</a>
</p>

<p align="center">
  <a href="https://github.com/capyriver/CapyLab/releases/latest"><img src="https://img.shields.io/github/v/release/capyriver/CapyLab?label=release&amp;logo=github&amp;style=flat&amp;color=9b452d" height="22" alt="Latest GitHub release" /></a>
  <a href="https://pypi.org/project/capylab/"><img src="https://img.shields.io/pypi/v/capylab?label=PyPI&amp;logo=pypi&amp;style=flat&amp;color=9b452d" height="22" alt="Latest PyPI version" /></a>
  <a href="https://github.com/capyriver/CapyLab/actions/workflows/ci.yml?query=branch%3Amain"><img src="https://img.shields.io/github/actions/workflow/status/capyriver/CapyLab/ci.yml?branch=main&amp;label=CI&amp;logo=githubactions&amp;style=flat" height="22" alt="CI status on main" /></a>
  <br />
  <a href="https://github.com/capyriver/CapyLab/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/Python-3.10%2B-8f4529?logo=python&amp;logoColor=white&amp;style=flat" height="22" alt="Python 3.10 or later" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-8f4529?style=flat" height="22" alt="MIT License" /></a>
  <a href="https://github.com/capyriver/CapyLab/blob/main/docs/capylab-setup.md"><img src="https://img.shields.io/badge/browser%20only-no%20MCP-8f4529?style=flat" height="22" alt="Browser only; no MCP required" /></a>
</p>

---

CapyLab 为本地模型接入真实浏览器，直接操控 Chrome、Edge、Brave 或 Chromium，无需 MCP 或连接器。

[快速开始](#快速开始) · [新功能](#新功能) · [功能](#功能) · [设置与故障排查](#设置与故障排查) · [常见问题](#常见问题) · [命令](#实用选项与练习任务) · [工作原理](#工作原理)

## 快速开始

<img src="assets/icons/capy-rocket.svg" width="28" height="28" alt="" /> 安装 [uv](https://docs.astral.sh/uv/)。浏览器**只需一个**：Chrome、Edge、Brave 或 Chromium。已有其中一个就不用再安装。在这台电脑上启动 Ollama，并准备一个已安装的模型，然后运行：

```sh
uvx capylab
```

在提示符中输入任务，例如：**打开 https://example.com/ 并告诉我页面标题。** 预期标题为 **Example Domain**。

## 新功能

**3.1.0.0** 默认在后台运行。调试时可用 `--show-browser` 显示浏览器。[自定义本地聊天应用](docs/custom-local-chats.md) 可通过标准输入输出连接，无需模型服务器。

## 功能

模型可以打开网页、读取可见内容、点击按钮和链接、填写表单字段（输入时不提交）、滚动和返回。CapyLab 会校验操作和当前控件编号；效果因模型而异。

## 工作原理

- CapyLab 使用独立浏览器配置启动 Chromium 系列浏览器，并通过本机回环地址上的 Chrome DevTools 协议（CDP）连接。
- 它从 DOM 读取可见的页面文字和交互控件，将精简且带编号的页面快照发送给本地模型。
- CLI 每次解析一个 JSON 操作，对照最新快照校验操作名称和控件编号，再通过 CDP 执行。无需 MCP 服务器。

## 设置与故障排查

<img src="assets/icons/capy-plug.svg" width="28" height="28" alt="" /> Ollama 只有一个模型时会自动选用，有多个时可按提示选择。CapyLab 不会自动下载权重或适配器。对于兼容 OpenAI 接口的本地服务，使用实际端口和模型 ID：

```sh
uvx capylab --backend openai --base-url http://127.0.0.1:8080 --model MODEL_ID
```

[完整设置指南](docs/capylab-setup.md) · [连接自定义本地聊天应用](docs/custom-local-chats.md)。

### 实用选项与练习任务

先运行 `uvx capylab`，按需使用以下选项：

| 用途 | 命令 |
| --- | --- |
| 查看版本 | `uvx capylab --version` |
| 查看可用选项 | `uvx capylab --help` |
| 指定已安装的模型 | `uvx capylab --model MODEL_NAME` |
| 在终端显示执行的工具名称 | `uvx capylab --trace` |
| 最多执行六步 | `uvx capylab --max-steps 6` |
| 指定已安装浏览器的路径 | `uvx capylab --browser "PATH_TO_BROWSER"` |

若本地 OpenAI 兼容服务不支持 JSON 响应模式，请在上面的设置命令中添加 `--plain-json`。

可以在提示符中试试：
- 打开 https://example.com/，告诉我页面的主标题。
- 打开 https://docs.python.org/3/，滚动到底部，总结最后一个可见章节。
- 打开 https://docs.python.org/3/，点击一条链接，然后返回并告诉我原页面的标题。
- 若要测试网页搜索，可输入英文：`Search the web for the official Python documentation.`

## 常见问题

- **CapyLab 会安装模型吗？** 不会。它连接到你已经在本机运行的模型。
- **必须使用 MCP 吗？** 不需要。
- **后台浏览是匿名的吗？** 不是。独立配置不会隐藏浏览器进程或网络流量。
- **找不到浏览器或模型怎么办？** 请查看[设置指南](docs/capylab-setup.md)，了解可执行文件路径、本地服务地址和 JSON 模式。

[更新日志](CHANGELOG.md) · [MIT 许可证](LICENSE)
