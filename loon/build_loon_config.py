# -*- coding: utf-8 -*-
"""
基于 iKeLee 的 Loon 进阶配置，扩展更多国家/地区分流。
原配置只有：香港 台湾 日本 韩国 新加坡 美国（+游戏+全球）。
本脚本在完全相同的模式下追加更多国家，方便机场含多国节点时分流。

用法：python3 build_loon_config.py
输入：loon_orig.lcf（同目录，原始配置）
输出：Loon_Advanced_Config_MultiCountry.lcf
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'loon_orig.lcf')
OUT = os.path.join(HERE, 'Loon_Advanced_Config_MultiCountry.lcf')

ICON = 'https://raw.githubusercontent.com/Orz-3/mini/master/Color'
SSID_ICON = f'{ICON}/SSID.png'

# 排除词：沿用原配置（回国/校园/游戏…），保证地区组里不混入这些节点
EXCLUDE = r'(?!.*((?i)回国|校园|游戏|🎮|(\b(GAME)\b)))'

# ---------------------------------------------------------------------------
# 新增国家定义：
#   key      -> 组名前缀（如“英国” -> 英国节点/英国手动策略…）
#   icon     -> Orz-3/mini Color 图标文件名（不含 .png）
#   keys     -> 名称匹配关键词（emoji、中文、城市），用 | 连接
#   codes    -> 英文/缩写代码（会套上 \b(...)(\d+)?\b 词边界），用 | 连接
# 已存在的 6 个国家不在此列出，避免重复。
# ---------------------------------------------------------------------------
COUNTRIES = [
    # —— 欧洲 ——
    dict(key='英国', icon='GB', keys='🇬🇧|英国|伦敦',
         codes='UK|GB|GBR|United Kingdom|Britain|London'),
    dict(key='德国', icon='DE', keys='🇩🇪|德国|法兰克福',
         codes='DE|DEU|Germany|Frankfurt'),
    dict(key='法国', icon='FR', keys='🇫🇷|法国|巴黎',
         codes='FR|FRA|France|Paris'),
    dict(key='荷兰', icon='NL', keys='🇳🇱|荷兰|阿姆斯特丹',
         codes='NL|NLD|Netherlands|Amsterdam'),
    dict(key='俄罗斯', icon='RU', keys='🇷🇺|俄罗斯|俄国|莫斯科|圣彼得堡',
         codes='RU|RUS|Russia|Moscow'),
    dict(key='土耳其', icon='TR', keys='🇹🇷|土耳其|伊斯坦布尔',
         codes='TR|TUR|Turkey|Istanbul'),
    dict(key='意大利', icon='IT', keys='🇮🇹|意大利|米兰|罗马',
         codes='IT|ITA|Italy|Milan|Rome'),
    # —— 美洲 ——
    dict(key='加拿大', icon='CA', keys='🇨🇦|加拿大|多伦多|温哥华',
         codes='CA|CAN|Canada|Toronto|Vancouver'),
    dict(key='巴西', icon='BR', keys='🇧🇷|巴西|圣保罗',
         codes='BR|BRA|Brazil|Sao Paulo'),
    dict(key='阿根廷', icon='AR', keys='🇦🇷|阿根廷|布宜诺斯艾利斯',
         codes='AR|ARG|Argentina'),
    # —— 大洋洲 ——
    dict(key='澳大利亚', icon='AU', keys='🇦🇺|澳大利亚|澳洲|悉尼|墨尔本',
         codes='AU|AUS|Australia|Sydney|Melbourne'),
    # —— 亚洲（其他）——
    dict(key='马来西亚', icon='MY', keys='🇲🇾|马来西亚|马来|吉隆坡',
         codes='MY|MYS|Malaysia|Kuala Lumpur'),
    dict(key='泰国', icon='TH', keys='🇹🇭|泰国|曼谷',
         codes='TH|THA|Thailand|Bangkok'),
    dict(key='越南', icon='VN', keys='🇻🇳|越南|胡志明|河内',
         codes='VN|VNM|Vietnam'),
    dict(key='菲律宾', icon='PH', keys='🇵🇭|菲律宾|马尼拉',
         codes='PH|PHL|Philippines|Manila'),
    dict(key='印度', icon='IN', keys='🇮🇳|印度|孟买|班加罗尔',
         codes='IN|IND|India|Mumbai'),
    dict(key='印尼', icon='ID', keys='🇮🇩|印尼|印度尼西亚|雅加达',
         codes='ID|IDN|Indonesia|Jakarta'),
    dict(key='阿联酋', icon='AE', keys='🇦🇪|阿联酋|迪拜|阿布扎比',
         codes='AE|ARE|Dubai|Emirates'),
    dict(key='西班牙', icon='ES', keys='🇪🇸|西班牙|马德里|巴塞罗那',
         codes='ES|ESP|Spain|Madrid|Barcelona'),
    dict(key='瑞士', icon='CH', keys='🇨🇭|瑞士|苏黎世|日内瓦',
         codes='CH|CHE|Switzerland|Zurich|Geneva'),
    dict(key='墨西哥', icon='MX', keys='🇲🇽|墨西哥|墨西哥城',
         codes='MX|MEX|Mexico'),
    dict(key='南非', icon='ZA', keys='🇿🇦|南非|约翰内斯堡|开普敦',
         codes='ZA|ZAF|South Africa|Johannesburg'),
]
# 去掉占位
COUNTRIES = [c for c in COUNTRIES if c['keys']]


def filter_line(c):
    key = c['key']
    name_part = c['keys']
    code_part = c['codes']
    inner = f'{name_part}|(\\b({code_part})(\\d+)?\\b)'
    return (f'{key}节点=NameRegex, '
            f'FilterKey="^(?=.*((?i){inner})){EXCLUDE}.*$"')


def manual_scene(c):
    k = c['key']
    return (f'{k}手动场景=ssid, default={k}手动策略, cellular={k}手动策略, '
            f'"PHICOMM_5G"=DIRECT, img-url={SSID_ICON}')


def auto_scene(c):
    k = c['key']
    return (f'{k}自动场景=ssid, default={k}自动策略, cellular={k}自动策略, '
            f'"PHICOMM_5G"=DIRECT, img-url={SSID_ICON}')


def manual_policy(c):
    k, ic = c['key'], c['icon']
    return f'{k}手动策略=select, {k}节点, img-url={ICON}/{ic}.png'


def auto_policy(c):
    k, ic = c['key'], c['icon']
    return (f'{k}自动策略=url-test, {k}节点, interval=60, tolerance=50, '
            f'img-url={ICON}/{ic}.png')


def insert_after(lines, anchor_pred, new_lines):
    """在满足 anchor_pred 的最后一行之后插入 new_lines。"""
    idx = None
    for i, ln in enumerate(lines):
        if anchor_pred(ln):
            idx = i
    if idx is None:
        raise RuntimeError('anchor not found')
    return lines[:idx + 1] + new_lines + lines[idx + 1:]


def main():
    with open(SRC, encoding='utf-8') as fh:
        lines = fh.read().split('\n')

    # 1) Remote Filter：在“美国节点=”之后插入各国筛选
    lines = insert_after(
        lines,
        lambda l: l.startswith('美国节点='),
        [filter_line(c) for c in COUNTRIES],
    )

    # 2) Proxy Group - 手动场景：在“美国手动场景=”之后
    lines = insert_after(
        lines,
        lambda l: l.startswith('美国手动场景='),
        [manual_scene(c) for c in COUNTRIES],
    )

    # 3) Proxy Group - 自动场景：在“美国自动场景=”之后
    lines = insert_after(
        lines,
        lambda l: l.startswith('美国自动场景='),
        [auto_scene(c) for c in COUNTRIES],
    )

    # 4) 手动策略：在“美国手动策略=”之后
    lines = insert_after(
        lines,
        lambda l: l.startswith('美国手动策略='),
        [manual_policy(c) for c in COUNTRIES],
    )

    # 5) 自动策略：在“美国自动策略=”之后
    lines = insert_after(
        lines,
        lambda l: l.startswith('美国自动策略='),
        [auto_policy(c) for c in COUNTRIES],
    )

    # 6) 兜底后备策略 fallback：把新国家的“自动场景”追加进列表
    extra = ', '.join(f'{c["key"]}自动场景' for c in COUNTRIES)
    for i, ln in enumerate(lines):
        if ln.startswith('兜底后备策略=fallback,'):
            lines[i] = ln.replace(
                '美国自动场景,',
                f'美国自动场景, {extra},',
            )
            break

    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines))

    print(f'已生成：{OUT}')
    print(f'新增国家 {len(COUNTRIES)} 个：' + '、'.join(c['key'] for c in COUNTRIES))


if __name__ == '__main__':
    main()
