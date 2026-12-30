# human. — regras do projeto (ler ANTES de construir qualquer coisa)

## Fonte de verdade
- Os wireframes aprovados estão em `wireframes/` (Main = Home, TesteSexual, Testes, Quiz, Relatorio, Conta, AtivarKit, Funciona, QuemSomos, Legal, Loja, Paginas, Fluxos, Operacao).
- Toda a página construída parte do wireframe correspondente: mesma estrutura, tipografia, copy e ordem. Nunca desenhar de memória nem inventar um layout.
- Só se remove o que é de wireframe: caixas tracejadas, etiquetas `.tag`, notas amarelas `.note`. Tokens: paper #f4f1ea, sand #ebe6da, card #fbfaf6, ink #1b1d1a, line #cfcbc0, lime #d8e885, red #b84532; DM Sans 700, Barlow Condensed 800 nos números.
- Antes de mostrar ao Rui: captura de ecrã lado a lado (wireframe vs construído). Se não bater, não mostrar.

## Decisões do Rui
- Lançamento com 3 testes: Hormonal (5 marcadores), Energia (7), Coração (5). Saúde sexual: NÃO por agora.
- Informação de saúde, nunca diagnóstico. Sem revisão médica; o laboratório assina o relatório. Não mostrar ERS nem responsável clínico.
- Laboratório parceiro: Labocentro. Sem entrega na Madeira e Açores.
- Logins (Supabase) desde o dia 1. Ativação do kit: nome, apelido, idade, sexo, código do kit, teste. Estado "laboratório fechado" com data de regresso editável.
- Checkout: Stripe (cartão, MB WAY, Multibanco, PayPal). Renovação automática só com cartão/PayPal.
- NIPC, email, firma: deixar em branco/xxx por agora. Horário: segunda a sexta.
- Língua do site: português de Portugal.

## Regras de trabalho
- Nada vai online (público) sem autorização explícita do Rui. Primeiro versão privada para ele rever.
- Não alterar nada que o Rui não tenha aceitado. Plano curto, confirmação, um passo pequeno de cada vez.
- Nunca pedir nem escrever chaves/segredos. O Rui cola-os no Vercel.
- Responder em PT-PT: decisão, porquê, próximos 1–3 passos. Direto, sem rodeios.
- Testar antes de dizer que funciona: build, fluxos, regras de acesso da base de dados.

## Infra
- Supabase projeto `human` (ref voswwvjfkovgmvjaemdd, Frankfurt, plano grátis). RLS em todas as tabelas.
- GitHub RuidosS/human-site (privado). Vercel: ainda por ligar.
