# 缪雨轩 · Yuxuan Miao

**把复杂的物理模型与一线业务卡点，做成可运行、可交互、经得起核验的系统。**

淮南师范学院物理学（师范）本科在读（2028 届，由机器人工程转入物理学）。日常研发横跨 **AI Agent 工程落地**、**科学计算验证** 与 **物理可视化教学**：既深入外贸参展、工业电磁仿真与端侧异构推理等具体场景跑通交付闭环，也为大学物理课堂与科研分析构建附带完整复现材料的开源工具。

*Undergraduate in Physics Education at Huainan Normal University (Class of 2028, transferred from Robotics Engineering). I build auditable AI workflows, scientific computing pipelines, and browser-native physics labs—turning field bottlenecks and abstract physical models into verifiable software.*

[个人网站 yuxuan.wiki](https://www.yuxuan.wiki/) · [交付档案与案例](https://www.yuxuan.wiki/introduce) · [黑客松履历](https://www.yuxuan.wiki/hackathons) · [教学与作品集 hnnu.team](https://www.hnnu.team/) · [Ask 智能问答](https://www.yuxuan.wiki/ask) · [ORCID](https://orcid.org/0009-0007-3369-452X)

---

## 代表工程与开源交付

| 项目 | 核心机制与交付成果 | 在线入口与证据 |
| :--- | :--- | :--- |
| **Ansys PyAEDT-MCP** | 为 Ansys 官方电磁仿真 MCP 服务贯通 AEDT Student 版的版本识别、已有会话显式连接与服务启动自动连接链路，配套补齐回归测试与双语文档；2026 年 11 月 20 日随 PR #176 正式合入官方上游 `main` 分支。 | [原始 PR #155](https://github.com/ansys/pyaedt-mcp/pull/155) · [上游合入 #176](https://github.com/ansys/pyaedt-mcp/pull/176) · [个人仓库](https://github.com/yuxuan6426/pyaedt-mcp) |
| **ClipSignal** | 面向外贸参展团队的 Codex Skills 获客套件：将企业授权车间与产品素材自动编排为 22 秒中英双语可编辑剪映专业版草稿，并从视频号公开互动中结构化梳理绑定原始评论出处的潜在买家线索；随套件开源自研视频号工作台与 MCP。 | [项目主页](https://yuxuan6426.github.io/clipsignal/) · [核验指南](https://yuxuan6426.github.io/clipsignal/guide/#proof) · [源码](https://github.com/yuxuan6426/clipsignal) |
| **热鉴 · Thermal PDE Audit** | 输入一句自然语言热传导问题，同轮并行运行解析解、经典有限差分与 UnitaryLab 量子线路仿真（支持 CPU 与国产壁仞 GPU），自动完成守恒核查与误差拆解（壁仞 GPU 量子仿真相对 L₂ 误差达 10⁻⁴ 量级）；获 2026 书生国智科探挑战赛优秀作品奖与社区共创奖。 | [书生科学平台](https://discovery.intern-ai.org.cn/scp/skill/456) · [源码与实验报告](https://github.com/yuxuan6426/thermal-pde-audit) |
| **EdgeInfer-Optimizer** | 主导端侧异构算力推理优化与基准压测工作台研发，串联混合精度量化、结构化剪枝与 ONNX Runtime / DirectML 跨后端调度；相较原生 FP32 基线平均推理延迟降低 37.8% 以上、吞吐量达 3.02 倍、模型体积压缩 74.9%，获安徽青年科技创新“揭榜挂帅”省级一等奖（第一申报人）。 | [交付案例详述](https://www.yuxuan.wiki/introduce#case-edgeinfer) |
| **ClueTide Botchain** | 在 BOT Chain 主网结合 Safe 多签合约与链上见证协议，将人工评审决议锁定至精确版本号与 SHA-256 产物清单，支持单次消费授权发布及无需连接钱包的独立回执核验。 | [在线应用](https://cluetide.vercel.app/) · [v0.2.0 发布](https://github.com/yuxuan6426/cluetide-botchain/releases/tag/v0.2.0) · [源码](https://github.com/yuxuan6426/cluetide-botchain) |
| **寿州窑文物数字展台** | 受高校学院委托重构 78 件寿州窑文物的器物高清图、原始纸质档案扫描与中英馆藏记录，采用纯静态本地化数据架构支撑展厅断网大屏沉浸浏览与原档同屏对照。 | [进入展台](https://shouzhou-kiln-interactive.yuxuan.wiki/) · [源码](https://github.com/yuxuan6426/shouzhou-kiln-interactive) |

## 物理可视化、科学计算与开放项目

- **三维电磁粒子实验室 & 杨氏双缝干涉仿真**：国家级大学生创新训练计划主持课题与《物理通报》一作论文配套系统，浏览器端零配置运行三维复合电磁场轨迹/自旋演化与光学干涉定量探究（[电磁粒子实验室](https://virtuallab.yuxuan.wiki/) · [杨氏双缝实验台](https://yslit.yuxuan.wiki/) · [复现仓库](https://github.com/yuxuan6426/phy-sim-llm)）。
- **普通物理实验（45 项数字档案）& Drill 物理训练矩阵**：系统整理四门课程的 45 份独立实验报告、Python/Jupyter 与 Wolfram 计算笔记本及虚拟实验（[在线文库](https://yuxuan6426.github.io/general-physics-lab/) · [虚拟实验](https://yuxuan6426.github.io/general-physics-lab/simulations/) · [源码](https://github.com/yuxuan6426/general-physics-lab)）；配套涵盖计算物理、光学、理论力学与静电学共 146 道来源题的交互刷题站（[PhysDrill](https://physdrill.yuxuan.wiki/) · [OpticsDrill](https://yuxuan6426.github.io/OpticsDrill/) · [MechanicsDrill](https://yuxuan6426.github.io/MechanicsDrill/) · [ElectromagnetismDrill](https://github.com/yuxuan6426/ElectromagnetismDrill)）。
- **电磁损耗校准、磁学处理与认知评价科研流**：涵盖高频 Litz 线绕组交流损耗校准与诊断证据流水线（[litz-wire-research](https://github.com/yuxuan6426/litz-wire-research)）、Quantum Design MPMS 磁学数据处理与原生 Origin 绘图技能（[origin-magnetometry-codex-skills](https://github.com/yuxuan6426/origin-magnetometry-codex-skills)），以及融合误差传播分析评估 AI 辅助学习真实增量的南行系统（Math Hackathon 2026 最佳创意奖，[在线工作台](https://math.hnnu.team/) · [归档源码](https://github.com/yuxuan6426/nanxing-aiv)）。
- **可迁移 Agent Skills 工具链**：沉淀桌面多平台音视频解析与可追溯归档（[douyin-agent](https://github.com/yuxuan6426/douyin-agent)）、剪映专业版可编辑草稿与人声感知混音（[jianying-draft-collab](https://github.com/yuxuan6426/jianying-draft-collab)）、实验录像转教学成片流程（[teaching-experiment-video](https://github.com/yuxuan6426/teaching-experiment-video)）、双语技能打包与依赖审计（[portable-skill-creator](https://github.com/yuxuan6426/portable-skill-creator)）及 PowerShell/OpenSSH 远程运维（[pwsh-ssh-bridge](https://github.com/yuxuan6426/pwsh-ssh-bridge)）。
- **安徽农户持续种粮跨年度实地调研**：青穗江淮调研团开放科学项目，实地采集并开源 2025 年 2,079 户、2026 年 570 户农户及 38 个行政村样本聚合数据、调查问卷与可一键复算的 Jupyter Notebook（[在线报告](https://yuxuan6426.github.io/anhui-rural-survey/report/) · [数据与源码](https://github.com/yuxuan6426/anhui-rural-survey)）。

## 学术发表与知识产权

- **第一作者** · [基于LLM的大学物理可视化仿真平台开发](http://wltb.ijournal.cn/ch/reader/view_abstract.aspx?file_no=20252039&flag=1)．缪雨轩，张颖，邸文奇，丁婉梦，杨程祥．《物理通报》，2026，45(8)：31–41．提出视觉大模型与编码大模型并行的双模型人机协同教学仿真开发方法（[在线实验台](https://yslit.yuxuan.wiki/) · [复现材料](https://github.com/yuxuan6426/phy-sim-llm)）。
- **第二作者** · [Critical Behavior in Ga-doped van der Waals Magnet CrI₃](https://link.springer.com/article/10.1007/s13538-026-02150-3). Ying Zhang, **Yuxuan Miao**, Wenqi Gu, Ke Zhang & Ping Liu. *Brazilian Journal of Physics* **56**, 236 (2026). 参与二维范德华磁体磁性相变临界标度数据解释讨论及稿件审阅。
- **专利与软件著作权** · 国家发明专利申请已受理 1 项（《一种面向多模态历史资料的三证据候选考据与可复核 GIS 时空标引方法及系统》，申请号 `202611449883.3`）；计算机软件著作权已登记 2 项（《高中物理实验仿真平台 V1.0》`2026SR0528562`，排名第二；《睿鉴海下通信电缆监测系统软件 V1.0》`2026SR0094537`，排名第三）。

## 常用技术栈

- **AI 与智能体工程**：MCP（Model Context Protocol）服务开发 · Codex / Agent Skills · OpenHands 受控编排 · Dify 工作流 · 混合向量检索
- **科学计算与端侧推理**：Python（NumPy / SciPy / PyTorch）· Wolfram Language · ONNX Runtime / DirectML · PDE 数值基准与量子线路核验
- **全栈与交互可视化**：TypeScript / JavaScript · React · Astro · Vue 3 · FastAPI / Node.js · HTML5 Canvas / WebGL

<details>
<summary><strong>🌐 Full Profile in English — Selected Engineering Work, Open Toolkits & Publications</strong></summary>

### Selected Engineering & Open-Source Work

| Project | Mechanism & Verified Outcome | Links & Evidence |
| :--- | :--- | :--- |
| **Ansys PyAEDT-MCP** | Added end-to-end AEDT Student Edition version detection, explicit session attachment, and startup auto-connection to the official Ansys electromagnetic simulation MCP server, complete with regression tests and bilingual docs. Merged into upstream `main` via PR #176 on November 20, 2026. | [Original PR #155](https://github.com/ansys/pyaedt-mcp/pull/155) · [Upstream Merge #176](https://github.com/ansys/pyaedt-mcp/pull/176) · [Fork](https://github.com/yuxuan6426/pyaedt-mcp) |
| **ClipSignal** | A Windows Codex skills suite for trade-show content and buyer discovery: compiles authorized factory footage into editable 22-second bilingual Jianying Pro drafts and extracts source-linked buyer leads from public WeChat Channels interactions. Ships with an open-source WeChat Channels workbench and MCP server. | [Website](https://yuxuan6426.github.io/clipsignal/) · [Verification Guide](https://yuxuan6426.github.io/clipsignal/guide/#proof) · [Repository](https://github.com/yuxuan6426/clipsignal) |
| **Thermal PDE Audit** | Translates natural-language 1D heat-conduction specs into parallel analytical, finite-difference, and UnitaryLab quantum circuit runs across CPUs and Biren GPUs, automating conservation checks and error decomposition (10⁻⁴ relative L₂ error on Biren GPU). Winner of the Excellence Award and Community Co-Creation Award at the 2026 InternAI Science Challenge. | [InternAI Platform](https://discovery.intern-ai.org.cn/scp/skill/456) · [Repository & Reports](https://github.com/yuxuan6426/thermal-pde-audit) |
| **EdgeInfer-Optimizer** | Led the architecture and benchmarking workbench for mixed-precision edge inference, chaining quantization, structured pruning, and ONNX Runtime / DirectML scheduling—cutting mean latency by over 37.8%, reaching 3.02× throughput, and shrinking model size by 74.9% versus FP32 baselines. Provincial First Prize (Lead Applicant). | [Case Study](https://www.yuxuan.wiki/introduce#case-edgeinfer) |
| **ClueTide Botchain** | Binds human release approvals to exact version tags and SHA-256 artifact manifests on BOT Chain Mainnet via Safe multisig and on-chain attestation, enabling single-use execution tokens and wallet-free third-party receipt verification. | [Live App](https://cluetide.vercel.app/) · [v0.2.0 Release](https://github.com/yuxuan6426/cluetide-botchain/releases/tag/v0.2.0) · [Repository](https://github.com/yuxuan6426/cluetide-botchain) |
| **Shouzhou Kiln Digital Gallery** | Commissioned static React exhibition showcasing 78 Shouzhou Kiln artifacts with high-resolution imagery, archival scan side-by-side comparison, and bilingual curatorial records, engineered for offline museum kiosks. | [Live Gallery](https://shouzhou-kiln-interactive.yuxuan.wiki/) · [Repository](https://github.com/yuxuan6426/shouzhou-kiln-interactive) |

### Physics Visualization, Scientific Workflows & Open Datasets

- **3D Electromagnetic Particle Lab & Young's Double-Slit Simulation**: Browser-native interactive labs for charged-particle trajectory/spin evolution (National Undergraduate Innovation Program lead project) and quantitative optical interference ([3D EM Lab](https://virtuallab.yuxuan.wiki/) · [Double-Slit Lab](https://yslit.yuxuan.wiki/) · [Repository](https://github.com/yuxuan6426/phy-sim-llm)).
- **General Physics Lab (45 Experiments) & Physics Drill Suite**: Full archive of 45 undergraduate lab reports paired with Python/Jupyter and Wolfram notebooks plus virtual simulations ([Online Archive](https://yuxuan6426.github.io/general-physics-lab/) · [Simulations](https://yuxuan6426.github.io/general-physics-lab/simulations/) · [Repository](https://github.com/yuxuan6426/general-physics-lab)), alongside 146 worked exercises across computational physics, optics, mechanics, and electrostatics ([PhysDrill](https://physdrill.yuxuan.wiki/) · [OpticsDrill](https://yuxuan6426.github.io/OpticsDrill/) · [MechanicsDrill](https://yuxuan6426.github.io/MechanicsDrill/) · [ElectromagnetismDrill](https://github.com/yuxuan6426/ElectromagnetismDrill)).
- **Scientific & Agent Tooling**: High-frequency Litz-wire AC loss calibration ([litz-wire-research](https://github.com/yuxuan6426/litz-wire-research)), Quantum Design MPMS magnetometry processing with native Origin plotting ([origin-magnetometry-codex-skills](https://github.com/yuxuan6426/origin-magnetometry-codex-skills)), uncertainty-aware AI learning evaluation ([Nanxing Workbench](https://math.hnnu.team/) · [Archive](https://github.com/yuxuan6426/nanxing-aiv), Math Hackathon 2026 Best Creativity Award), and portable agent skills ([douyin-agent](https://github.com/yuxuan6426/douyin-agent) · [jianying-draft-collab](https://github.com/yuxuan6426/jianying-draft-collab) · [portable-skill-creator](https://github.com/yuxuan6426/portable-skill-creator) · [pwsh-ssh-bridge](https://github.com/yuxuan6426/pwsh-ssh-bridge)).
- **Anhui Rural Grain-Farming Longitudinal Survey**: Open-science dataset and reproducible Jupyter notebooks covering 2,079 farming households (2025), 570 follow-up households (2026), and 38 villages in Anhui ([Online Report](https://yuxuan6426.github.io/anhui-rural-survey/report/) · [Repository](https://github.com/yuxuan6426/anhui-rural-survey)).

### Publications & Intellectual Property

- **First Author** · [Development of an LLM-Based Visualization and Simulation Platform for University Physics](http://wltb.ijournal.cn/ch/reader/view_abstract.aspx?file_no=20252039&flag=1) (in Chinese). *Physics Bulletin* (*Wuli Tongbao*), 45(8), 31–41 (2026). [Simulation](https://yslit.yuxuan.wiki/) · [Reproduction Materials](https://github.com/yuxuan6426/phy-sim-llm)
- **Second Author** · [Critical Behavior in Ga-doped van der Waals Magnet CrI₃](https://link.springer.com/article/10.1007/s13538-026-02150-3). Ying Zhang, **Yuxuan Miao**, Wenqi Gu, Ke Zhang & Ping Liu. *Brazilian Journal of Physics* **56**, 236 (2026). Contributed to critical-scaling data interpretation discussions and manuscript review.
- **Patents & Software Copyrights** · 1 Chinese invention patent application accepted (`202611449883.3`, tri-evidence historical GIS geo-referencing); 2 registered software copyrights (`2026SR0528562`, `2026SR0094537`).

</details>

---

> **账号与协作说明 · Account Note**：`yuxuan6426` 是我的 GitHub 主账号，自 2026 年 11 月 21 日起所有新仓库与后续版本迭代均集中在此维护；早期仓库快照与历史提交记录保留于本人另一账号 [`HNNUYUXUAN`](https://github.com/HNNUYUXUAN)。日常以远程协作为主，安徽及长三角周边城市可按需到场交流。  
> *`yuxuan6426` is my primary GitHub account where all new repositories and active updates have been hosted since November 21, 2026; earlier repository snapshots and contribution history remain archived under my other account, [`HNNUYUXUAN`](https://github.com/HNNUYUXUAN).*
