# Docker / DATA_DIR 磁盘保护与迁移方案（未执行）

## 当前事实

- 根分区约457G，已用411G，可用24G（95%）。
- Docker：Notebook CUDA统一镜像10.8GB；CUDA基础镜像10.1GB；旧CPU镜像1.33GB。`docker system df -v` 报build cache约13.43GB，但不能由此认定全部可删除或安全回收。
- `DATA_DIR` 含PostgreSQL、Hub SQLite、学生目录及备份。不得将其当缓存清理。
- 机器另有 `/mnt/win_d`、`/mnt/qnap` 挂载；是否适合持久生产Docker数据、是否开机自动挂载、权限/稳定性/备份策略均未核实。

## 禁止项

- 禁止运行 `docker system prune -a --volumes`。
- 未经逐项确认不得删除任何镜像、build cache、volume、学生数据、PostgreSQL目录、Hub状态或其它AI项目资源。
- 不在Docker服务运行时用`mv`或改`data-root`。
- 不把QNAP/Windows共享盘直接用作Docker overlay2根目录，除非验证其文件系统语义、锁、xattr、fsync、性能及恢复能力。

## 迁移前清点和备份（管理员执行）

1. 确认目标本地Linux文件系统（推荐额外本地SSD/ext4或xfs），挂载选项、UUID、可用容量、SMART/RAID、自动挂载与启动顺序。
2. 记录：`docker info`的Docker Root Dir、`DATA_DIR`、`docker compose config`、镜像ID、容器配置、网络、卷、`df -hT`、`du -xhd1`（排除跨盘）。
3. 数据库一致性备份：`pg_dump -Fc`，另备份PostgreSQL目录冷备；Hub SQLite先停止Hub后冷备。备份配置及`.env`使用加密存储，严格600权限，不放Git。
4. 备份`data/users/`、Hub状态、课程manifest、课程发布目录；教师材料另走受限备份；备份权限、属主、ACL、xattrs与符号链接元数据。
5. 至少恢复一次到隔离位置，验证PostgreSQL表/账号/attempt、Hub状态、学生文件哈希和Notebook读取。

## Docker data-root迁移（须维护窗口和管理员批准）

1. 选择新的本地Linux文件系统路径，如`/mnt/docker-data`；确认空闲空间足以容纳当前Root Dir并保留增长空间。
2. 停止Compose服务，并核对真实学生知情；停止Docker daemon。不要在活跃写入中复制。
3. 通过`rsync -aHAXS --numeric-ids`完整复制原Root Dir至新盘临时目录，核对文件数量、容量和关键层数据；保留原目录不动。
4. 配置daemon `data-root`，执行`dockerd --validate`（如版本支持）、启动Docker；检查镜像ID、容器、网络、卷和日志。再启动Compose并做登录、Hub OAuth、Notebook文件保存、GPU可见性验收。
5. 观察至少一个教学周期，备份状态和日志。确认所有服务使用新Root Dir后，再由管理员另行批准原盘回收；不自动删除原目录。

## DATA_DIR迁移（可独立于Docker Root Dir）

1. 先定位`.env`实际DATA_DIR，不把Postgres内数据卷与宿主路径混淆。
2. 维护窗口停Portal/Hub/Postgres，完整冷备；复制后验证UID/GID、mode、硬链接、ACL/xattrs、磁盘空间及PostgreSQL版本。
3. 修改`.env`和Compose bind mounts，Hub数据库路径与学生目录必须保持Hub/宿主同绝对路径；启动后做DB与Notebook读写验收。
4. 原目录至少保留只读回滚副本，确认备份可恢复后才另行授权清理。

## 回滚

停止Compose及Docker daemon，恢复原daemon配置与DATA_DIR配置；重新指向原Root Dir和数据路径，检查镜像ID、DB、Hub SQLite、学生目录哈希。任何迁移失败都不删除旧数据。

## 需要管理员确认

- 目标盘及生命周期；停机维护窗口；备份介质与恢复负责人；容许停机时长；旧副本保留时间。
- 本计划只记录可审计步骤，本轮未进行迁移或清理。
