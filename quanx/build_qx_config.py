# -*- coding: utf-8 -*-
"""
基于 @ddgksf2013 的 QuantumultX 配置，扩展更多国家/地区分流。
原配置 [policy] 里只有 5 个地区组：香港 台湾 日本 狮城(新加坡) 美国，且缺韩国。
本脚本在完全相同的 url-latency-benchmark + server-tag-regex 模式下，
追加韩国 + 与 Loon 配置一致的那批国家，方便机场含多国节点时分流。

QX 正则注意点（已在下方规避）：
  * 现有组用单字匹配(港|台|日|新|美)，新国家若也用单字会互相误伤，
    故新国家中文一律用「完整国名」匹配，英文代码加 \\b 词边界。
  * 印度「印度」是「印度尼西亚」的子串 -> 印度用 印度(?!尼) 排除印尼。
  * 瑞士的「日内瓦」含「日」会被日本组抢 -> 瑞士只保留「苏黎世」中文，
    日内瓦改用英文 Geneva。
  * 新国家组统一排除 6 个主要单字(港|台|日|韩|新|美)，防中转命名的节点泄漏。

用法：python3 build_qx_config.py
输入：qx_orig.conf（同目录，原始配置）
输出：QuantumultX_MultiCountry.conf
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'qx_orig.conf')
OUT = os.path.join(HERE, 'QuantumultX_MultiCountry.conf')

ICON = 'https://raw.githubusercontent.com/Orz-3/mini/master/Color'

# 新国家组统一排除的 6 个主要单字（各组排除「除自己以外」的主要地区）
MAJORS = ['港', '台', '日', '韩', '新', '美']

# ---------------------------------------------------------------------------
# 国家定义：
#   name  -> 组名（如 英国节点）
#   icon  -> Orz-3/mini Color 图标文件名（不含 .png）
#   zh    -> 中文匹配片段（完整国名/安全城市名），用 | 连接；可含 emoji 旗
#   codes -> 英文/缩写代码（会套上 \b(...)\b 词边界并加 (?i) 不区分大小写）
# 已存在的 5 地区(港台日新美)不在此列；韩国单独补一个组。
# ---------------------------------------------------------------------------
KOREA = dict(name='韩国节点', icon='KR', zh='🇰🇷|韩国|韓|首尔',
             codes='KR|KOR|Korea|Seoul')

COUNTRIES = [
    # —— 欧洲 ——
    dict(name='英国节点', icon='GB', zh='🇬🇧|英国|伦敦',
         codes='UK|GB|GBR|Britain|London'),
    dict(name='德国节点', icon='DE', zh='🇩🇪|德国|法兰克福',
         codes='DE|DEU|Germany|Frankfurt'),
    dict(name='法国节点', icon='FR', zh='🇫🇷|法国|巴黎',
         codes='FR|FRA|France|Paris'),
    dict(name='荷兰节点', icon='NL', zh='🇳🇱|荷兰|阿姆斯特丹',
         codes='NL|NLD|Netherlands|Amsterdam'),
    dict(name='俄罗斯节点', icon='RU', zh='🇷🇺|俄罗斯|俄国|莫斯科|圣彼得堡',
         codes='RU|RUS|Russia|Moscow'),
    dict(name='土耳其节点', icon='TR', zh='🇹🇷|土耳其|伊斯坦布尔',
         codes='TR|TUR|Turkey|Istanbul'),
    dict(name='意大利节点', icon='IT', zh='🇮🇹|意大利|米兰|罗马',
         codes='IT|ITA|Italy|Milan|Rome'),
    dict(name='西班牙节点', icon='ES', zh='🇪🇸|西班牙|马德里|巴塞罗那',
         codes='ES|ESP|Spain|Madrid|Barcelona'),
    dict(name='瑞士节点', icon='CH', zh='🇨🇭|瑞士|苏黎世',
         codes='CH|CHE|Switzerland|Zurich|Geneva'),
    # —— 美洲 ——
    dict(name='加拿大节点', icon='CA', zh='🇨🇦|加拿大|多伦多|温哥华',
         codes='CA|CAN|Canada|Toronto|Vancouver'),
    dict(name='巴西节点', icon='BR', zh='🇧🇷|巴西|圣保罗',
         codes='BR|BRA|Brazil'),
    dict(name='阿根廷节点', icon='AR', zh='🇦🇷|阿根廷|布宜诺斯艾利斯',
         codes='AR|ARG|Argentina'),
    dict(name='墨西哥节点', icon='MX', zh='🇲🇽|墨西哥|墨西哥城',
         codes='MX|MEX|Mexico'),
    # —— 大洋洲 ——
    dict(name='澳大利亚节点', icon='AU', zh='🇦🇺|澳大利亚|澳洲|悉尼|墨尔本',
         codes='AU|AUS|Australia|Sydney|Melbourne'),
    # —— 非洲 ——
    dict(name='南非节点', icon='ZA', zh='🇿🇦|南非|约翰内斯堡|开普敦',
         codes='ZA|ZAF|Johannesburg'),
    # —— 亚洲（其他）——
    dict(name='马来西亚节点', icon='MY', zh='🇲🇾|马来西亚|马来|吉隆坡',
         codes='MY|MYS|Malaysia'),
    dict(name='泰国节点', icon='TH', zh='🇹🇭|泰国|曼谷',
         codes='TH|THA|Thailand|Bangkok'),
    dict(name='越南节点', icon='VN', zh='🇻🇳|越南|胡志明|河内',
         codes='VN|VNM|Vietnam'),
    dict(name='菲律宾节点', icon='PH', zh='🇵🇭|菲律宾|马尼拉',
         codes='PH|PHL|Philippines|Manila'),
    # 印度：印度 是 印度尼西亚 的子串，用 印度(?!尼) 排除印尼
    dict(name='印度节点', icon='IN', zh='🇮🇳|印度(?!尼)|孟买|班加罗尔',
         codes='IN|IND|India|Mumbai'),
    dict(name='印尼节点', icon='ID', zh='🇮🇩|印尼|印度尼西亚|雅加达',
         codes='ID|IDN|Indonesia|Jakarta'),
    dict(name='阿联酋节点', icon='AE', zh='🇦🇪|阿联酋|迪拜|阿布扎比',
         codes='AE|ARE|Dubai|Emirates'),
]


def policy_line(c, exclude_majors):
    """生成一条 url-latency-benchmark 地区组。"""
    codes = c['codes']
    inc = f"{c['zh']}|(?i)\\b({codes})\\b"
    exc = '|'.join(exclude_majors)
    regex = f"(?=.*({inc}))^((?!({exc})).)*$"
    return (f"url-latency-benchmark={c['name']}, server-tag-regex={regex}, "
            f"check-interval=1200, tolerance=0, img-url={ICON}/{c['icon']}.png")


def insert_after(lines, pred, new_lines):
    idx = None
    for i, ln in enumerate(lines):
        if pred(ln):
            idx = i
    if idx is None:
        raise RuntimeError('anchor not found')
    return lines[:idx + 1] + new_lines + lines[idx + 1:]


def main():
    with open(SRC, encoding='utf-8') as fh:
        lines = fh.read().split('\n')

    # 1) 韩国组：排除「除韩以外」的 5 个主要单字
    korea_line = policy_line(KOREA, [m for m in MAJORS if m != '韩'])
    # 各新国家组：排除全部 6 个主要单字
    country_lines = [korea_line] + [policy_line(c, MAJORS) for c in COUNTRIES]

    # 插在「美国节点」这条 url-latency-benchmark 之后
    lines = insert_after(
        lines,
        lambda l: l.startswith('url-latency-benchmark=美国节点,'),
        country_lines,
    )

    # 2) 把新地区组追加进「全球加速」static 菜单，方便手动选择
    new_names = [KOREA['name']] + [c['name'] for c in COUNTRIES]
    extra = ', '.join(new_names)
    for i, ln in enumerate(lines):
        if ln.startswith('static=全球加速,'):
            lines[i] = ln.replace('美国节点, proxy,',
                                  f'美国节点, {extra}, proxy,')
            break

    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines))

    print(f'已生成：{OUT}')
    print(f'新增地区组 {len(country_lines)} 个：'
          + '、'.join(n.replace('节点', '') for n in new_names))


if __name__ == '__main__':
    main()
