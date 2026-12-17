"""index.html を作り直す: リポジトリ直下で `python src/build.py`

制作物を足すときは src/works.json に1件追加して実行する（新しい種類なら template.html の COLORS にも色を足す）。
フォントはページで使う文字だけを Google Fonts から取り、index.html に埋め込む。
index.html は生成物なので直接編集しない。
"""
import base64, html, io, json, re, urllib.parse, urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'}


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA)).read()


def font_css(families, text):
    chars = sorted(c for c in set(text) | set(map(chr, range(32, 127))) if c >= ' ')
    css = ''
    for family in families:
        for i in range(0, len(chars), 380):  # URL の長さ制限に収める
            part = chars[i:i + 380]
            c = fetch('https://fonts.googleapis.com/css2?family=' + family + '&display=swap&text='
                      + urllib.parse.quote(''.join(part), safe='')).decode()
            c = re.sub(r'url\((https://[^)]+)\)', lambda m: 'url(data:font/woff2;base64,'
                       + base64.b64encode(fetch(m.group(1))).decode() + ')', c)
            c = re.sub(r'\s*unicode-range:[^;]+;', '', c)
            css += c.replace('}', 'unicode-range:' + ','.join('U+%X' % ord(x) for x in part) + '}')
    return css


works = json.load(io.open('src/works.json', encoding='utf-8'))
page = io.open('src/template.html', encoding='utf-8').read()
data = json.dumps(works, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
plain = ''.join(f'<li><a href="{w["url"]}">{html.escape(w["name"])}</a> {html.escape(w["lead"])}</li>' for w in works)
page = page.replace('/*WORKS*/', data).replace('<!--PLAIN-->', plain)
families = re.search(r'<!--fonts (.*?)-->', page).group(1).split()
page = re.sub(r'<!--fonts .*?-->', lambda m: '<style>' + font_css(families, page) + '</style>', page)
io.open('index.html', 'w', encoding='utf-8', newline='\n').write(page)
print(len(works), '件', len(page) // 1024, 'KB')
