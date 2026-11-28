# 在线题库与学习进度回归（阶段性）

- 当前数据库`questions`计数285；显式命令`docker compose exec portal python -m app.cli refresh-question-bank`已实现，无需Portal重启。最近导入输出`{'status':'ok','added':0,'updated':0,'total':285}`（初次导入的新增历史被启动导入吸收）。
- 核验配额：NumPy25/Pandas80/Matplotlib20/Seaborn20/sklearn20/OpenCV50/PyTorch70。
- 完整题库在`ai-contest-notebook:stable`内实际逐题执行：285题、0失败；独立OpenCV子集50题0失败，PyTorch子集70题0失败。证据：`full_question_bank_validation.log`、`opencv_bank_validation.log`、`pytorch_bank_validation.log`。
- Portal集成`tests.integration.test_practice`: 9 tests PASS：题库分类与计数、故意改错答案需失败、学生题单/题页、错答->错题->答对移出、登录检查、答案访问控制、教师练习统计/资源统计权限。
- 学生页按manifest显示模块二Day14–Day19、模块三Day10–Day13和模块二学生组样题；9项实践子集测试中首页对应链接检查通过。
- 当前练习判分仍为精确答案字符串/accepted答案匹配；没有learn/practice/review/timed_test/exam状态、分级提示、AST判分、question_version绑定、独立正确率、间隔复测状态机；旧错题一次答对即移出的逻辑仍是V0.2实现。
- 因而本轮完成的是练习规模扩充及资源/课程入口，Phase 9/10所要求的掌握度和真实学习进度仍为NOT DONE。
