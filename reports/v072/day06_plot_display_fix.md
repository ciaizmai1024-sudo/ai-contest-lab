# Day06 Matplotlib 图表显示问题修复（随V0.7.3生产部署）

## 定位与修复

旧release `day06-matplotlib`的学生Notebook显式调用`matplotlib.use('Agg')`，在Jupyter里`plt.show()`可能不显示图像。已有独立release `day06-matplotlib-v2-inline`使用IPython inline后端，不覆盖旧版/学生答案。

- `/student/` Day06入口优先选已发布的`day06-matplotlib-v2-inline`；不可用时保留旧选择逻辑。
- 旧版Day06详情页显示inline版本切换链接；inline版详情页说明如先前运行过Agg版，应重启内核后从首格执行。课程文件下发仍add-only，目录不存在时提示保存并重启个人Notebook服务器。
- 该Portal代码随v0.7.3与职工组账号/课程一起部署；不改Day06旧release或学生已写Notebook。

## 验证与限制

- PASS：inline讲解Notebook隔离执行输出6个PNG，0 errors；课程选择单测覆盖同日多release、缺少V2回退及其他日期不变。
- PASS：v0.7.3 Portal/Hub healthy，公网首页版本和healthz通过；unit 158项（153 PASS，5因宿主缺SQLAlchemy SKIP）。
- NOT RUN：报告问题的学生账号现场浏览器图像显示；旧学生Notebook中已运行的内核仍需按页面提示重启。MIME测试不代替实际学生浏览器验收。
