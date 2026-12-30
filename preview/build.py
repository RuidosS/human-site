import re,sys,os
W='/home/claude/human-site/wireframes/'; O='/home/claude/human-site/preview/p/'
CLEAN_CSS="""<style>
.tag,.note,.fb{display:none!important}
.blk{border-bottom:0!important}
a{cursor:pointer}.faqq{cursor:pointer}.faqq p{display:none}.faqq.on p{display:block}.faqq:hover{background:rgba(216,232,133,.18)}a.btn{text-decoration:none!important}.act-m{display:none}.burger{display:none}
@media(max-width:760px){
html,body{overflow-x:hidden}svg[style*="absolute"]{display:none!important}
[style*="72px"]{padding-left:20px!important;padding-right:20px!important}
.blk{padding:40px 20px!important}
[style*="grid-template-columns"],.g2,.g3,.g4,.cmp,.vc,.vb,.st,.sc,.r,.q,.og,.hr{grid-template-columns:minmax(0,1fr)!important;gap:16px!important}
.h,h1,h2,[style*="font-size:104px"],[style*="font-size:96px"],[style*="font-size:88px"],[style*="font-size:80px"],[style*="font-size:72px"],[style*="font-size:64px"],[style*="font-size:56px"]{font-size:clamp(30px,9.5vw,46px)!important;line-height:1.05!important}
[style*="font-size:44px"],[style*="font-size:40px"],[style*="font-size:36px"]{font-size:28px!important}
.p{font-size:16px!important}
.burger{display:inline-flex!important;align-items:center;justify-content:center;width:44px;height:44px;border:1px solid #1b1d1a;border-radius:8px;background:#fff;font-size:20px;margin-left:8px;cursor:pointer;color:#1b1d1a}
.hdr.hdr{flex-wrap:nowrap!important}.hdr>div:nth-child(3){flex-wrap:nowrap!important}
.hdr>div:nth-child(2){display:none!important}
.hdr.open{flex-wrap:wrap!important}
.hdr.open>div:nth-child(2){display:flex!important;flex-wrap:wrap!important;width:100%;order:3;gap:6px 22px!important;padding:8px 0 4px;white-space:normal!important}
.hdr>div:nth-child(3){margin-left:auto}

.m-hide{display:none!important}
.act-m{display:inline!important}.act-d{display:none!important}.hdr{height:auto!important;min-height:0!important;padding-top:12px!important;padding-bottom:12px!important;gap:10px!important}
.hdr>div:nth-child(2){order:3;width:100%;gap:18px!important;overflow-x:auto;white-space:nowrap;padding-bottom:4px}
[style*="position:absolute"]{position:static!important;width:auto!important;max-width:100%!important;transform:none!important}
[style*="width:"][style*="px"]:not(img):not(svg){max-width:100%!important}
img,svg{max-width:100%;height:auto}
.btn,.btnl{min-height:44px}
[style*="display:flex"]{flex-wrap:wrap}
table,.tbl{display:block;overflow-x:auto}
.cmp>div{padding:10px 12px}
.ph{min-height:140px}
}
</style>"""
JS="""<script>
addEventListener('click',function(e){var a=e.target.closest('a');if(!a)return;var g=a.getAttribute('data-go');var h=a.getAttribute('href')||'';if(g){e.preventDefault();parent.postMessage({go:g},'*')}else if(h.charAt(0)!=='#'){e.preventDefault()}});
function rep(){parent.postMessage({h:document.documentElement.scrollHeight},'*')}
new ResizeObserver(rep).observe(document.body);addEventListener('load',rep);document.addEventListener('DOMContentLoaded',function(){var h=document.querySelector('.hdr'),bt=document.querySelector('.burger');if(h&&bt)bt.addEventListener('click',function(){var o=h.classList.toggle('open');bt.setAttribute('aria-expanded',o);bt.textContent=o?'✕':'☰';setTimeout(rep,50)});{document.querySelectorAll('[style*="border-top:1px solid #1b1d1a"]').forEach(function(d){var p=d.querySelector(':scope>p');if(!p)return;d.classList.add('faqq');d.addEventListener('click',function(){d.classList.toggle('on');d.firstChild.nodeValue=d.firstChild.nodeValue.replace(/[−+]\\s*$/,d.classList.contains('on')?'− ':'+ ');rep()});if(d.firstChild&&d.firstChild.nodeValue)d.firstChild.nodeValue=d.firstChild.nodeValue.replace(/[−+]\\s*$/,'+ ')});if(innerWidth<761){var m=document.querySelectorAll('.blk');m.forEach(function(x){if(/Do clique à rotina/.test(x.textContent)&&x.textContent.length<4000)x.classList.add('m-hide')})}}});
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
