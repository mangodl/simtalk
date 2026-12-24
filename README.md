# GM D2UX 焊装分总成线 — Plant Simulation 工程化仿真脚本库

本仓库用于工程化管理 **GM D2UX（Center Pillar / Pocket / Rocker）** 三条白车身焊装分总成线的 **Tecnomatix Plant Simulation** SimTalk 2.0 业务逻辑脚本、Magna 风格 HMI 控制看板与外部输入参数。

---

## 一、 目录结构

```text
simtalk/
├── data/
│   └── sim_params_default.csv            # 外部扁平化参数表（含版本开关 + 修磨/换帽/故障/班制/Pack-and-Go 配置）
├── model/                                # 放置 Plant Simulation 主模型（如 GM_D2UX_Main.spp）
├── scripts/
│   └── watch_and_sync.py                 # (Windows 可选) COM 监听热更新脚本，Ctrl+S 自动同步
└── simtalk_src/
    ├── script_map.csv                    # 模型对象路径 <-> 源码文件路径映射表（共 40 个脚本）
    ├── Tool_Sync/
    │   ├── Tool_Bootstrap_GM_D2UX.simtalk       # 【首次/升级一键运行】自动创建类库、Magna HMI 面板并同步基础源码
    │   ├── Tool_Build_Line_Pocket.simtalk       # 【产线1：Pocket 一键落位】自动构建 Pocket 工位拓扑与 2D 布局并落位 Frame_Main 右侧画布
    │   ├── Tool_Build_Line_Rocker.simtalk       # 【产线2：Rocker 一键落位】自动构建 Rocker 三机/涂胶/滑台/三口径拓扑并落位 Frame_Main
    │   ├── Tool_Build_Line_CenterPillar.simtalk # 【产线3：Center Pillar 一键落位】自动构建 B柱左右对称双线(10台机器人)拓扑并落位 Frame_Main
    │   ├── Tool_ImportAll.simtalk               # 一键从 simtalk_src 导入全部脚本到 ClassLibrary
    │   └── Tool_ExportAll.simtalk               # 一键从 ClassLibrary 导出备份到 simtalk_src
    └── GM_D2UX_Lib/                      # 类库全部 SimTalk 2.0 源码（只同步类库，靠继承生效）
        ├── Frame_Main/                   # 全局初始化、KPI汇总、Magna HMI 交互调度与全局统计图汇总
        ├── Frame_LineBase/               # 产线初始化、复位、安全区联动暂停、9项状态统计采集
        ├── Frame_CenterPillar/           # Center Pillar 左右双线双口径(21/24点)、单夹具/110R2/中转台互锁与双侧计产
        ├── Frame_Pocket/                 # Pocket 双口径注入、转台/120R1互锁、视觉 NG 分流与下料计产
        ├── Frame_Rocker/                 # Rocker 三口径注入、100R1/滑台/120R1互锁、涂胶时间戳与 Open Time 防死锁分流
        ├── St_WeldBase/                  # 干涉区互斥锁 + 双层电极帽修磨/换帽与 Zone 计数
        ├── St_Turntable_180/             # 180° 双工位转台 PLC 互锁
        └── St_SlideTable_2Pos/           # 双工位滑台 PLC 互锁
```

---

## 二、 类库归类结构（对标 Magna 样例 `CIMS`）与一键搭建

建议在 `ClassLibrary` 的 `GM_D2UX_Lib` 下建立 **5 个归类子文件夹**（已有模型直接鼠标拖入对应文件夹即可，100% 无损保留所有继承与引用）：

```text
GM_D2UX_Lib/
├── MUs/                 # MU_PartBase / MU_CP_Part / MU_PKT_Part / MU_RKR_Part / MU_RackBox
├── Stations_Weld/       # St_WeldBase / St_Turntable_180 / St_SlideTable_2Pos
├── Buffers_Racks/       # Rack_Kanban
├── Resources/           # Rob_Fanuc210F / Op_LineWorker / Veh_Forklift
└── Lines_HMI/           # Frame_LineBase / Frame_CenterPillar / Frame_CP_Side / Frame_Pocket / Frame_Rocker / Frame_Main
```

无论是新模型还是已有 `GM_D2UX_Main.spp`，均可幂等运行内置的 **Bootstrap 一键构建脚本**：

