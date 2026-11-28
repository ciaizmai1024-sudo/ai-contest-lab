"""Generate curriculum/welcome/00_欢迎使用.ipynb (valid nbformat v4). Run: python3 tools/make_welcome_notebook.py"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(True)}


def code(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [],
            "source": text.splitlines(True)}


cells = [
    md("# 欢迎使用 AI Contest Lab 实训环境\n\n"
       "这是你的个人工作区。本文件是**入门说明**，可以随意修改、运行，不会影响他人。\n\n"
       "## 1. 基本操作\n"
       "- 运行当前单元格：**Shift + Enter**（或工具栏 ▶）\n"
       "- 在下方插入新单元格：**B**（命令模式下）；在上方插入：**A**\n"
       "- 切换代码/Markdown：**Y**（代码）/ **M**（Markdown），需先按 Esc 进入命令模式\n"
       "- 保存：**Ctrl + S**\n"
       "- 撤销删除单元格：**Z**\n"),
    md("## 2. 今日训练任务\n"
       "- **模块一专项训练 · Day01 NumPy 基础**：文件夹 `模块一专项训练/Day01_NumPy/`。\n"
       "  建议顺序：01 讲解 → 03 填空 → 05 错误修复 → 06 独立实训 → 07 限时测试。\n"
       "- **Day02 Pandas 基础**：文件夹 `模块一专项训练/Day02_Pandas/`，Day01 完成后开始。\n"
       "- 学生组样题（模块一、模块三）在 `学生组样题/` 文件夹中。\n"),
    md("## 3. 文件保存在哪里\n"
       "左侧文件浏览器中的 **work** 目录是你的个人空间，只有你自己能看到。\n"
       "停止服务器后文件仍然保留。请**不要**把重要文件只放在其他位置。\n\n"
       "菜单 **File → Hub Control Panel → Stop My Server** 可以停止环境（释放资源）。"),
    md("## 4. 我的实验环境\n运行下面的单元格，查看当前计算设备（CPU 或 GPU）、Python 与 PyTorch 版本。"),
    code("import sys, torch\n\n"
         "device = torch.device(\"cuda\" if torch.cuda.is_available() else \"cpu\")\n"
         "print(\"Python 版本：\", sys.version.split()[0])\n"
         "print(\"PyTorch 版本：\", torch.__version__)\n"
         "print(\"当前计算设备：\", device)\n"
         "if torch.cuda.is_available():\n"
         "    print(\"GPU 型号：\", torch.cuda.get_device_name(0))\n"
         "else:\n"
         "    print(\"本环境为 CPU 模式：所有练习都可以在 CPU 上完成，GPU 训练会自动改为 CPU。\")"),
    md("> **写 PyTorch 代码的统一写法**：模型和数据都要放到同一个 `device` 上，没有 GPU 时代码也能运行。\n"
       "> ```python\n> device = torch.device(\"cuda\" if torch.cuda.is_available() else \"cpu\")\n> model = model.to(device)\n> X = X.to(device)\n> ```"),
    md("## 5. 先运行一段代码试试"),
    code("print('你好，AI Contest Lab！')\n\nsum_value = sum(range(1, 101))\nprint('1 到 100 的和 =', sum_value)"),
    md("## 6. 常用库是否可用\n运行下面的单元格，确认环境中已安装的库和版本。"),
    code("import sys\nprint('Python', sys.version.split()[0])\n\nfor name in ['numpy', 'pandas', 'matplotlib', 'seaborn', 'sklearn', 'PIL']:\n"
         "    try:\n        mod = __import__(name)\n        print(f'{name:12s} OK  {getattr(mod, \"__version__\", \"\")}')\n"
         "    except ImportError as e:\n        print(f'{name:12s} 缺失: {e}')"),
    md("## 7. 中文显示\nMatplotlib 已配置中文字体，下面的图表标题应能正常显示中文。"),
    code("import matplotlib\nmatplotlib.use('Agg')\nimport matplotlib.pyplot as plt\n\n"
         "fig, ax = plt.subplots(figsize=(4, 2.5))\nax.bar(['客服', '技术', '社交'], [3, 5, 2])\nax.set_title('中文标题测试')\nplt.show()"),
    md("## 8. 注意事项\n"
       "- 请勿在代码中写入他人的账号、密码或银行卡等真实敏感信息。\n"
       "- 考试期间，考试环境与日常练习环境分开使用，请按教师要求操作。\n"
       "- 遇到问题先看运行结果中的错误信息（最后一行通常是错误类型），再向教师求助。"),
]

import uuid  # noqa: E402
for c in cells:
    c["id"] = uuid.uuid4().hex[:8]  # nbformat 4.5 requires cell ids

nb = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.11"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

out_dir = os.path.join(ROOT, "curriculum", "welcome")
os.makedirs(out_dir, exist_ok=True)
path = os.path.join(out_dir, "00_欢迎使用.ipynb")
with open(path, "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
    f.write("\n")
print("wrote", path)
