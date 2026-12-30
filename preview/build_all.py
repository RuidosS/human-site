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
    for t in soup.find_all(string=re.compile(r'certezas sobre saúde sexual|Saúde sexual\b.*infeç')):
        p=t.find_parent(class_='opt')
        if p: p.decompose()
    # grelhas de 4 cartões passam a 3
    for g in soup.find_all(style=re.compile(r'repeat\(4')):
        kids=[c for c in g.find_all(recursive=False)]
        if len(kids)==3: g['style']=re.sub(r'repeat\(4','repeat(3',g['style'])
    for g in soup.find_all(class_='g4'):
        kids=g.find_all(recursive=False)
        if len(kids)==3: g['style']=(g.get('style','')+';grid-template-columns:repeat(3,minmax(0,1fr))')
    return str(soup)

HDR='<div style="display:flex;justify-content:space-between;align-items:center;padding:0 72px;height:72px;border-bottom:1px solid #cfcbc0;gap:24px;flex-wrap:wrap"><a data-go="Main" href="#" style="font-size:30px;font-weight:700;letter-spacing:-.09em;color:#1b1d1a;text-decoration:none">human<span style="color:#b84532">.</span></a><div style="display:flex;gap:30px;font-size:14px;font-weight:700"><a data-go="Testes" href="#" style="color:#1b1d1a;text-decoration:none">Os testes</a><a data-go="Funciona" href="#" style="color:#1b1d1a;text-decoration:none">Como funciona</a><a data-go="Relatorio" href="#" style="color:#1b1d1a;text-decoration:none">Relatório</a><a data-go="QuemSomos" href="#" style="color:#1b1d1a;text-decoration:none">Quem somos</a></div><a class="btn" data-go="Testes" href="#">Encomendar</a></div>'
def launch(html):
    if PAGE[0] in ('Quiz','Relatorio'):
        html=fakehdr(html)
    soup=BeautifulSoup(html,'html.parser')
    for d in soup.find_all(style=re.compile('#8a7a1f')): d.decompose()
    for h in soup.find_all(['h2','h1'],string=re.compile(r'primeira vaga')):
        el=h
        while el.parent is not None and el.parent.name not in ('body','[document]') and len([c for c in el.parent.find_all(recursive=False)])<4: el=el.parent
        el.decompose()
    for d in soup.find_all(id='lista'): d.decompose()
    # 1. bandas de lista de espera
    for h in soup.find_all(['h2','h1'],string=re.compile(r'Sê dos primeiros')):
        el=h
        while el.parent is not None and el.parent.name not in ('body','[document]') and len([c for c in el.parent.find_all(recursive=False)])<4: el=el.parent
        el.decompose()
    # 2. caixa de "fase 1"
    for t in soup.find_all(string=re.compile(r'FASE 1')):
        c=t.find_parent(class_='card')
        if c: c.decompose()
    # 3. textos de modo lançamento
    for t in soup.find_all(string=re.compile(r'Entrar na lista de espera')): t.replace_with('Escolher o meu teste')
    for t in soup.find_all(string=re.compile(r'Entrar na lista')): t.replace_with(str(t).replace('Entrar na lista','Encomendar'))
    for t in soup.find_all(string=re.compile(r'Encomendar · fase 2')): t.replace_with('Encomendar')
    # 4. destinos: Encomendar -> checkout do teste do cartão; senão Os testes
    for a in soup.find_all('a'):
        txt=a.get_text(strip=True)
        if txt=='Encomendar':
            ctx=''
            c=a.find_parent(class_='card')
            if c: ctx=c.get_text(' ')
            page=PAGE[0]
            code={'Teste':'hormonal','TesteEnergia':'energia','TesteCoracao':'coracao'}.get(page)
            if not code:
                code='hormonal' if re.search(r'Hormonal|hormonal',ctx) else 'energia' if re.search(r'Energia|ENERGIA',ctx) else 'coracao' if re.search(r'Cora',ctx) else None
            a['data-go']=('comprar-'+code) if code else 'Testes'; a['href']='#'
        if txt=='Escolher o meu teste': a['data-go']='Testes'; a['href']='#'
    for a in soup.find_all('a',href='#lista'): a['data-go']='Testes'
    # 5. links de login: link "Entrar" antes do botão do cabeçalho
    for a in soup.find_all('a',class_='btn'):
        if a.get_text(strip=True)=='Encomendar' and a.find_previous(['h1','h2']) is None:
            a['id']='hdrbtn'; a['data-go']='Testes'
            l=soup.new_tag('a',id='hdrlogin',href='#'); l['data-go']='entrar'; l['style']='font-weight:700;font-size:14px;margin-right:18px;text-decoration:none'; l.string='Entrar'
            w=soup.new_tag('div',style='display:flex;align-items:center'); a.insert_before(w); w.append(l); w.append(a.extract()); break
    root=soup.find('div',style=re.compile('max-width:1280px'))
    if root:
        f=root.find('div',recursive=False)
        if f and 'display:flex' in (f.get('style') or '') and re.search(r'height:\d+px',f.get('style') or ''): f['class']=f.get('class',[])+['hdr']
    if not soup.find(id='hdrbtn'):
        a=soup.find('a',class_='btn')
        if a and a.find_previous(['h1','h2']) is None:
            a.string='Encomendar'; a['id']='hdrbtn'; a['data-go']='Testes'
            l=soup.new_tag('a',id='hdrlogin',href='#'); l['data-go']='entrar'; l['style']='font-weight:700;font-size:14px;margin-right:18px;text-decoration:none'; l.string='Entrar'
            w=soup.new_tag('div',style='display:flex;align-items:center'); a.insert_before(w); w.append(l); w.append(a.extract())
    addact(soup)
    w=soup.find(id='hdrlogin')
    if w and not soup.find(class_='burger'):
        bt=soup.new_tag('button',type='button'); bt['class']=['burger']; bt['aria-label']='Menu'; bt['aria-expanded']='false'; bt.string='☰'
        w.parent.append(bt)
    return str(soup)
