# GM D2UX 焊装分总成线 — Plant Simulation 工程化仿真脚本库

本仓库用于工程化管理 **GM D2UX（Center Pillar / Pocket / Rocker）** 三条白车身焊装分总成线的 **Tecnomatix Plant Simulation** SimTalk 2.0 业务逻辑脚本与外部输入参数。

---

## 一、 目录结构

```text
simtalk/
├── data/
│   └── sim_params_default.csv            # 外部扁平化参数表（含推荐基准值 + Q1/Q2/Q3 版本开关）
├── model/                                # 放置 Plant Simulation 主模型（如 GM_D2UX_Main.spp）
├── scripts/
│   └── watch_and_sync.py                 # (Windows 可选) COM 监听热更新脚本，Ctrl+S 自动同步
└── simtalk_src/
    ├── script_map.csv                    # 模型对象路径 <-> 源码文件路径映射表
    ├── Tool_Sync/
    │   ├── Tool_Bootstrap_GM_D2UX.simtalk # 【首次使用】一键全自动创建全部类库、属性、方法并同步源码
    │   ├── Tool_ImportAll.simtalk         # 一键从 simtalk_src 导入全部脚本到 ClassLibrary
    │   └── Tool_ExportAll.simtalk         # 一键从 ClassLibrary 导出备份到 simtalk_src
    └── GM_D2UX_Lib/                      # 类库全部 SimTalk 2.0 源码（只同步类库，靠继承生效）
```

---

## 二、 首次一键搭建类库骨架（仅需 30 秒，零手工建类）

无需手工创建 14 个类、几十个自定义属性和 11 个空方法，直接用内置的 **Bootstrap 一键构建脚本**：

1. **保存空模型**：在 Plant Simulation 新建空模型，保存到本仓库的 `model/` 目录下（如 `model/GM_D2UX_Main.spp`）。
2. **建唯一根目录**：在 `ClassLibrary` 根节点（`Basis`）右键 → `New` → `Folder`，命名为 **`GM_D2UX_Lib`**。
3. **粘贴运行一键脚本**：在模型任意位置建一个临时 `Method`，全选粘贴 [Tool_Bootstrap_GM_D2UX.simtalk](simtalk_src/Tool_Sync/Tool_Bootstrap_GM_D2UX.simtalk) 的全部内容，按 **`F5`** 运行。
4. **自动完成**：脚本会自动派生全部 **14 个类**、创建全部 **自定义属性及默认值**、生成 **`Tool_Sync`** 并自动调用 `Tool_ImportAll` 把 **11 个业务 `.simtalk` 脚本**全部灌入模型。运行完毕后直接删除那个临时 `Method` 即可！

> 该脚本支持**幂等重复运行**：后续如果你往里面加新类或新属性，重新跑一次不会报错、也不会覆盖已有结构。

---

## 三、 日常开发流

- **标准方式（跨平台/零依赖）**：在 IDE 中修改 `simtalk_src/` 下的 `.simtalk` 文件 → 切到 Plant Simulation 双击 `.GM_D2UX_Lib.Frame_Main.Tool_Sync.Tool_ImportAll` → `Reset + Start`。
- **热更新方式（Windows）**：运行 `python scripts/watch_and_sync.py`，之后每次在 IDE 按 `Ctrl+S` 自动通过 COM 推送到当前打开的 Plant Simulation 模型。

---

## 四、 版本开关说明（应对未冻结口径）

在 `data/sim_params_default.csv` 顶部直接修改以下 3 个开关，无需改动任何代码即可对比不同口径：

| 参数键名 | 可选值 | 含义 |
| :--- | :--- | :--- |
| `cfg_CP_Spots` | `21` / `24` | Center Pillar 单侧总焊点数（21=动作顺序文本，24=CAD布局图） |
| `cfg_PKT_Spots` | `21` / `20` | Pocket 总焊点数（21=13+8流程图，20=15+5布局图） |
| `cfg_RKR_ST120` | `46_NoWeld` / `50_SingleJig` / `50_SlideTable` | Rocker 末序 ST120_G 是否含 4 点补焊及工装形式 |
