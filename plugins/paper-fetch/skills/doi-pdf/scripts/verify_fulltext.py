"""Conservative PDF triage. NEEDS_REVIEW is never an import authorization."""
import re, subprocess, unicodedata
from html import unescape
def compact(s):
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFKD',unescape(s).casefold()))
def assess(path,doi,title,pages=''):
    def text(*args):
        return subprocess.check_output(['pdftotext',*args,str(path),'-'],stderr=subprocess.DEVNULL,text=True,timeout=90)
    info=subprocess.check_output(['pdfinfo',str(path)],stderr=subprocess.DEVNULL,text=True,timeout=30)
    n=int(re.search(r'^Pages:\s*(\d+)',info,re.M)[1])
    first=text('-f','1','-l','1')
    end=text('-f',str(max(1,n-1)),'-l',str(n))
    front=compact(first)
    if n==1: return False,'仅 1 页：需人工核实是否为完整单页文章'
    if re.search(r'^\s*(?:supporting information|supplementary (?:material|information))\b',first,re.I):
        return False,'疑似补充材料'
    match=re.fullmatch(r'\s*(\d+)\s*[-–—]\s*(\d+)\s*',pages or '')
    if match and int(match[2])>=int(match[1]) and n<int(match[2])-int(match[1])+1:
        return False,f'{n} 页，少于题录页码范围 {pages}'
    titlehit=len(compact(title))>=12 and compact(title) in compact(first+info)
    doihit=bool(doi and doi.casefold() in re.sub(r'\s+', '',first).casefold())
    if not (titlehit or doihit):return False,'首页 DOI 与题名均未匹配'
    terminal=bool(re.search(r'\b(?:references|bibliography)\b|\[\s*\d{1,3}\s*\]|(?:\bdoi\.org/10\.|\b10\.\d{4,9}/).{1,100}',end,re.I))
    terminal=terminal or bool(re.search(r'\b'+str(n)+r'\s*(?:of|/)\s*'+str(n)+r'\b',end,re.I))
    if not terminal:return False,f'{n} 页，缺少文末证据，需人工核验'
    return True,f'{n} 页；首页身份匹配，末页有文献或结束页码'
