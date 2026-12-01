# 职工组模块一 Matplotlib 输出修复

## 根因及处理

职工组模块一训练Notebook绘图单元此前直接导入`matplotlib.pyplot`，没有在Jupyter kernel中显式设置inline，也没有显式调用`plt.show()`；在当前Kernel/backend配置下执行后图表不呈现。

不改写已发布的v1 release或个人文件。新增`worker-module1-text-preprocess-v2-inline`独立release/目的路径：绘图单元先调用IPython `%matplotlib inline`（`AI_CONTEST_HEADLESS_TEST=1`测试时跳过），再导入pyplot，并显式`plt.show()`。将旧v1从当前课程目录撤下（manifest published=false），但其release/任何学生副本都保留。新V2 quality gate仍`UNVERIFIED`。

## 验证和部署

- PASS：隔离Notebook镜像执行10 cells、0 errors；有效`image/png`输出1张，PNG MIME校验通过。host unit 159项（154 PASS、5 SKIP）；隔离Portal HTTP smoke确认worker课程列表指向V2并隐藏V1。
- PASS：unit新增backend顺序/显式show回归测试；manifest仍41个published releases，校验通过。
- PASS：生产worker组V2 release已add-only下发给当前1个启用的worker账号；Portal/Hub未重启，Notebook容器未停止。Seeder对3个当前worker课程报告`delivered`；未覆盖/删除旧文件。本报告不记录账号标识。
- NOT RUN：该worker实际JupyterLab前端图片节点确认（MIME输出不替代浏览器验收）。

worker账号请在门户`/courses/`打开“职工组模块一：通信文本预处理 V2 inline”。V2为独立Notebook；旧V1内容仍在个人目录。