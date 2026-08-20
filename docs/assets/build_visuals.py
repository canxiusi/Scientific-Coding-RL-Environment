"""Generate bilingual RL workflow diagrams with the Python standard library."""
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
INK, MUTED, BLUE, TEAL = '#16324a', '#526a80', '#2563a8', '#087f79'


def text(x, y, value, size=20, color=INK, weight=400):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(value)}</text>'


def box(x, y, w, h, fill='white', stroke='#d5e0e9', dashed=False):
    dash = ' stroke-dasharray="8 6"' if dashed else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{fill}" stroke="{stroke}" stroke-width="2"{dash}/>'


def arrow(path, color=BLUE, dashed=False):
    dash = ' stroke-dasharray="7 6"' if dashed else ''
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="3" marker-end="url(#arrow-{color[1:]})"{dash}/>'


def build(lang):
    zh = lang == 'zh'
    def label(cn, en):
        return cn if zh else en
    title = label('Scientific Coding · 基于可验证奖励的强化学习', 'Scientific Coding · Reinforcement learning with verifiable rewards')
    b = [box(0, 0, 1440, 910, '#f5f8fb', '#f5f8fb'),
         text(42, 58, title, 31, weight=700),
         text(42, 97, label('七个领域的真实仓库修复任务 · 完整源码工作区 · 任务专属可执行检查', 'Seven repository repair tasks · Full source workspaces · Executable task checks'), 21, MUTED),
         box(40, 148, 240, 496, '#163b55', '#163b55'),
         text(62, 188, label('01  任务与起始状态', '01  Task + initial state'), 22, 'white', 700)]
    rows = [label('7 个领域，各 1 道题', '7 domains, 1 task each'),
            label('题面 + 固定 Git 提交', 'Prompt + pinned commit'),
            label('完整仓库源码快照', 'Full repository export'),
            label('代码、测试、文档', 'Code, tests, docs'),
            label('恢复初始状态', 'Restore the initial tree')]
    for i, row in enumerate(rows):
        b += [box(58, 216+i*73, 204, 55, '#244b66', '#456780'), text(72, 250+i*73, row, 17, 'white', 500)]
    b += [arrow('M 280 374 L 326 374'),
          box(326, 148, 514, 496, '#eef5fd', '#a4bfdc'),
          text(350, 188, label('02  单次作答中的多步交互', '02  Multi-step interaction within an attempt'), 22, BLUE, 700),
          box(352, 215, 414, 66, '#2563a8', '#2563a8'),
          text(374, 245, label('智能体策略', 'Agent policy'), 22, 'white', 700),
          text(374, 268, label('由外部 rollout runner 驱动', 'Driven by an external rollout runner'), 16, '#e1efff'),
          arrow('M 559 281 L 559 317'),
          box(352, 325, 414, 100),
          text(374, 356, label('动作', 'Actions'), 22, BLUE, 700),
          text(374, 386, label('阅读源码 → 编辑代码 → 运行命令与测试', 'Read source → edit code → run commands'), 18),
          text(374, 411, label('在 /app 的完整项目内持续工作', 'Work inside the complete project in /app'), 17, MUTED),
          arrow('M 559 425 L 559 457'),
          box(352, 465, 414, 100),
          text(374, 497, label('观察', 'Observations'), 22, BLUE, 700),
          text(374, 527, label('文件内容、stdout / stderr、测试结果', 'Files, stdout / stderr and local test results'), 18),
          text(374, 552, label('工具反馈用于下一步决策', 'Tool feedback informs the next action'), 17, MUTED),
          arrow('M 766 515 L 807 515 L 807 248 L 774 248'),
          text(350, 610, label('完成作答 → 导出本题指定的生产代码目录', 'Finish → export the designated production subtree'), 18, BLUE, 600),
          arrow('M 840 374 L 884 374'),
          box(892, 148, 508, 496, '#ecf7f3', '#a7cfc5'),
          text(916, 188, label('03  独立验证与终局奖励', '03  Independent verification + terminal reward'), 22, TEAL, 700),
          box(918, 215, 456, 116),
          text(940, 248, label('任务专属判分器', 'Task-specific verifier'), 23, TEAL, 700),
          text(940, 280, label('调用真实项目 API / 编译并运行 C++ 检查', 'Exercise project APIs / compile and test C++'), 18),
          text(940, 308, label('独立测试与参考解位于作答工作区之外', 'Checks and solutions stay outside the agent tree'), 17, MUTED),
          arrow('M 1146 331 L 1146 363', TEAL),
          box(918, 371, 456, 113, '#087f79', '#087f79'),
          text(940, 405, label('r = 通过检查数 / 检查总数', 'r = passed checks / total checks'), 24, 'white', 700),
          text(940, 439, 'reward.json → functional ∈ [0, 1]', 22, 'white'),
          text(940, 467, label('每次作答结束后评分', 'Score once the attempt is submitted'), 17, '#d6f3ed'),
          text(920, 531, label('同时输出逐项结果与错误状态', 'Return per-case results and error status'), 19, TEAL, 600),
          text(920, 561, label('基础设施故障的样本不进入训练', 'Exclude infrastructure failures from training'), 18, MUTED),
          text(920, 608, label('当前交付到此处的环境与评分能力', 'Environment and scoring are included in this release'), 17, TEAL),
          arrow('M 1146 644 L 1146 687', MUTED, True),
          box(892, 695, 508, 115, '#f8f9fb', '#93a3b1', True),
          text(916, 730, label('后续接入 · 外部训练器', 'Future integration · External trainer'), 23, MUTED, 700),
          text(916, 761, label('采样与轨迹记录 → 策略更新 → 下一轮', 'Collect rollouts → update policy → next attempt'), 18, MUTED),
          text(916, 791, label('GRPO / SFT 本版尚未实现', 'GRPO / SFT are not implemented in this release'), 17, MUTED),
          arrow('M 892 752 L 160 752 L 160 654', MUTED, True),
          text(326, 733, label('更新后的策略 + 重置后的仓库', 'Updated policy + a freshly reset repository'), 19, MUTED, 600),
          text(326, 784, label('虚线表示未来训练接入', 'Dashed paths indicate future training integration'), 17, MUTED),
          text(42, 866, label('轮内根据工具反馈继续作答，轮末用可验证奖励评价代码行为。', 'Tool feedback guides each action. Verifiable terminal rewards measure the submitted code.'), 22, INK, 600)]
    markers = ''.join(f'<marker id="arrow-{c[1:]}" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="M 0 0 L 9 5 L 0 10 Z" fill="{c}"/></marker>' for c in [BLUE, TEAL, MUTED])
    desc = label('实线展示任务重置、智能体动作观察循环、提交代码、独立验证和终局奖励。虚线展示尚未实现的训练器更新与下一轮。', 'Solid paths show task setup, actions and observations, code submission, verification and reward. Dashed paths show future policy training and reset.')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="910" viewBox="0 0 1440 910" role="img" aria-labelledby="title desc" xml:lang="{lang}"><title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc><defs>{markers}</defs><g font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif">'+''.join(b)+'</g></svg>\n'
    (HERE / f'rl-environment.{lang}.svg').write_text(svg)


if __name__ == '__main__':
    for language in ['zh', 'en']:
        build(language)
