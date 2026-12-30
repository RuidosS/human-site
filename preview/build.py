import re,sys,os
W='/home/claude/human-site/wireframes/'; O='/home/claude/human-site/preview/p/'
CLEAN_CSS="""<style>
.tag,.note,.fb{display:none!important}
.blk{border-bottom:0!important}
a{cursor:pointer}
</style>"""
JS="""<script>
addEventListener('click',function(e){var a=e.target.closest('a');if(!a)return;var g=a.getAttribute('data-go');var h=a.getAttribute('href')||'';if(g){e.preventDefault();parent.postMessage({go:g},'*')}else if(h.charAt(0)!=='#'){e.preventDefault()}});
function rep(){parent.postMessage({h:document.documentElement.scrollHeight},'*')}
new ResizeObserver(rep).observe(document.body);addEventListener('load',rep);
</script>"""
def build(name,extra=lambda s:s):
    s=open(W+name+'.dc.html').read()
    helm=re.search(r'<helmet>([\s\S]*?)</helmet>',s); head=helm.group(1) if helm else ''
    body=re.search(r'<x-dc>([\s\S]*?)</x-dc>',s).group(1)
    body=re.sub(r'<helmet>[\s\S]*?</helmet>','',body)
    body=re.sub(r'<script[\s\S]*?</script>','',body)
    def fix(m):
        h=m.group(1)
        mm=re.match(r'([A-Za-z]+)\.dc\.html(#.*)?$',h)
        return f'href="{mm.group(1) if False else "#"}" data-go="{mm.group(1)}"' if mm else m.group(0)
    body=re.sub(r'href="([^"]*)"',fix,body)
    body=extra(body)
    html=f'<!DOCTYPE html><html lang="pt-PT"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{head}{CLEAN_CSS}</head><body>{body}{JS}</body></html>'
    open(O+name+'.html','w').write(html); return len(html)
if __name__=='__main__':
    for n in sys.argv[1:]: print(n,build(n))
