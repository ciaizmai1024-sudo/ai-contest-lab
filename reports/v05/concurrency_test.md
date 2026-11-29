# 四人并发测试

状态：NOT RUN。没有创建4人并发账号，也没有在生产Portal/Hub上发起负载。主机基线RAM约6GiB available；GPU在用户通知后已释放（11:03复核显存1MiB，MemAvailable约57GiB）。Portal单服务上线后仍未进行4人端到端测试。该测试必须在独立测试栈运行，并统计登录、教材、互动实验、Notebook、练习、判题、模拟考试与自动收卷链路的CPU/RAM/VRAM/响应时间/排队时延/错误率；不能用单元测试替代。