# 宿主机资源准入验收（2026-11-28）

## 当前观察

- Host MemAvailable约60GB，显著高于门槛4GB。
- RTX 3080 12GiB，当前外部`nvidia-smi`报告约11.9GiB free、0% util、36C。
- 数据目录所在根盘用户可用约23.6GB；含保留块占用率95.38%，达到默认`DISK_CRITICAL_PERCENT=95`。
- 目前Hub仍有现存学生Notebook运行（新创建的其他容器测试只使用隔离账号并清理）。不主动停止任何学生server。

## 准入实现

- `hub/services/resource_monitor.py`采集：短采样CPU忙碌比例、load average、MemAvailable、DATA_DIR盘空间、活跃Notebook数量/内存、GPU数量/显存/利用率/温度。
- GPU采样用一只短命、非特权、无网络、只读rootfs、256MiB内存限制、GPU device request的Notebook镜像容器运行`nvidia-smi`。实际运行成功返回RTX3080、显存和温度；失败/未知时GPU请求回退CPU。
- 磁盘Critical(95%)或MemAvailable低于4GB时拒绝新Notebook；只影响新启动，不会杀掉现有容器。教师GPU页面读最新聚合资源快照。
- GPU slot启动预约包装DockerSpawner `start()`成功/异常时释放，stop时释放；启动后由Docker运行容器数计数。
- 环境变量默认：`MIN_HOST_MEMORY_AVAILABLE_MB=4096`、`HOST_MEMORY_WARNING_MB=8192`、`MIN_GPU_FREE_MEMORY_MB=2048`、`GPU_CONCURRENCY=4`、`DISK_WARNING_PERCENT=90`、`DISK_CRITICAL_PERCENT=95`。

## 实测

- PASS：GPU短命探针真实查询RTX 3080：总12288MB、使用约4MB、free约11909MB、util 0%、36C（本轮不同时间快照可能有数MB差异）。
- PASS：资源准入逻辑单测5项，覆盖内存拒绝、磁盘临界拒绝、GPU探针故障回退CPU、显存低回退CPU、遥测解析。
- PASS：Docker隔离测试调用实际spawn拒绝路径，当前磁盘95.38%得到明确“已暂停新Notebook启动以保护学生数据”，未创建Notebook；Nginx返回中文说明页；资源状态文件中有disk critical状态。
- PASS：`tests.integration.test_unified_env`在磁盘达到最终临界前的一轮7项全过，包括真实CUDA环境与GPU模式切换。
- BLOCKED：当前临界水位下再次完整GPU启动验收按准入设计被拒绝。不得抬高阈值以强行通过。
- 未实现：运行中容器的周期性对账/显存变化预警、排队UI、CPU核心实时百分比以外的进程级主机归因；当前CPU指标是短采样且可能受容器proc视图影响。GPU显存没有MIG硬隔离。

详见`host_resources.json`和受控失败路径。无镜像、数据卷、宿主其他项目被删除。
