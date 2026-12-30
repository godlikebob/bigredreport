# Big Red Racing no PS5

[English](README.md) · **Português**

Versão não oficial para PS5 do **[Big Red Report](https://github.com/BigRedReport/bigredreport)**, o port feito por fãs de
Big Red Racing (Big Red Software, 1995).

> **Todo o crédito pelo jogo é do projeto original, [BigRedReport/bigredreport](https://github.com/BigRedReport/bigredreport).**
> O remake, os gráficos, a física, as pistas, os veículos, os modos, o editor, o on-line e as músicas são trabalho do autor dele.
> Esta pasta só empacota aquele jogo para o PS5. Jogue as versões oficiais no
> [site do projeto](https://bigredreport.github.io/bigredreport/) e apoie-o por lá.
> Problemas desta versão de PS5 não são do projeto original: não os relate lá.

> **Sem garantia, sem suporte e sem promessa de atualização.** Este fork é compartilhado como está. Ele pode parar de funcionar com uma
> versão nova do jogo, do motor ou do firmware, e ninguém se compromete a corrigir, atualizar ou responder dúvidas. Use por sua conta e risco.

## Testado em

| | |
| --- | --- |
| Console | PS5 Slim, modelo CFI-2114 |
| Firmware | 13.60, desbloqueado |
| Jogo | Big Red Report 1.8.10 |
| Motor | Parallax Browser 0.7.0 |

Nenhum outro modelo ou firmware foi testado.

## Créditos

| | |
| --- | --- |
| **O jogo** | [Big Red Report](https://github.com/BigRedReport/bigredreport), de BigRedReport |
| **O jogo original (1995)** | Big Red Software (desenvolvedora) e Domark (editora) |
| **O motor no PS5** | [Parallax Browser](https://github.com/rikleigh/parallax-browser), de Rik Leigh, GPL-3.0: um WebKit com JIT e WebGL2 na GPU do console. Os créditos dos componentes estão no repositório dele |
| **Jogo de 1995 em DOS** | js-dos / DOSBox, como incluídos pelo Big Red Report |
| **Esta pasta** | empacotamento para PS5, ajustes de controle e português do Brasil, por [godlikebob](https://github.com/godlikebob), escrito com o Claude Code |

## O que esta pasta acrescenta

Não é uma recompilação. O jogo é JavaScript + WebGL2, então o título de PS5 é o jogo dentro de um WebKit, como o Electron faz
no PC. **Nenhum arquivo do jogo do projeto original foi alterado neste repositório:** `tools/build.py` altera uma cópia e para se uma
versão nova do jogo tiver mudado alguma linha esperada.

- `src/ps5.js`: o lado PS5 de `window.BRR_NATIVE` (arquivos, ajustes iniciais, log).
- `tools/build.py`: monta o título com o Parallax e o jogo.
- `tools/ps5ify.py`: botões do DualSense, listas que abrem com ✕, sem opções de tela, qualidade e teclado.
- `tools/art.py`: ícone e capa com o nome Big Red Racing (o logo é lido do seu disco).
- `tools/add_game.py`: prepara a sua cópia do jogo de 1995.
- `tools/deploy.py`: copia tudo para o console por FTP.
- `tools/serve.py`: abre o título montado no navegador do PC, em `http://localhost:8099/game/BigRedRacing.html`, para conferir textos e menus.
- `lang/pt-BR.json`: português do Brasil no lugar do de Portugal.
- `agents/testador-ps5.md`: agente do Claude Code que testa o título no console.

## O que foi removido ou alterado do projeto original

Tudo isto acontece na cópia que vai para o console. Neste repositório, `juego/` é o original, intacto; os únicos arquivos originais
editados são `README.md` e `README.pt.md`, com um aviso no topo.

**Removido ou escondido no PS5**

- Opções de tela e qualidade: resolução, limite de FPS, tela cheia, detalhe, sombras e similares.
- Opções de teclado, volante e botões de toque, posição do HUD em telas largas e "pausar ao trocar de janela".
- O que depende de escolher arquivos: mods, músicas próprias, importação de circuitos e repetições.
- O botão Sair (use o botão PS) e o link do quadro de novidades.
- No jogo de 1995: os botões na tela e o aviso sobre a imagem do CD.
- O português de Portugal, substituído pelo do Brasil.
- Não são copiados para o console: o servidor dedicado, o service worker, o manifesto de web app e o `LEEME.txt`.

**Alterado**

- Nome, ícone e capa: "Big Red Racing" no lugar de "Big Red Report".
- Nomes dos botões do DualSense (✕ ○ □ △, L1, R1, L2, R2, Touchpad, Options) em todos os idiomas.
- As listas abrem com ✕ em uma janela própria; a pausa sempre começa no primeiro botão; ○ sai do editor de mapas; o botão que está sendo configurado não aciona mais o menu.
- Imagem fixa: 1080p com resolução automática, limite de 60 fps e detalhe automático. A GPU do PS5 é tratada como boa, e cada corrida recomeça na resolução cheia.
- As voltas escolhidas no Grand Prix e no Kanjo Loop não passam mais para os outros modos.
- O chat do menu fica nas últimas mensagens e rola com o analógico direito. A dica de clicar com o botão direito nas suas mensagens saiu: editá-las exige mouse.
- Jogo de 1995: ajuda para o controle, e segurar Options volta ao jogo moderno.
- Alguns nomes de equipe, "Você" e nomes de rota que não eram traduzidos.

Física, pistas, veículos e modos de jogo não foram alterados. A parte on-line (chat, placares, desafio semanal, partidas) também não: ela
continua usando os serviços do projeto original, então use com consideração.

**Alterado no motor** (Parallax Browser, no título que você monta): abre direto no jogo, usa ID e pasta de dados próprios, pode ler arquivos
locais, mantém o controle sempre com a página e não procura atualizações.

## O que não está aqui

- **Nenhum dado do jogo de 1995:** é preciso ter a sua cópia original. (O único texto dele aqui são os nomes e as descrições curtas das pistas, como chaves da tradução.)
- **Nenhum binário do motor nem título pronto:** baixe o Parallax Browser com o autor dele.

A montagem, os limites conhecidos e as observações sobre direitos estão no [README em inglês](README.md#build). Para começar em
português, use `BRR_LANG=pt` ao rodar `tools/build.py`.

Como o original, este é um projeto de fãs, gratuito e sem ligação com Big Red Software, Domark, os atuais detentores dos direitos
ou a Sony.
