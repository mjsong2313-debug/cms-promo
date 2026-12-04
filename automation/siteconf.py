"""site_config.json 읽기 도우미. base = 현재 사이트 주소(도메인 등록 후 register_apply가 갱신)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def conf():
    return json.load(open(os.path.join(ROOT, 'site_config.json'), encoding='utf8'))
def base(paper): return conf()[paper]['base'].rstrip('/')
