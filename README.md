# SketchUp 模型交付预检 | SketchUp Review Kit

**在交付前，确认发对了模型，并给人工审图留一份可看的几何预览。**  
A read-only preflight for SketchUp handoffs: verify the input fingerprint, export a GLB, and record what still needs human review.

![自制节点对照：改前 152.4 mm 缝隙，改后对齐；两版均可通过文件预检](art/before-after.svg)

这是一套从建模交付 SOP 拆出来的小工具。示例用两个自建模型演示：**文件能打开、能导出，不等于节点做对了。** 图中的 152.4 mm 来自示例几何，不是自动检测结果。

## 快速试跑

需要 Python 3.12（本预览版的测试版本）。装好依赖后，一条命令生成改前、改后两个示例 SKP，并分别运行预检：

```sh
python -m pip install -r requirements.txt
python demo.py
```

看 `demo-output/before/review.glb` 和 `demo-output/after/review.glb`，两组 `check.json` 都保留了文件指纹、解析结果和待人工核对项。再次试跑请指定新目录：`python demo.py --out demo-output-2`。

换成自己的模型：

```sh
python skp_preflight.py "model.skp" --out review-output
```

输出目录必须是新目录。源模型不会被改写；工具对副本解析，运行前后校对源文件的 SHA-256。GLB 仅供预览，不是可编辑的 SKP，也不能代替 SketchUp 原生复开。

## 怎样验收

1. 对照底图或修改要求，明确改动范围及不动区。
2. 在 SketchUp 中重新打开交付副本，用相同视角、相同图层状态对照改前改后。
3. 截一张全景定位和一张节点特写。有接缝、标高或净空争议时，加一张剖面。最后分别记「文件预检」和「人工验收」的结果。

**范围**：不自动做设计、查缝、核对规范或签收；本包只验证了合成示例在 Linux / Python 3.12 的流程，未验证 Windows 原生复开。运行：`python -m unittest discover -s tests -v`。

解析与 GLB 导出使用独立安装的 [OpenSKP](https://github.com/iamahsanmehmood/openskp)，不随包分发第三方代码。此仓库公开展示，未附加开源许可证。
