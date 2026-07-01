# -*- coding: utf-8 -*-
"""
把 666OS/rules 的 Crypto 规则移植进 Egern_MultiCountry.yaml。

来源规则： https://cdn.jsdelivr.net/gh/666OS/rules@release/mihomo/domain/Crypto.txt
  - 以 '+.' 开头 -> domain_suffix
  - 无前缀的完整域名 -> domain
  - '#' 注释行忽略

做两件事（内联进配置，不加外部订阅）：
  1) policy_groups 里新增一个 select 组 “Crypto”（插在 Spotify 之后、Final 之前）
  2) rules 里新增 477 条内联域名规则，policy=Crypto
     （插在 Spotify 规则之后、Bahamut 之前，确保在 Global 兜底与 geoip CN 之前命中）

用法：python3 build_egern_crypto.py
输入：Egern_MultiCountry.yaml（同目录，已含韩国/英国）
输出：覆盖写回 Egern_MultiCountry.yaml（先备份为 .bak）
"""
import os
import shutil
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(HERE, 'Egern_MultiCountry.yaml')
BAK = os.path.join(HERE, 'Egern_MultiCountry.yaml.bak')
CRYPTO_LOCAL = os.path.join(HERE, 'Crypto.txt')

CRYPTO_URL = 'https://cdn.jsdelivr.net/gh/666OS/rules@release/mihomo/domain/Crypto.txt'
ICON = 'https://raw.githubusercontent.com/Orz-3/mini/master/Alpha/Bitcloud.png'


def load_crypto_lines():
    """优先用本地已下载的 Crypto.txt，否则联网拉取。"""
    text = None
    if os.path.exists(CRYPTO_LOCAL):
        with open(CRYPTO_LOCAL, encoding='utf-8') as fh:
            text = fh.read()
    else:
        with urllib.request.urlopen(CRYPTO_URL, timeout=30) as resp:
            text = resp.read().decode('utf-8')
        with open(CRYPTO_LOCAL, 'w', encoding='utf-8') as fh:
            fh.write(text)
    return text.splitlines()


def parse_rules(lines):
    """返回 (suffixes, exacts) 两个去重且保序的列表。"""
    suffixes, exacts = [], []
    seen_s, seen_e = set(), set()
    for raw in lines:
        s = raw.strip()
        if not s or s.startswith('#'):
            continue
        if s.startswith('+.'):
            dom = s[2:]
            if dom and dom not in seen_s:
                seen_s.add(dom)
                suffixes.append(dom)
        else:
            # 无前缀 = 精确域名；跳过任何异常字符行
            if s not in seen_e:
                seen_e.add(s)
                exacts.append(s)
    return suffixes, exacts


def build_group_block():
    """Crypto select 组，缩进与其它 select 组一致（2 空格 '- select:'）。"""
    lines = [
        '- select:',
        '    name: Crypto',
        '    policies:',
        '    - Singapore',
        '    - HongKong',
        '    - United States',
        '    - Japan',
        '    - Taiwan',
        '    - Korea',
        '    - United Kingdom',
        '    - Manual',
        f'    icon: {ICON}',
    ]
    return lines


def build_rule_block(suffixes, exacts):
    """内联规则，缩进与其它 rules 条目一致（2 空格 '- domain_suffix:'）。"""
    out = ['# ==== Crypto 加密货币/交易所 内联规则（来源 666OS/rules Crypto.txt）====']
    for dom in exacts:
        out.append('- domain:')
        out.append(f'    match: {dom}')
        out.append('    policy: Crypto')
    for dom in suffixes:
        out.append('- domain_suffix:')
        out.append(f'    match: {dom}')
        out.append('    policy: Crypto')
    return out


def insert_after(lines, pred, new_lines):
    for i, ln in enumerate(lines):
        if pred(ln):
            return lines[:i + 1] + new_lines + lines[i + 1:], True
    return lines, False


def main():
    crypto_lines = load_crypto_lines()
    suffixes, exacts = parse_rules(crypto_lines)

    with open(CFG, encoding='utf-8') as fh:
        lines = fh.read().split('\n')

    if any(l.strip() == 'name: Crypto' for l in lines):
        print('检测到已存在 Crypto 组，跳过（避免重复）。')
        return

    # 备份
    shutil.copyfile(CFG, BAK)

    # 1) 插 select 组：在 Spotify 组的 icon 行之后（该行是 Spotify 块结尾）
    group_block = build_group_block()
    lines, ok1 = insert_after(
        lines,
        lambda l: l.strip() == ('icon: https://raw.githubusercontent.com/'
                                'Koolson/Qure/master/IconSet/Color/Spotify.png'),
        group_block,
    )
    if not ok1:
        raise RuntimeError('未找到 Spotify select 组的 icon 锚点')

    # 2) 插内联规则：在 Spotify 规则的 "policy: Spotify" 行之后
    rule_block = build_rule_block(suffixes, exacts)
    lines, ok2 = insert_after(
        lines,
        lambda l: l.strip() == 'policy: Spotify',
        rule_block,
    )
    if not ok2:
        raise RuntimeError('未找到 Spotify rule_set 的 policy 锚点')

    with open(CFG, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines))

    print(f'完成。备份：{BAK}')
    print(f'Crypto 组已插入；内联规则：domain={len(exacts)} + '
          f'domain_suffix={len(suffixes)}，共 {len(exacts) + len(suffixes)} 条')


if __name__ == '__main__':
    main()
