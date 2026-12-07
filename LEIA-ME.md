# Fábrica de Posts — @nutrimilenabatistela

Criada em 06/12/2026 pelo Claude do GTi, a pedido do Dr. Thiago, para o Claude da Milena usar e continuar.

## O que é

Uma linha de produção de posts em que **a Milena revisa tudo antes de postar**. Nada é publicado pela ferramenta.

1. O Claude escreve um lote em `lotes/lote-NN.json` (carrosséis, imagens e roteiros de Reels).
2. `python fabrica.py lotes/lote-NN.json` gera, em `saida/lote-NN/`:
   - as imagens 1080x1350 de cada slide, na identidade visual dela (marfim, laranja, rodela em traço, Fraunces e Nunito Sans);
   - `legenda.txt` e, nos Reels, `roteiro.txt`, em cada `post-NN/`;
   - `revisao.html`, a página em que ela lê, marca Aprovado, Ajustar ou Descartar e escreve o que quer mudar.
3. Ela toca em "Copiar meus ajustes para o Claude" e cola na conversa. O Claude corrige o JSON e roda de novo só os posts alterados: `python fabrica.py lotes/lote-NN.json --so 03,07`.
4. Aprovado, ela mesma posta (imagens da pasta do post e legenda copiada).

## Requisitos

Python 3 (só biblioteca padrão) e Edge ou Chrome instalados. Se o Python não estiver na máquina, o Claude pode instalar ou reescrever o gerador em Node: a lógica é só montar um HTML por slide e fotografar com o navegador em modo headless.

## Formato do lote

Veja `lotes/lote-01.json`. Campos de cada post: `id`, `formato` (`carrossel`, `estatico` ou `reel`), `pilar`, `titulo`, `sugestao_data`, `slides`, `legenda`, `hashtags`, `conferir` (o que ela precisa checar), `fontes`. Reel tem ainda `roteiro` (tempo, fala, tela), `duracao` e `gravacao`.

Tipos de slide: `capa` (olho, titulo, sub), `texto` (titulo, corpo), `lista` (titulo, itens, inicio), `mito` (rotulo Mito, Verdade ou Depende, frase, corpo), `frase` (texto), `cta` (titulo, corpo, botao).

No texto, `*trecho*` vira destaque laranja em itálico e `<strong>` vira negrito. Parágrafos se separam com linha em branco.

## Regras

Leia `REGRAS.md` antes de escrever qualquer lote.
