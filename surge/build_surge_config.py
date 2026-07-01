# -*- coding: utf-8 -*-
"""
基于 ClashConnectRules 的 Surge 配置，扩展更多国家/地区分流。
原配置已有 7 个地区组：香港 台湾 日本 新加坡 美国 英国 韩国。
本脚本按完全相同的模式（url-test + policy-regex-filter）追加更多国家。

用法：python3 build_surge_config.py
输入：surge_orig.conf（同目录，原始配置）
输出：Surge_MultiCountry.conf
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'surge_orig.conf')
OUT = os.path.join(HERE, 'Surge_MultiCountry.conf')

ICON = 'https://raw.githubusercontent.com/lige47/QuanX-icon-rule/main/icon/01Country'
TEST = ('url=http://cp.cloudflare.com/generate_204, interval=300, '
        'tolerance=50, timeout=3')

# ---------------------------------------------------------------------------
# 新增国家定义（已有的 7 个不在此列）：
#   name   -> 策略组名（英文，含空格的会自动加引号）
#   icon   -> lige47 图标库 01Country 下文件名（不含 .png）
#   filt   -> policy-regex-filter 的值（emoji|中文|城市|英文代码加\b词边界）
# 注意 Surge 正则同样会子串误伤：印度->印度尼西亚，故印度用 印度(?!尼)。
# 含敏感单字的城市名（如日内瓦含“日”）一律不放进中文匹配。
# ---------------------------------------------------------------------------
COUNTRIES = [
    # —— 欧洲 ——
    dict(name='Germany',     icon='Germany',        filt=r'🇩🇪|德国|法兰克福|\b(DE|DEU|Germany|Frankfurt)\b'),
    dict(name='France',      icon='France',         filt=r'🇫🇷|法国|巴黎|\b(FR|FRA|France|Paris)\b'),
    dict(name='Netherlands', icon='Netherlands',    filt=r'🇳🇱|荷兰|阿姆斯特丹|\b(NL|NLD|Netherlands|Amsterdam)\b'),
    dict(name='Russia',      icon='Russia',         filt=r'🇷🇺|俄罗斯|俄国|莫斯科|圣彼得堡|\b(RU|RUS|Russia|Moscow)\b'),
    dict(name='Turkey',      icon='Turkey',         filt=r'🇹🇷|土耳其|伊斯坦布尔|\b(TR|TUR|Turkey|Istanbul)\b'),
    dict(name='Italy',       icon='Italy',          filt=r'🇮🇹|意大利|米兰|罗马|\b(IT|ITA|Italy|Milan|Rome)\b'),
    dict(name='Spain',       icon='Spain',          filt=r'🇪🇸|西班牙|马德里|巴塞罗那|\b(ES|ESP|Spain|Madrid|Barcelona)\b'),
    dict(name='Switzerland', icon='Switzerland',    filt=r'🇨🇭|瑞士|苏黎世|\b(CH|CHE|Switzerland|Zurich|Geneva)\b'),
    # —— 美洲 ——
    dict(name='Canada',      icon='Canada',         filt=r'🇨🇦|加拿大|多伦多|温哥华|\b(CA|CAN|Canada|Toronto|Vancouver)\b'),
    dict(name='Brazil',      icon='Brazil',         filt=r'🇧🇷|巴西|圣保罗|\b(BR|BRA|Brazil)\b'),
    dict(name='Argentina',   icon='Argentina',      filt=r'🇦🇷|阿根廷|布宜诺斯艾利斯|\b(AR|ARG|Argentina)\b'),
    dict(name='Mexico',      icon='Mexico',         filt=r'🇲🇽|墨西哥|墨西哥城|\b(MX|MEX|Mexico)\b'),
    # —— 大洋洲 ——
    dict(name='Australia',   icon='Australia',      filt=r'🇦🇺|澳大利亚|澳洲|悉尼|墨尔本|\b(AU|AUS|Australia|Sydney|Melbourne)\b'),
    # —— 非洲 ——
    dict(name='South Africa', icon='SouthAfrica',   filt=r'🇿🇦|南非|约翰内斯堡|开普敦|\b(ZA|ZAF|Johannesburg)\b'),
    # —— 亚洲（其他）——
    dict(name='Malaysia',    icon='Malaysia',       filt=r'🇲🇾|马来西亚|马来|吉隆坡|\b(MY|MYS|Malaysia)\b'),
    dict(name='Thailand',    icon='Thailand',       filt=r'🇹🇭|泰国|曼谷|\b(TH|THA|Thailand|Bangkok)\b'),
    dict(name='Vietnam',     icon='Vietnam',        filt=r'🇻🇳|越南|胡志明|河内|\b(VN|VNM|Vietnam)\b'),
    dict(name='Philippines', icon='Philippines',    filt=r'🇵🇭|菲律宾|马尼拉|\b(PH|PHL|Philippines|Manila)\b'),
    dict(name='India',       icon='India',          filt=r'🇮🇳|印度(?!尼)|孟买|班加罗尔|\b(IN|IND|India|Mumbai)\b'),
    dict(name='Indonesia',   icon='Indonesia',      filt=r'🇮🇩|印尼|印度尼西亚|雅加达|\b(ID|IDN|Indonesia|Jakarta)\b'),
    dict(name='UAE',         icon='UnitedArabEmirates', filt=r'🇦🇪|阿联酋|迪拜|阿布扎比|\b(AE|ARE|Dubai|Emirates)\b'),
]


def q(name):
    """组名含空格时加引号，供 select 列表 / include 引用。"""
    return f'"{name}"' if ' ' in name else name


def group_line(c):
    return (f'{q(c["name"])} = url-test, update-interval=0, '
            f'policy-regex-filter={c["filt"]}, '
            f'no-alert=0, hidden=0, include-all-proxies=0, '
            f'include-other-group=AllServer, '
            f'icon-url={ICON}/{c["icon"]}.png, {TEST}')


def main():
    with open(SRC, encoding='utf-8') as fh:
        lines = fh.read().split('\n')

    # 1) 在 Korea 组之后插入所有新国家组
    idx = next(i for i, l in enumerate(lines) if l.startswith('Korea ='))
    new_groups = []
    for c in COUNTRIES:
        new_groups.append('')
        new_groups.append(group_line(c))
    lines = lines[:idx + 1] + new_groups + lines[idx + 1:]

    # 2) 更新 Other 组：把新国家关键词加进负向前瞻排除列表
    #    （否则新国家节点会同时落进 Other 组）
    extra_kw = '|'.join(c['filt'] for c in COUNTRIES)
    for i, l in enumerate(lines):
        if l.startswith('Other ='):
            lines[i] = l.replace('|Remain|Expired|',
                                 f'|{extra_kw}|Remain|Expired|')
            break

    # 3) Automatic 与 Proxy 两个 select 组追加新国家
    extra_names = ', '.join(q(c['name']) for c in COUNTRIES)
    for i, l in enumerate(lines):
        if l.startswith('Automatic ='):
            lines[i] = l.replace(', url=http://cp.cloudflare.com',
                                 f', {extra_names}, url=http://cp.cloudflare.com')
        elif l.startswith('Proxy ='):
            lines[i] = l.replace(', no-alert=0',
                                 f', {extra_names}, no-alert=0', 1)

    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines))

    print(f'已生成：{OUT}')
    print(f'新增地区组 {len(COUNTRIES)} 个：' +
          '、'.join(c['name'] for c in COUNTRIES))


if __name__ == '__main__':
    main()
