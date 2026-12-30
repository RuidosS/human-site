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

def blk_with(soup,pat):
    for b in soup.select('.blk'):
        h=b.find(['h1','h2'])
        if h and re.search(pat,h.get_text(' ',strip=True)): return b
def home(html):
    soup=BeautifulSoup(html,'html.parser')
    # secções repetidas noutras páginas
    for pat in (r'Ok\. E agora',r'Somos a'):
        b=blk_with(soup,pat)
        if b: b.decompose()
    for c in soup.select('.card'):
        if 'A caminho' in c.get_text(): c.decompose()
    # confiança: sem ERS nem diretor técnico, texto curto
    b=blk_with(soup,r'Rigor|rigor')
    if b:
        for c in b.select('.card'):
            t=c.get_text()
            p=c.find('p')
            if 'Labocentro' in t and p: p.string='Laboratório parceiro. Analisa a tua amostra e assina o relatório.'
            if 'LAB in the BOX' in t and p: p.string='Dispositivo de colheita de referência. [confirmar parceria]'
            if 'assinados' in t and p: p.string='O relatório oficial vem assinado pelo laboratório.'
            if 'dados' in t and p: p.string='RGPD. Nunca vendidos, apagáveis a pedido.'
    # manifesto: destaque legível
    for sp in soup.find_all('span',style=re.compile('color:#1b1d1a;padding:0 .08em')):
        sp['style']=sp['style'].replace('color:#1b1d1a','color:#fff')
    for h in soup.find_all('h2',style=re.compile('font-size:112px')):
        h['style']=h['style'].replace('font-size:112px','font-size:88px')
    # comparação: sem mini-gráficos nem linha final
    b=blk_with(soup,r'ninguém')
    if b:
        for bb in b.find_all('b'):
            if bb.get_text().startswith(('Vês onde','Vês a tua')):
                for ch in list(bb.parent.find_all(['div','svg'],recursive=False)): ch.decompose()
    # FAQ: 6 perguntas, respostas curtas
    b=blk_with(soup,r'Boas perguntas')
    if b:
        keep=('Como funciona','Preciso de receita','Que teste','Quando e como','Isto substitui','O que fazem')
        for it in b.find_all('div',style=re.compile('border-top:1px solid #1b1d1a')):
            q=it.get_text(' ',strip=True)
            if not q.startswith(keep): it.decompose(); continue
            it['class']=['faqq']
            p=it.find('p')
            if q.startswith('Como funciona') and p: p.string='Escolhes o teste pelo que sentes e vês o preço antes de pagar. Recebes o kit, recolhes uma gota do dedo em casa e devolves com etiqueta pré-paga. Em [X] dias tens o relatório em português simples, na tua conta.'
        n=b.find('div',class_='note')
        if n: n.decompose()
    st='<style>@media(min-width:761px){h1.h{letter-spacing:-.07em!important;line-height:.95!important}.blk{padding-top:72px!important;padding-bottom:72px!important}}</style>'
    return st+str(soup)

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
    B.build(n,extra=(lambda s:home(launch(sexual(s)))+MSG) if n=='Main' else (lambda s:launch(sexual(s)).replace('Registo ERS n.º [a confirmar] · diretor técnico [a confirmar].','').replace('[licença ERS do laboratório, se confirmada]','[a confirmar com o laboratório]')+MSG))
    # link colour: herdar
    p=B.O+n+'.html'; h=open(p).read().replace('</style></head>','a{color:inherit}</style></head>',1); open(p,'w').write(h)
print('ok')
