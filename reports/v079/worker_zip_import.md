# V0.7.9 职工组任务书训练ZIP导入

## 导入与路径适配

将用户提供的`职工组.zip`拆为三个独立worker-group课程release，分别对应任务书模块一/二/三。课程文件布局为每个release根目录下的`assets/`和Notebook，供JupyterHub用户工作目录相对访问。

- task1原硬编码`/Users/wubin/Downloads/teacher`改为从Notebook当前工作目录或父目录寻找`assets/`；task2/task3沿用相同的相对根目录检测。
- 三份Notebook旧执行输出/执行计数已清除，Matplotlib在导入pyplot前显式启用inline；输出目录在用户自己的工作区创建。
- 包含任务书PDF、对应样例CSV/TSV/图像、10天学习计划、检查清单、迁移说明和截图记录模板。
- 原包`outputs/`结果和`01_57个考点与参考答案速查.md`不放入学生目录；参考答案速查保存在本地gitignored teacher_resources。原始ZIP不提交到Git。
- 新课程是用户提供的完整训练Notebook，非官方task*.tar原始Notebook；quality gates维持`UNVERIFIED`，不声称答案/评分已逐点教研验收。

## 验证与发布

- PASS：模块一/二/三Notebook在隔离Notebook镜像分别19/24/20 cells，均0 error outputs；inline MIME分别1/1/9个PNG输出。
- PASS：manifest检查36 published releases。三门bundle已发布，原worker旧release撤下目录但保留release与个人文件。
- PASS：临时Portal+PostgreSQL HTTP smoke验证worker课程目录展示新bundle、学生账号不可见。
- PASS：当前worker账号Seeder add-only结果3项up-to-date；无需覆盖旧文件。
- PASS：host unit 168项，163 PASS、5因host缺SQLAlchemy SKIP。
- NOT RUN：真实职工浏览器逐Notebook运行/截图、教师逐题审核、grader/等价答案验证、并发测试。Portal/Hub镜像未重启，数据卷和已运行Notebook未触碰。
