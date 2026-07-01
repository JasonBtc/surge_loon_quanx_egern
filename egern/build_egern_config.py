# -*- coding: utf-8 -*-
"""
基于 Repcz 的 Egern 配置（YAML），新增韩国、英国节点分流。
原配置有 5 个国家 auto_test 组：HongKong / United States / Singapore / Japan / Taiwan。
本脚本用文本插入法（不经 YAML 往返，完整保留注释与键顺序）：
  1) 在 Taiwan 的 auto_test 组后新增 Korea、United Kingdom 两个 auto_test 组
  2) 把这两国加进所有列了国家的 select 组（含 Taiwan 的组）

用法：python3 build_egern_config.py
输入：egern_orig.yaml（同目录）
输出：Egern_MultiCountry.yaml
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'egern_orig.yaml')
OUT = os.path.join(HERE, 'Egern_MultiCountry.yaml')

ICON = 'https://raw.githubusercontent.com/Koolson/Qure/master/IconSet/Color'

# 新增国家的 auto_test 组定义（严格沿用原文件缩进与字段顺序）
NEW_GROUPS = [
    dict(name='Korea',
         filt=r'(?i)🇰🇷|韩国|首尔|(\b(KR|KOR|Korea|Seoul)\b)',
         icon=f'{ICON}/Korea.png'),
    dict(name='United Kingdom',
         filt=r'(?i)🇬🇧|英国|伦敦|(\b(UK|GB|Britain|London)\b)',
         icon=f'{ICON}/United_Kingdom.png'),
]


def auto_test_block(c):
    """生成一个 auto_test 组（与原文件格式逐字段对齐）。"""
    return (
        f'- auto_test:\n'
        f'    name: {c["name"]}\n'
        f'    policies:\n'
        f'    - Manual\n'
        f'    flatten: true\n'
        f'    filter: {c["filt"]}\n'
        f'    tolerance: 0\n'
        f'    icon: {c["icon"]}\n'
    )


def main():
    with open(SRC, encoding='utf-8') as fh:
        text = fh.read()

    # ---- 1) select 组：在 "- Taiwan\n    - Manual" 处，Taiwan 后插入两国 ----
    #    只有列了国家的 select 组会命中（Emby 只有 Manual，不含 Taiwan，自动跳过）
    old_sel = '    - Taiwan\n    - Manual\n'
    new_sel = '    - Taiwan\n    - Korea\n    - United Kingdom\n    - Manual\n'
    n_sel = text.count(old_sel)
    text = text.replace(old_sel, new_sel)

    # ---- 2) auto_test 组：在 "rules:" 之前插入 Korea、United Kingdom ----
    marker = '\nrules:\n'
    assert marker in text, 'rules: 段未找到'
    blocks = ''.join(auto_test_block(c) for c in NEW_GROUPS)
    text = text.replace(marker, '\n' + blocks + 'rules:\n', 1)

    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(text)

    print(f'已生成：{OUT}')
    print(f'新增 auto_test 国家组 {len(NEW_GROUPS)} 个：'
          + '、'.join(c['name'] for c in NEW_GROUPS))
    print(f'select 组注入次数：{n_sel}（每个含国家的 select 组各加 2 国）')


if __name__ == '__main__':
    main()