PAGE=['']
def addact(soup):
    lg=soup.find(id='hdrlogin')
    if lg and not soup.find(class_='act-d'):
        d=soup.new_tag('a',href='#'); d['data-go']='AtivarKit'; d['class']=['act-d']; d['style']='font-weight:700;font-size:14px;margin-right:18px;text-decoration:none'; d.string='Ativar kit'
        lg.insert_before(d)
        nav=soup.find(class_='hdr')
        if nav:
            kids=nav.find_all(recursive=False)
            if len(kids)>1:
                m=soup.new_tag('a',href='#'); m['data-go']='AtivarKit'; m['class']=['act-m']; m['style']='color:#1b1d1a;text-decoration:none;font-weight:700'; m.string='Ativar kit'
                kids[1].insert(0,m)
def fakehdr(html):
    soup=BeautifulSoup(html,'html.parser')
    root=soup.find('div',style=re.compile('max-width:1280px'))
    for d in root.find_all('div',recursive=False)[:1]:
        if 'Navegação igual' in d.get_text(): d.decompose()
    root.insert(0,BeautifulSoup(HDR,'html.parser'))
    return str(soup)

def hdr(html):
    soup=BeautifulSoup(html,'html.parser')
    for a in soup.find_all('a',class_='btn'):
        if a.get_text(strip=True) in ('Entrar na lista','Entrar'):
            a['id']='hdrbtn'; a['data-go']='entrar'; a.string='Entrar'; break
    return str(soup)
MSG="""<script>
addEventListener('message',function(e){var d=e.data||{};if(d.user!==undefined){var l=document.getElementById('hdrlogin');if(l){l.textContent=d.user?'A minha conta':'Entrar';l.setAttribute('data-go',d.user?'conta':'entrar')}}});
parent.postMessage({ready:1},'*');
</script>"""
for n in PAGES:
    PAGE[0]=n
    B.build(n,extra=lambda s:launch(sexual(s))+MSG)
    # link colour: herdar
    p=B.O+n+'.html'; h=open(p).read().replace('</style></head>','a{color:inherit}</style></head>',1); open(p,'w').write(h)
print('ok')
