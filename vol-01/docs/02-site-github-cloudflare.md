# Site, GitHub, Cloudflare e domínio — resumo

Fonte: [transcrição 02](transcricoes/02-site-github-cloudflare-dominio-isbn.md).

## Infraestrutura (estado ao fim da conversa)

| Item | Valor |
|---|---|
| Repositório do site | `github.com/leconciergedubrasil-tech/yeld-site` |
| Hospedagem | Cloudflare Pages, projeto `yeld-financenoir` → `yeld-financenoir.pages.dev` |
| Deploy | Automático a cada `git push` na `main` |
| Domínio comprado | `yeldsvh.com.br` (DNS ainda propagando no Cloudflare ao fim da conversa) |
| Arquivos principais | `index.html`, `vol01.html` (leitor), `pages/` (páginas da HQ), `hero.mp4`, `robots.txt`, `sitemap.xml`, `googleccf22d84070c4272.html` (verificação Google) |

## O que aconteceu (ordem)

1. Auditoria de SEO/performance/acessibilidade dos HTMLs e criação da estrutura de pasta `yeld-site/`.
2. Script PowerShell para organizar, corrigir e subir; problemas com `gh` (GitHub CLI) não instalado e terminal fechando.
3. Repositório criado no GitHub.
4. Conflito de nome no Cloudflare: o subdomínio `.pages.dev` apontou para outro site (LSS). Resolvido recriando o projeto como `yeld-financenoir`.
5. `index.html` errado no GitHub (era do LSS) → corrigido; regra adotada: antes de qualquer push, conferir o `<title>` com `Select-String -Path "index.html" -Pattern "<title>"`.
6. Cache "fantasma" do Cloudflare Pages diagnosticado ao testar em aparelhos diferentes.
7. Compra do domínio `.com.br`; cadastro de ISBN (ver [resumo do ISBN](01-registro-isbn-cbl.md)).

## Pendências

- Conectar `yeldsvh.com.br` (e `www`) em *Custom domains* do projeto no Cloudflare Pages.
- Atualizar `canonical` e `og:url` nos HTMLs para o domínio final.
- Cadastrar o site no Google Search Console.
- Adicionar `og:image` (1200×630) e substituir os links `href="#"` de redes sociais por URLs reais (itens da auditoria).
- Testar o leitor no celular (swipe, áudio só ao tocar ▶, botão "Read Vol. 01", volta ao arquivo na última página).

## Ressalvas sobre a auditoria da IA

- O item "arquivo de verificação do Google com conteúdo errado" **está incorreto**: o formato padrão do Google é `google-site-verification: <nome-do-arquivo>.html`. Não edite o arquivo; baixe-o de novo do Search Console se precisar.
- A contagem de páginas da HQ no site varia na conversa (28 e depois 38). Confira a pasta `pages/` do repositório.
- A parte final da conversa traz uma análise de retorno financeiro do projeto; é opinião da IA e não está resumida aqui.
