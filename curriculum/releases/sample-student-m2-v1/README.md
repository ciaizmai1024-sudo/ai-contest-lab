# 学生组模块二：天气图片分类（合成教学数据）
类别 cloudy/rain/shine/sunrise 是本项目教学复刻自选；dataset与test_images图像由代码合成，不是官方天气资源。
classification.ipynb 实际训练CNN并现场保存 test_weather.pth / weather.pth state_dict。合成集准确率不代表真实天气泛化能力。
网络输入3×200×200；第二卷积层、padding=2、类别名均是标记为U-1的教学设计。