1. **保存模型**：在 Plant Simulation 打开或新建模型，保存到本仓库的 `model/` 目录下（如 `model/GM_D2UX_Main.spp`）。
2. **确认归类文件夹**：在 `GM_D2UX_Lib` 下右键 → 新建 → 文件夹，建好上述 5 个子文件夹（若暂未建也会自动兼容平铺结构）。
3. **粘贴运行一键脚本**：在模型任意位置建一个临时 `Method`，全选粘贴 [Tool_Bootstrap_GM_D2UX.simtalk](simtalk_src/Tool_Sync/Tool_Bootstrap_GM_D2UX.simtalk) 的全部内容，按 **`F5`** 运行。
4. **自动完成**：脚本会自动派生/增量补齐全部 **14 个类**、**双层修磨+换帽与分区属性**、**左侧 Magna 风格 HMI 控件**，并自动调用 `Tool_ImportAll` 灌入全部 **17 个业务 `.simtalk` 脚本**。运行完毕后删除临时 `Method` 即可！

> 若仅修改了业务 `.simtalk` 源码，日常无需重跑 Bootstrap，直接双击 `.GM_D2UX_Lib.Lines_HMI.Frame_Main.Tool_Sync.Tool_ImportAll` 即可热同步。

---

## 三、 对标 Magna 客户样例的 HMI 与图表配置说明

1. **左侧 HMI 控制区（`x = 50 .. 340`）**：
   - `START` / `RESET`：一键启停/复位并清零计数；
   - `Throughput Per Hour`：实时净产出 JPH；
   - `Robots` / `Stations`：一键弹出对标 Magna 9 项状态口径的堆叠柱状图（`Chart_Robots` / `Chart_Stations`，在图表属性中选择 `StackedBar` 并勾选按列展示即可 1:1 呈现）；
   - `TM1` ~ `TM4`：一键弹出各独立操作员池（`WorkerPool` 命名为 `TM1`~`TM4`）绑定的 `WorkerChart` 利用率图；
   - `Run 1 Shift / Run 1 day / Run 3 days / Run Continuous`：互斥单选快速切换仿真时长；
   - `Cap Changer and Tip Dresser On/Off` / `Failure Active`：一键切换理想基准工况 vs 维护/故障真实工况；
   - `Points_per_Dresser`（`+10`/`-10`）与 `Dressers_per_Cap_change`（`+1`/`-1`）：支持在 **Pack-and-Go Viewer** 模式下免改表格直接微调参数并重跑对比。
2. **后台数据与同步区（`x >= 1200`）**：
   - `tbl_Params`、`tbl_KPI`、`Tool_Sync` 等工程对象统一收纳在右侧画布外缘，中间主视窗保留给干净的白底 1:1 CAD 布局图与产线 2D 动画。
3. **导出 Pack-and-Go `.exe` 前的一步检查**：
   - 先运行一次仿真让 `tbl_Params` 加载好最新 CSV，然后将 `tbl_Params` 中的 `PackAndGo_Standalone` 改为 **`1`** 并保存模型，再导出 Pack-and-Go（避免 Viewer 权限下外部文件接口受限报错）。

---

## 四、 核心参数与版本开关说明

在 [sim_params_default.csv](data/sim_params_default.csv) 中直接维护：

| 参数键名 | 默认值 / 可选值 | 含义 |
| :--- | :--- | :--- |
| `cfg_CP_Spots` | `21` / `24` | Center Pillar 单侧总焊点数（21=动作顺序文本，24=CAD布局图） |
| `cfg_PKT_Spots` | `21` / `20` | Pocket 总焊点数（21=13+8流程图，20=15+5布局图） |
| `cfg_RKR_ST120` | `46_NoWeld` / `50_SingleJig` / `50_SlideTable` | Rocker 末序 ST120_G 是否含 4 点补焊及工装形式 |
| `Points_per_Dresser` | `300` | 每修磨一次电极帽所需焊点数（支持 HMI `±10` 微调） |
| `Dressers_per_Cap_change` | `14` | 每修磨 N 次触发一次电极帽更换（支持 HMI `±1` 微调） |
| `CapChange_Duration` | `180.0` (s) | 单次更换电极帽耗时（含安全门进入与复位） |
| `CapChange_ZoneStop` | `1` / `0` | 换帽时是否联动暂停同分区（`Zone 1` / `Zone 2`）设备 |
| `Failure_Active` | `0` / `1` | 设备随机故障总开关（对应 HMI `Failure Active`） |
| `PackAndGo_Standalone` | `0` / `1` | Pack-and-Go 独立运行开关（`1`=跳过外部 CSV 读写） |
