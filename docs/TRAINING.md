# Future training integration

This release supplies executable RLVR tasks and verifiers. GRPO optimization, model serving, rollout-token capture, SFT trajectory generation, supervision masks, training datasets and training curves are outside the implemented scope.

A future trainer should start each attempt from a fresh task workspace, ask the current policy to solve the instruction, transfer the resulting workspace to the independent verifier, and associate the returned functional reward with the exact generated action tokens. Group-based optimization requires several independent attempts for the same task and current policy. An all-equal reward group provides no relative ranking signal.

Read `reward.json` only after successful verifier completion. Infrastructure errors, missing files and malformed reward outputs must be tagged as environment errors and excluded. Candidate exceptions and resource-limit violations are task failures. Retain the reason and per-case results. Never reuse a reward from an earlier attempt.

SFT can later use independently reviewed successful trajectories. Reference solutions in `solution/` establish solvability and contain no recorded teacher action sequence. They are not ready-made SFT trajectories. Original Frontier-Bench teacher data is deliberately not packaged.

For a training experiment, build a larger task collection and separate training tasks from held-out evaluation tasks. Seven repository tasks and fixed public cases support integration checks. Generalization and scaling conclusions require additional evidence. Preserve the same tool interface between collection and training, log exact package and image versions, and account for failed or truncated attempts.

## 后续训练接入

本版只交付环境、任务和可执行奖励。未实现 GRPO 优化器、SFT 数据管线、模型服务或训练曲线。

后续做 GRPO 时，每组从同一个初始提交启动多份独立环境，保存当前策略实际生成的动作及对应 token，再读取各次作答的 functional 奖励。环境错误、超时中止或缺失奖励都需要单独记录。判分服务失败的样本应从训练中剔除。同组奖励没有差异时，无法提供组内相对排序信号。

后续做 SFT 时，需要单独取得来源明确、经过复核的轨迹，按工具协议和训练模板转换，并验证损失掩码。参考补丁只用来验证任务可解性。公开的测试、补丁和分数都留在作答工作区之外。
