# Minimal Refactor Test Project

这是一个用于测试代码重构 agent 的最小项目。

特点：
- 文件少，便于结构分析
- 故意保留一些适合识别的结构问题
- 不依赖 GUI 框架，直接运行即可

可尝试让 refactor agent 识别的问题：
1. MainWindow 同时负责页面流程和项目文件读写
2. DesignRequirementPanel 中有重复校验逻辑
3. file_ops.py 中有硬编码路径
4. calculation.py 中有一个职责偏多的函数
