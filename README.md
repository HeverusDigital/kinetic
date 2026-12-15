# KINETIC — loja DTC de tênis de corrida

Página de vendas única (HTML/CSS/JS sem build), com catálogo de 4 modelos, sacola com persistência local,
checkout que monta a mensagem no WhatsApp e um bloco completo de SEO técnico.

## Como usar

Abra `index.html` no navegador. Tudo funciona sem servidor; para publicar, suba a pasta inteira.

Para editar a loja, mexa só no bloco `CONFIG` (topo do `<script>`) e no array `PRODUTOS`:

```js
const CONFIG = { whatsapp: "551140028922", freteGratis: 299, cupomPix: 0.05, prazoDrop: null };
```

- `whatsapp`: número que recebe o pedido (só dígitos, com DDI 55).
- `freteGratis`: valor mínimo para a barra de frete.
- `prazoDrop`: data ISO do fim do drop; `null` usa o próximo domingo 23h59.

Cada produto: `id`, `nome`, `cat`, `preco`, `antigo`, `img`, `alt`, `tag`, `off`, `nota`, `avaliacoes`, `estoque`, `tamanhos[]`, `fora[]` (numerações esgotadas).

## SEO — o que já está aplicado

**No `<head>`**
- `title` com palavra-chave + marca + oferta (60 caracteres), `meta description` com preço e condições.
- `canonical`, `robots` com `max-image-preview:large` e `max-snippet:-1`.
- Open Graph completo (título, descrição, imagem 1200×630, alt) e Twitter Card `summary_large_image`.
- `theme-color`, favicon SVG inline, `preconnect` para as fontes e `preload` da imagem do herói.

**Dados estruturados (JSON-LD, `@graph`)**
- `Organization` e `WebSite` com `SearchAction` (voz de marca e sitelinks).
- `BreadcrumbList` (trilha na SERP).
- `ItemList` com os 4 produtos.
- `Product` completo: `sku`, `brand`, `image[]`, `aggregateRating` (4,9 · 2.381), `review[]`, `Offer` com preço, moeda, `priceValidUntil`, `availability`, `shippingDetails` (frete 0) e `hasMerchantReturnPolicy` (30 dias, devolução grátis).
- `FAQPage` com as 6 perguntas visíveis — elegível a rich result.

**Conteúdo e semântica**
- Um único `h1`; `h2` por seção; `h3` nos cards e itens; `alt` descritivo em todas as imagens de conteúdo.
- FAQ em `<details>` (texto visível igual ao schema), tabela comparativa com `<th scope>`, `<article>` nas avaliações.
- Links internos por âncora com texto descritivo; `aria-label` nos botões de ícone; link "pular para os produtos".

**Performance**
- Arquivo único, sem bibliotecas; imagens com `width/height` (sem layout shift), `loading="lazy"` abaixo da dobra e `fetchpriority="high"` no herói.
- Fontes com `display=swap` e `preconnect`.

**Arquivos**
- `robots.txt` (libera buscadores e bots de IA; aponta o sitemap).
- `sitemap.xml` com `image:image`.
- `llms.txt` com resumo estruturado para mecanismos de resposta (ChatGPT, Perplexity, Gemini).
- `og-image.jpg` 1200×630 pronta para redes.

## Verificação

```bash
python3 testa_site.py
```

Abre no Chromium (desktop 1440 e mobile 390) e confere: 4 cards, 25 botões de tamanho, 3 avaliações, 6 FAQs,
contagem regressiva viva, bloqueio de "adicionar" sem tamanho, sacola (add, quantidade, dois itens, frete grátis),
URL do WhatsApp no checkout, abre/fecha FAQ, menu mobile, zero erros de JS, zero rolagem horizontal,
imagens carregando e o JSON-LD com os 6 tipos.

Contraste conferido: tinta/papel 17,3:1 · texto secundário 6,3:1 · tinta/limão 17,1:1 · papel/tinta 17,3:1 ·
tinta/rosa 5,7:1 · placeholder 5,6:1.

## Publicar

1. Suba a pasta num repositório (GitHub Pages serve `index.html` na raiz).
2. Troque `https://www.kinetic.com.br/` pelas URLs reais em `canonical`, `og:url`, `og:image`, `sitemap.xml`, `robots.txt` e no JSON-LD.
3. No Search Console, envie `sitemap.xml`.

## Imagens

Fotos do Pexels (uso livre). Os tênis das fotos são de marcas reais — troque por fotos do seu produto antes de vender.
