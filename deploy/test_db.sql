-- 仅由 MySQL 容器首次初始化时执行。依赖官方镜像创建的 taskflow 用户，供 pytest 使用。
CREATE DATABASE IF NOT EXISTS taskflow_test CHARACTER SET utf8mb4;
GRANT ALL ON `taskflow\_test`.* TO 'taskflow'@'%';
