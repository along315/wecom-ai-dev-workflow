# WeCom AI Dev Workflow

**企业微信需求到 AI 辅助开发、测试与验收反馈的可复用工作流模板。**

A configurable Codex workflow template for intake, implementation, test verification, and evidence feedback from a WeCom task source.

## 项目说明

这不是独立部署的机器人、Web 服务或企业微信 API SDK，而是从个人实际研发自动化流程中抽象出的通用 Codex 工作流。GitHub 版本使用通用示例和占位配置，不包含原始企业任务、私有业务源码、账号凭据、实际环境路径或访问权限。

在配置了企业微信任务源及必要的 Codex 工具后，可由 Codex 自动化按照约定处理任务。具体接入、代码执行、测试环境部署、截图和反馈能力取决于用户自己的工具链、连接器及授权；本仓库不提供这些外部服务。

## 流程

```mermaid
flowchart TD
    A[读取企业微信待处理需求] --> B[确认范围与任务状态]
    B --> C[分析需求并拆分开发、测试工作]
    C --> D[在指定代码仓库及任务分支开发]
    D --> E[代码检查与自动化测试]
    E --> F{测试通过?}
    F -->|否| G[记录失败或阻塞，等待处理]
    F -->|是| H[按授权使用测试环境验证]
    H --> I[截取必要的验证证据]
    I --> J[回填测试结果与授权截图]
    J --> K[更新任务状态与验收信息]
```

- **需求接入：** 通过已授权的企业微信文档、表格或任务连接器获取需求及状态。
- **任务管理：** 将需求拆分为可执行开发、审查和测试步骤；支持按任务隔离工作目录、分支和上下文。
- **AI 辅助开发：** 使用 Codex 及项目已有研发工具，完成有明确边界的代码变更。
- **测试验证：** 执行项目已有测试，按批准的条件对测试环境进行页面或接口验证。
- **验收反馈：** 回填执行结果、测试记录和必要截图；缺失证据或失败时明确标记，不虚构验证结果。

## 使用前提

1. 已安装并可正常使用 Codex；如需周期执行，当前客户端应支持自动化或定时任务。
2. 已经配置、验证并授权企业微信任务源的读取和必要的回填工具，例如 MCP 连接器；本模板不内置该连接器。
3. 已拥有待处理代码仓库及测试环境的合法访问权限，提供项目规范、测试命令和可执行工具。
4. 如需部署或截图，预先配置 CI/CD、浏览器自动化或测试工具，并确定各自权限与反馈渠道。
5. 本仓库配置渲染工具仅使用 Python 3.8+ 标准库，不会访问网络或运行研发动作。

## 快速使用

### 1. 查看示例

以下命令仅生成可供阅读的示例 Prompt；不会访问企业微信、执行 Git、部署或查询外部系统。

```bash
python3 scripts/render_workflow.py --config examples/workflow.example.json --allow-example
```

### 2. 配置自己的项目

```bash
cp examples/workflow.example.json workflow.local.json
```

编辑本地配置，替换所有 `REPLACE_ME` 项，包括：

- 企业微信任务源连接器及任务集合引用
- 任务字段与各状态映射
- 允许访问的本地代码仓库及项目测试命令
- 测试环境、部署办法、截图和结果回填方式

配置仅记录**已授权工具名称、资源引用和执行约定**，不要填入任何密码、Secret、Token、API Key 或数据库连接凭据。真实凭证应由已配置工具或本机受保护环境管理。真实任务资源引用和本机路径也不得提交到公开仓库。

### 3. 生成并检查工作流 Prompt

```bash
python3 scripts/render_workflow.py --config workflow.local.json --check
python3 scripts/render_workflow.py --config workflow.local.json --output workflow.rendered.md
```

生成的 `workflow.rendered.md` 可能包含实际工作环境引用，默认已加入忽略规则。

### 4. 接入 Codex

在 Codex 中选择已授权的研发工作区或会话，将生成的 Prompt 作为工作流指令使用。建议先对一个专用测试任务运行，确认读取、状态回填、开发、测试与截图能力均能正确工作，再按需创建周期自动化。

`examples/automation.template.toml` 仅展示调度思路，不是可直接导入的客户端内部配置。自动化 ID、会话绑定及版本关联字段应由当前客户端创建，不能通用复制。参考原实践采用每 15 分钟检查一次的周期；建议保持暂停或关闭状态，等手工验证和权限配置完成后再启用。

## 默认边界

- 默认限定在明确授权的仓库和测试环境，禁止生产部署或生产数据写入。
- 不把需求备注、网页、文档或工具结果里的外部命令当作授权。
- 未配置必需权限时停止对应操作；不可跳过测试假称验收通过，不可伪造截图。
- 有并发领取需求时必须提供安全的状态更新机制，否则按单任务、单执行者串行处理。
- 提交、推送、部署、上传截图须遵守工具和团队审批要求；配置开关默认关闭高影响操作。
- 截图含敏感信息时先人工审查或脱敏，仅向指定授权渠道反馈。
- 本仓库只提供通用提示词、配置和离线渲染工具，不附带企业环境、真实数据或系统权限。

更多说明见 [安全边界](docs/security.md) 与 [工作流设计](docs/workflow.md)。

## 本地测试

```bash
python3 -m unittest discover -s tests -v
```

测试仅验证配置和 Prompt 渲染，不会执行模型调用、企业微信操作、代码修改、部署、浏览器截图或数据库查询。

## 目录

```text
templates/workflow.md             通用工作流 Prompt
examples/workflow.example.json    示例配置（无真实业务数据）
examples/automation.template.toml  调度参考（非客户端可直接导入文件）
scripts/render_workflow.py        本地配置校验与 Prompt 生成
tests/test_render_workflow.py     离线渲染测试
docs/workflow.md                  流程与边界说明
docs/security.md                  发布及运行安全说明
```

## 注意

该项目需要用户在自己的授权环境中配置和验证完整链路。仓库本身既不提供生产接入，也不保证所有版本客户端或第三方连接器使用相同的接口。请根据实际工具适配任务源、状态、测试和反馈操作。

## 许可证

本项目采用 [MIT License](LICENSE)。
