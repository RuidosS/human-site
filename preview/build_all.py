import re,json
from bs4 import BeautifulSoup
import build as B
PAGES=['Main','Testes','Teste','TesteEnergia','TesteCoracao','Funciona','Relatorio','Quiz','QuemSomos','Contactos','Legal','Estados']
def sexual(html):
    soup=BeautifulSoup(html,'html.parser')
    # remover links para a página de saúde sexual e o cartão que os contém
    for a in soup.select('a[data-go="TesteSexual"]'):
        card=a.find_parent(class_='card') or a
        card.decompose()
    for t in soup.find_all(string=re.compile(r'Saúde sexual|SAÚDE SEXUAL|saúde sexual')):
        s=str(t)
        if re.search(r'· Saúde sexual',s): t.replace_with(s.replace(' · Saúde sexual',''))
    for t in soup.find_all(string=re.compile(r'^\s*Saúde sexual\s*$')):
        p=t.parent
        if p.name in ('span','div','a','button') and len(p.get_text(strip=True))<20: p.decompose()
    for t in soup.find_all(string=re.compile(r'0?4 TESTES|04 testes')): t.replace_with(str(t).replace('04','03'))
    for t in soup.find_all(string=re.compile(r'/ 04')): t.replace_with(str(t).replace('/ 04','/ 03'))
    for t in soup.find_all(string=re.compile(r'05\+ A caminho')):
        t.replace_with('04+ A caminho: saúde sexual, hormonal feminino, tiroide…')
    # grelhas de 4 cartões passam a 3
    for g in soup.find_all(style=re.compile(r'repeat\(4')):
        kids=[c for c in g.find_all(recursive=False)]
        if len(kids)==3: g['style']=re.sub(r'repeat\(4','repeat(3',g['style'])
    for g in soup.find_all(class_='g4'):
        kids=g.find_all(recursive=False)
        if len(kids)==3: g['style']=(g.get('style','')+';grid-template-columns:repeat(3,minmax(0,1fr))')
    return str(soup)
def hdr(html):
    soup=BeautifulSoup(html,'html.parser')
    for a in soup.find_all('a',class_='btn'):
        if a.get_text(strip=True) in ('Entrar na lista','Entrar'):
            a['id']='hdrbtn'; a['data-go']='entrar'; a.string='Entrar'; break
    return str(soup)
MSG="""<script>
addEventListener('message',function(e){var d=e.data||{};if(d.user!==undefined){var b=document.getElementById('hdrbtn');if(b){b.textContent=d.user?'A minha conta':'Entrar';b.setAttribute('data-go',d.user?'conta':'entrar')}}});
parent.postMessage({ready:1},'*');
</script>"""
for n in PAGES:
    B.build(n,extra=lambda s:hdr(sexual(s))+MSG)
    # link colour: herdar
    p=B.O+n+'.html'; h=open(p).read().replace('</style></head>','a{color:inherit}</style></head>',1); open(p,'w').write(h)
print('ok')
