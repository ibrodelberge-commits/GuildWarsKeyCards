"""Builds ../keycard.html: template.html + products.json + the pictures, all in one self-contained file.

Run:  python source/build.py
"""
import base64
import json
import pathlib

SRC = pathlib.Path(__file__).resolve().parent
OUT = SRC.parent / 'keycard.html'


def data_uri(path, mime):
    return 'data:%s;base64,%s' % (mime, base64.b64encode(path.read_bytes()).decode())


def main():
    html = (SRC / 'template.html').read_text(encoding='utf-8')
    products = json.loads((SRC / 'products.json').read_text(encoding='utf-8'))

    art = ',\n'.join('"%s": "%s"' % (p['key'], data_uri(SRC / 'images' / (p['key'] + '.jpg'), 'image/jpeg'))
                     for p in products)
    parts = {
        '/*__PRODUCTS__*/[]': json.dumps(products, ensure_ascii=False).replace('</', '<\\/'),
        '__LOGO__': data_uri(SRC / 'logo' / 'Guild_Wars_Reforged_logo.png', 'image/png'),
        '__ART__': art,
    }
    for placeholder, value in parts.items():
        assert html.count(placeholder) == 1, placeholder
        html = html.replace(placeholder, value)

    OUT.write_text(html, encoding='utf-8', newline='\n')
    print('%s: %d cards, %.1f MB' % (OUT.name, len(products), OUT.stat().st_size / 1e6))


if __name__ == '__main__':
    main()
