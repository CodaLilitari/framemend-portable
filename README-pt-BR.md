# FrameMend Portable

> **v0.1.1 — somente migração de conta:** o repositório canônico é [CodaLilitari](https://github.com/CodaLilitari)/[framemend-portable](https://github.com/CodaLilitari/framemend-portable).
> Segundo o mantenedor, ambas as contas do GitHub estão restritas. Os links abaixo identificam os arquivos previstos; não comprovam publicação nem acesso público.
> Pacotes existentes não mudam de conta automaticamente. Extraia um ZIP verificado em uma pasta nova e preserve a instalação anterior; consulte a [migração manual](docs/account-migration.md). Um pacote fornecido localmente pode ser instalado sem acesso público ao GitHub, mas os downloads de componentes na primeira execução ainda precisam de conexão.
> O código de processamento e as dependências não mudam. As evidências de v0.1.0 e as capturas de RC.14 são históricas; não há alegação de novos testes de GPU.
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)

> **Aviso de modificação:** Este README foi modificado a partir de
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> pelo fork FrameMend Portable; consulte [CHANGELOG.md](CHANGELOG.md).

**Removedor de marca d'água da Sora para Windows — um fork portátil independente,
otimizado para GPUs NVIDIA GeForce RTX com aceleração CUDA e limpeza temporal ampliada.**

> **Identidade da versão estável v0.1.1:** a tag de lançamento é `windows-cuda-v0.1.1`, com
> `FrameMend-Portable-Windows-CUDA-v0.1.1.zip` e seu arquivo adjacente `.zip.sha256`
> como os únicos ativos binários públicos elegíveis.
> Quando estiverem disponíveis, baixe esses arquivos com o nome exato na
> [página Releases](https://github.com/CodaLilitari/framemend-portable/releases); não use
> os arquivos de código-fonte gerados automaticamente pelo GitHub como aplicativo portátil.
> Este documento não estabelece por si só que um ativo está atualmente disponível; verifique o
> registro de lançamento imutável e a soma de verificação na página Releases.
> A evidência limitada v0.1.0 é registrada nas
> [notas de lançamento](docs/release-notes/windows-cuda-v0.1.0.md); não estabelece garantias de hardware,
> estabilidade, compatibilidade ou qualidade visual universais.
> **Aviso técnico de licença:** O inventário de 20 componentes do v0.1.0 registra 9 entradas
> verificadas e 11 não verificadas, incluindo os pesos do detector, os pesos PCM e o achado
> ativo de código derivado de E2FGVI/FuseFormer. Isto não é aconselhamento jurídico e esta
> compilação não é apresentada como totalmente regularizada quanto às licenças. Confirmar um
> aviso apenas registra que ele foi analisado; não cria permissão, não corrige um problema de
> licença e não concede direitos adicionais.
>
[English](README.md) | [Русский](README-ru.md) | [Українська](README-uk.md) |
[Deutsch](README-de.md) | [Chahta Anumpa](README-cho.md) |
[简体中文](README-zh.md) | [繁體中文](README-zh-Hant.md) |
[日本語](README-ja.md) | [한국어](README-ko.md) |
[Español — Latinoamérica](README-es-419.md) |
**Português — Brasil** | [Français](README-fr.md) |
[ไทย](README-th.md) | [Tiếng Việt](README-vi.md)

**Documentação:** [Guia completo do usuário para Windows](docs/windows-user-guide.md) ·
[Início rápido visual para Windows](docs/windows-quick-start.md) · [Guia portátil detalhado de
um clique](one-click-portable.md) · [Referência da CLI](docs/cli-reference.md) · [Interfaces
de código-fonte, Python e Web](docs/developer-guide.md) · [Notas de lançamento do
v0.1.0](docs/release-notes/windows-cuda-v0.1.0.md)

> **Aviso de fork independente:** FrameMend Portable é um fork independente do
> [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner), criado por
> **linkedlist771** e
> distribuído sob Apache-2.0.
> Não é afiliado nem endossado por linkedlist771, OpenAI ou NVIDIA.
> A portabilidade para Windows deste fork, o perfil CUDA da série RTX 50, a fila de lotes,
> o fluxo de quatro mecanismos de limpeza, a limpeza temporal avançada com segurança por cena
> e trajetória, a
> limpeza opcional NVIDIA VFX e o processamento Video Super Resolution, o caminho
> NVENC, a recuperação interrompida do lote e o endurecimento da preservação da fonte foram
> desenvolvidos por **Andrei Pemberton**
> ([@andreipemberton](https://github.com/andreipemberton)) em colaboração com **Coda Lilitari**, um
> colaboradora de programação com IA.
> O repositório e as versões do fork FrameMend são mantidos e publicados por Andrei
> Pemberton.

FrameMend Portable detecta a marca d'água móvel da Sora com um modelo YOLO e reconstrói a
região detectada. Use-o apenas em vídeos que você possui ou tem autorização para modificar.

O histórico de desenvolvimento do fork está registrado em [CHANGELOG.md](CHANGELOG.md).

**Descrição do projeto:** FrameMend Portable é um removedor de marca d'água da Sora
independente e portátil para Windows, com processamento em lote de vários arquivos,
saídas limpas individuais, LaMa, E2FGVI-HQ, ProPainter, DiffuEraser experimental, perfis de
saída NVENC que preservam a fonte e mestres sem perdas, limpeza NVIDIA VFX opcional na mesma
resolução e ampliação opcional, ajustes CUDA para a série RTX 50, limpeza temporal ampliada,
recuperação manual de lotes interrompidos e catorze idiomas selecionáveis na interface Web.
O CUDA é necessário para todos os mecanismos temporais e para o processamento NVIDIA VFX;
a LaMa oferece uma alternativa por CPU mais lenta. Desenvolvido por Andrei Pemberton com a
colaboração da IA Coda Lilitari.

<table>
  <tr>
    <td width="50%">
      <h3 align="center">Watermark removed</h3>
      <video src="https://github.com/user-attachments/assets/8cdc075e-7d15-4d04-8fa2-53dd287e5f4c" width="100%"></video>
    </td>
    <td width="50%">
      <h3 align="center">Original</h3>
      <video src="https://github.com/user-attachments/assets/4f032fc7-97da-471b-9a54-9de2a434fa57" width="100%"></video>
    </td>
  </tr>
</table>

## O que este fork melhora

- Um inicializador autossuficiente para Windows, independente da localização
- Um layout portátil preparado para atualizações. O v0.1.1 é o limite atual de uma única
  instalação limpa manual em `C:\FM`: os pacotes imutáveis RC.12/RC.13 têm contratos
  incompatíveis para o analisador de lançamentos e a raiz do arquivo. Atualizações do
  esquema 2 posteriores ao v0.1.1 podem ser oferecidas ao iniciar a interface Web e
  só são aplicadas quando os metadados imutáveis da versão no GitHub, o resumo exato do ZIP,
  o inventário interno de arquivos gerenciados e o marcador final `launcher.dat` coincidem
- Um ambiente privado do CPython 3.13.15 e o FFmpeg mantidos dentro da pasta extraída
- PyTorch 2.13.0 e TorchVision 0.28.0 com CUDA 13.0 e suporte nativo à série RTX 50 (`sm_120`)
- Uma atualização coordenada de segurança para pip 26.2.1, Gradio 6.25.0, FastAPI 0.141.1,
  Starlette 1.6.0, Pillow 12.3.0 e Requests 2.34.2, além da correção de validação de caminhos
  de checkpoints fragmentados no Diffusers 0.40.0; são mantidos o Transformers 5.14.1
  testado e a compilação estável do FFmpeg `n8.1.2-34-g9b6c8969e0`
- O teste acotado do DiffuEraser descrito abaixo foi repetido com Diffusers 0.40.0: a sonda
  CUDA sintética de 22×264×264 passou em uma RTX 5070 Ti e preservou exatamente os pixels
  fora da máscara. Isso comprova apenas essa sonda limitada no ambiente final; não é uma
  validação representativa com vídeo real
- Seleção de vários vídeos pelo explorador, possibilidade de adicionar novas seleções e
  suporte a arrastar e soltar
- Um controle independente **Remover marcas d'água**, controles opcionais de Denoise e Deblur
  da NVIDIA na mesma resolução e ampliação opcional. É possível executar somente limpeza,
  somente ampliação ou qualquer sequência compatível sem remover marcas d'água; apenas lotes
  com todas as etapas desativadas são rejeitados
- Denoise e Deblur podem ser selecionados separadamente ou juntos. A sequência avançada
  executa Denoise → Deblur → Upscale e alerta sobre possível perda de textura, halos,
  artefatos de anel e processamento excessivo
- Uma CLI e uma API em lote para Python compatíveis, baseadas no mesmo serviço
  `framemend.pipeline` da interface Web, incluindo processamento, recuperação, diagnóstico,
  preparação de modelos, inspeção de licenças e cancelamento
- Catorze idiomas selecionáveis na interface Web; o inglês permanece como padrão
- Quatro mecanismos de limpeza: LaMa, E2FGVI-HQ, ProPainter opcional e DiffuEraser experimental
- Unblend, um mecanismo separado para os seus próprios clipes: ele calcula a imagem que
  está sob uma única marca medida e recusa qualquer outra marca
- Denoise e/ou Deblur opcionais do NVIDIA VFX na resolução de origem, seguidos em sequência
  pelo Video Super Resolution opcional, com uma única codificação final. Os mestres nativos
  `*_clean` são mantidos por padrão; uma opção avançada visível permite omiti-los somente
  depois que o resultado encadeado da NVIDIA for validado e uma nova validação forte confirmar
  que o arquivo `_clean` gerado permanece inalterado. Mestres substituídos ou editados pelo
  usuário são sempre mantidos
- Cortes bruscos de cena e saltos na trajetória da marca d'água dividem a inferência temporal,
  evitando misturar tomadas sem relação ou posições distintas da marca em uma mesma janela
  do modelo
- Cobertura de máscara Conservadora, Padrão ou Mais ampla, com suavização validada das caixas
  dentro de cada cena e recuperação limitada de lacunas
- Perfis de saída balanceado, H.264 de alta qualidade e mestre FFV1 sem perdas, com aceleração
  NVENC e troca automática para x264 quando necessário
- Passagem exata sem recodificação quando nenhuma marca d'água é detectada
- Cópia bit a bit de áudio compatível, com AAC de alta qualidade apenas como alternativa de
  compatibilidade
- Preservação da taxa de quadros, sinalização de cor, metadados do contêiner e capítulos
  quando o formato de saída editado permitir
- Um conjunto completo de dependências para Windows bloqueadas por hash, com verificação
  SHA-256 e instalação atômica de Python, pip, FFmpeg e dos três arquivos de modelo
- Arquivos do ambiente Microsoft C++ locais ao aplicativo, para que o PyTorch não dependa de
  um Visual C++ Redistributable pré-instalado
- Caches, modelos, arquivos temporários, logs e saídas locais, sem depender do AppData nem do
  cache do Torch de um desenvolvedor
- Recuperação da mesclagem de áudio que preserva um vídeo já limpo com sucesso
- Manifestos atômicos `batch_state.json` e um painel localizado e manual **Recuperar lote
  interrompido**, que revalida arquivos concluídos e repete apenas trabalhos pendentes ou
  interrompidos. O esquema 3 acrescenta resumos criptográficos fortes das fontes e mantém
  carregáveis os manifestos recuperáveis dos esquemas 1 e 2, sem descartar saídas concluídas.
  Uma verificação limitada do cache legado do Gradio consegue confirmar regravações apenas
  de data e hora sem enfraquecer a rejeição por caminho, tamanho ou conteúdo alterado
- A validação da recuperação e os erros limitados ficam visíveis; os controles e um bloqueio
  de execução única no servidor impedem solicitações duplicadas de retomada; a interface Web
  publica somente as saídas concluídas pela tentativa de retomada atual
- Vinculação local do Gradio a `127.0.0.1` por padrão

## Requisito de CUDA — leia primeiro

| Modo | Exigência | Notas |
|---|---|---|
| **LaMa (rápido)** | NVIDIA CUDA recomendado, não obrigatório | Tem uma alternativa por CPU muito mais lenta |
| **E2FGVI-HQ (qualidade temporal)** | **É necessária uma GPU NVIDIA com driver CUDA funcional** | Opção temporal estabelecida; o modelo é baixado sob demanda |
| **ProPainter (alta qualidade)** | **NVIDIA CUDA é necessário** | Pacote de modelos não comercial opcional de ~0,19 GiB |
| **DiffuEraser (experimental)** | **NVIDIA CUDA é necessário** | Adiciona ~8,86 GiB depois do ProPainter; extremamente lento; uma sonda CUDA sintética acotada de 22×264×264 passou em uma RTX 5070 Ti, mas não representa validação com vídeo real |
| **Unblend (sua própria marca medida)** | NVIDIA CUDA recomendado, não obrigatório | Precisa de um perfil privado da marca, que o FrameMend não inclui |
| **NVIDIA Denoise/Deblur e Video Super Resolution (opcional)** | **NVIDIA CUDA é necessário** | NVIDIA VFX 0.1.0.1 fixado; o primeiro uso exige aceitar os termos da NVIDIA e baixa cerca de 468 MiB |
| **Saída de alta qualidade** | Recomenda-se GPU e driver NVIDIA compatíveis | NVENC P7/CQ16; muda automaticamente para x264 se necessário |
| **Mestre sem perdas** | Codificador FFV1 por CPU incluído | MKV muito grande; destinado a arquivamento ou edição |

O bootstrap corrige o tempo de execução em **PyTorch 2.13.0+cu130** e TorchVision
0.28.0+cu130, com suporte nativo `sm_120`.
Os usuários **não** precisam instalar o kit de ferramentas CUDA, sistema Python, Git, FFmpeg
ou modificar o `PATH`. Eles precisam de um driver de visualização NVIDIA atual para os modos
CUDA.
Não instale os requisitos do projeto original de um backend opcional neste ambiente:
o DiffuEraser fixa uma compilação antiga do Torch que removeria o
caminho comprovado da série RTX 50.

O tempo de execução privado atualizado utiliza **CPython 3.13.15** e **pip 26.2.1**.
Gradio 6.25.0, FastAPI 0.141.1, Starlette 1.6.0, Pillow 12.3.0 e Requests 2.34.2
substituem a pilha Web e o ambiente anteriores.
Durante uma reconstrução verificada em tempo de execução, o lançador preserva uma semente de
hash de upload-cache já existente em Gradio, para que a recuperação interrompida possa
continuar a autenticar uploads em cache compatíveis; não enfraquece a validação do
conteúdo-fonte.

## Uso portátil no Windows com um clique

### Requisitos

- Windows 10 22H2 ou Windows 11 de 64 bits
- Acesso à Internet no primeiro lançamento
- Uma pasta extraída que pode ser escrita
- Um driver NVIDIA atual para E2FGVI-HQ (e para processamento rápido da LaMa/NVENC)

### Primeiros passos

1. Verifique o v0.1.1 na página Releases e baixe o pacote inicial
   `FrameMend-Portable-Windows-CUDA-v0.1.1.zip`
   e seu adjacente
   `.zip.sha256`.
   Esses nomes de arquivo não provam por si só a disponibilidade; confirme o registro de
   lançamento imutável e a soma de verificação antes de usar os arquivos.
2. Extraia o ZIP completo para que o aplicativo fique em **`C:\FM`**.
3. Clique duas vezes em **`C:\FM\run.bat`**.
4. Deixe a janela do primeiro lançamento aberta enquanto o tempo de execução privado está
   preparado.
5. O aplicativo abre no seu navegador; selecione um vídeo ou um lote inteiro na mesma fila.

O ZIP contém uma pasta curta de nível superior chamada `FM`. Não execute o aplicativo do
interior do ZIP.
`C:\FM`, junto com os nomes curtos de preparação e o tratamento seguro de colisões do
aplicativo, evita limites conhecidos de caminho em componentes de terceiros sem exigir a
ativação das rotas longas do Windows em todo o sistema.
Novas pastas automáticas em lotes usam `b_YYYYMMDD_HHMMSS_xxxxxx`, e caminhos gerados de
saída e upload respeitam um limite de 220 unidades UTF-16 do Windows sem renomear nem
modificar vídeos fonte.

O pequeno ZIP inicial omite intencionalmente o ambiente de vários gigabytes e os pesos do
modelo.
Na primeira inicialização, ele baixa artefatos verificados do **CPython 3.13.15** e do
**pip 26.2.1**, os wheels de **PyTorch 2.13.0+cu130** e TorchVision 0.28.0+cu130 bloqueados
por hash e a compilação fixada do FFmpeg `n8.1.2-34-g9b6c8969e0`.
Os pacotes do detector e do modelo de limpeza permanecem sob demanda, são verificados pelo
tamanho exato e SHA-256, e permanecem dentro da pasta portátil. NVIDIA VFX também é omitido.
Depois da aceitação explícita dos termos separados da NVIDIA, selecionar o pós-processamento
baixa e verifica o wheel oficial `nvidia-vfx` 0.1.0.1 (cerca de **468 MiB** baixados e
**793 MiB** instalados) dentro de `user_data`.
O ZIP público reduzido não redistribui o wheel, as DLLs nem os modelos da NVIDIA.
Após o download único, a pasta pode ser movida para outro local ou unidade sem instalar
software em todo o sistema.

Todos os arquivos mutáveis permanecem em:

```text
models/       verified model files
user_data/    outputs, caches, logs, temporary files, and Gradio uploads
python/       private Python and CUDA runtime
ffmpeg/       private FFmpeg and ffprobe
```

### Avisos de atualização da versão portátil

Historicamente, o RC.12 foi o primeiro pacote compatível com o atualizador, por isso o RC.11
e versões anteriores não conseguiam descobri-lo por conta própria. Essa transição exigia uma
instalação manual do RC.12. Isso é contexto histórico, não a instrução de instalação atual.
O aviso de atualização usa **Não** como resposta padrão: nenhum ZIP de atualização é baixado
e nenhum arquivo de aplicativo gerenciado é alterado sem a concordância explícita do usuário.

v0.1.1 é o limite atual de uma única instalação limpa manual.
O verificador RC.12/RC.13 não pôde enumerar corretamente uma resposta do GitHub contendo
várias versões, e esses pacotes esperavam uma pasta com versão dentro de cada ZIP de
atualização.
Instale v0.1.1 manualmente no `C:\FM`; v0.1.1 mantém o analisador de lançamento corrigido e a
raiz de arquivo curta permanente usada por atualizações automáticas posteriores.
Não a extraia sobre uma instalação em execução. Mantenha a pasta antiga até que a nova
instalação tenha iniciado com sucesso.
Copie apenas as saídas concluídas ou as configurações próprias de que você precisa
explicitamente e deixe que os pacotes de modelos sejam revalidados ou reinstalados.
Não combine `python`, `ffmpeg`, transações do atualizador, arquivos temporários ou de cache nem o
estado de recuperação pendente da instalação antiga.

Um computador offline, timeout, limite de API do GitHub, resposta malformada, versão mutável
ou verificação falhada nunca bloqueiam a inicialização normal; FrameMend registra um
diagnóstico local limitado e abre a versão instalada.
A CLI normal nunca solicita nem instala uma atualização implicitamente.

A aplicação automática é limitada a uma versão exata e imutável do GitHub do
`CodaLilitari/framemend-portable`.
O resumo criptográfico do ZIP selecionado deve corresponder aos metadados imutáveis do ativo no GitHub;
seu `UPDATE_MANIFEST.json` deve corresponder a cada arquivo de aplicação gerenciado, e
`launcher.dat` deve vincular esse manifesto exato.
O FrameMend prepara e valida o aplicativo antes de substituir arquivos gerenciados, preserva
cópias para reversão e instala `launcher.dat` por último como marcador de confirmação antes de reabrir o
aplicativo.

O atualizador nunca possui ou exclui `user_data/`, `models/`, `python/`, ou `ffmpeg/`.
Saídas, caches, logs, manifestos de recuperação, marcadores de termos aceitos, pacotes de
modelos baixados, componentes opcionais da NVIDIA e o ambiente privado permanecem no
lugar.
Se uma versão não pode ser provada imutável e consistente internamente, FrameMend pode
reportá-la, mas não irá aplicá-la automaticamente.

Depois que uma atualização aceita reabre o FrameMend, uma verificação de contrato feita
somente em PowerShell é executada antes do Python privado, do PyTorch ou do CUDA.
Ela compara o esquema do ambiente da versão e os requisitos exatos, além das identidades de
Python, pip, PyTorch, TorchVision, FFmpeg e dos componentes locais ao aplicativo.
Um tempo de execução correspondente é reutilizado.
Um ambiente obsoleto é reconstruído primeiro a partir das dependências bloqueadas por hash
da nova versão, enquanto a última pasta `python/` confirmada é movida para a
pasta de rollback `.fmold` fixa.
FrameMend mantém exatamente uma geração de tempo de execução prévio imediato; o nome fixo de
seis caracteres mantém determinista o limite verificado de caminho do Windows.
Se a configuração for interrompida após a promoção, mas antes do novo marcador de execução
ser confirmado, o próximo lançamento restaura a geração validada `.fmold`.
É assim que uma versão posterior pode atualizar o PyTorch sem agrupar ou sobrepor
diretamente o ambiente privado de vários gigabytes no ZIP de atualização reduzido.
As versões fixadas das dependências do pacote portátil são as autorizadas; versões
personalizadas são compatíveis por meio de instalações a partir do código-fonte em um
ambiente gerenciado separadamente, sem modificar o ambiente privado portátil.

### Diagnóstico de falhas

Depois que o bootstrap e a verificação prévia terminam, cada inicialização do servidor do aplicativo grava uma
pasta de execução local sob `user_data/logs/runs/<run-id>/`.
Contém `console.log` (cópia da saída do console), `gpu.csv` (telemetria periódica da GPU),
`faults.log` (diagnóstico de falhas de Python) e `activity.json` (marcadores de
fase de lote/modelo/vídeo).
`status.running.json` existe enquanto a execução está ativa e é normalmente substituída por
`status.completed.json` ou `status.failed.json` quando termina.

Esses arquivos permanecem locais e não são enviados. As pastas de execução permanecem até
que você as exclua; remova manualmente as que não forem mais necessárias.
Os logs podem conter nomes de arquivos de vídeo e caminhos completos do sistema de arquivos;
revise-os antes de compartilhar. Uma reinicialização forçada, redefinição do driver ou falha
do sistema pode deixar um `status.running.json` para trás.
Isso significa apenas que o aplicativo não registrou um encerramento normal, e não que tenha
causado a falha.

### Criar o iniciador público ou um arquivo FullOffline local para desenvolvimento

O script de compilação para mantenedores cria por padrão o pequeno inicializador da primeira execução:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

Somente para desenvolvimento local, o modo FullOffline explícito pode pré-montar o ambiente
principal, o FFmpeg e os três arquivos de modelo principais:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

O script produz um arquivo ZIP64, uma soma de verificação `.sha256`, um
`PORTABLE_BUILD.json` de esquema 6, um inventário exato de arquivos gerenciados
`UPDATE_MANIFEST.json` e o marcador de confirmação `launcher.dat` dentro de `dist/`.
Ele copia uma lista explícita de arquivos permitidos do aplicativo, em vez de empacotar o
ambiente existente do mantenedor. Compilações de lançamento recusam uma árvore de código suja.
`-AllowDirty` produz apenas um estágio inicial `-DEVELOPMENT-LOCAL-ONLY` desempacotado; ele
deliberadamente não produz ZIP, soma de verificação, manifesto de atualização nem `launcher.dat` e não deve
ser publicado.

**FullOffline é apenas uma ferramenta local para desenvolvedores.** Scripts de CI e de
lançamento não devem enviá-lo.
O limite de publicação pública previsto para o v0.1.1 é apenas o ZIP inicial reduzido e seu
arquivo SHA-256, até que sejam resolvidos o fornecimento do código correspondente do FFmpeg,
um SBOM do ambiente, os direitos de redistribuição das DLLs da Microsoft e cada entrada de
licença de modelo.

## Modos de limpeza

### LaMa — rápido

O LaMa processa recortes detectados da marca d'água em lotes na GPU. Em uma RTX 5070 Ti, o
perfil automático utiliza lotes de detecção FP16 YOLO de 16 e lotes seguros FP32 LaMa de 8.
LaMa pode executar na CPU, mas o processamento de vídeo será substancialmente mais lento.

### E2FGVI-HQ — Qualidade temporal

O E2FGVI-HQ processa quadros ordenados em clipes sobrepostos para usar o contexto temporal e
reduzir a oscilação entre quadros. O perfil padrão para a RTX 5070 Ti usa:

- Clipes de 24 quadros com sobreposição de 6 quadros
- Raio de vizinhança de 5 quadros e, no máximo, 3 quadros de referência
- Margem estável de recorte de 128 pixels
- Preenchimento de máscara do backend de 4 pixels, além da predefinição de cobertura escolhida
- Limite de 1,25 milhão de pixels para o recorte com preenchimento
- Inferência BF16 com uma pequena seção de convolução deformável em FP32

O projeto original E2FGVI-HQ e seu checkpoint são tratados sob **CC BY-NC 4.0** e
são para uso não comercial a menos que seja obtida permissão separada.
A adaptação ativa FrameMend também contém fonte derivada do FuseFormer cuja revisão
comparada não publica nenhuma licença.
O componente combinado E2FGVI-HQ é, portanto, `unverified` e requer o reconhecimento de
licença não resolvido, bem como a aceitação não comercial; o reconhecimento não é permissão.

Todos os modos temporais agora encerram suas janelas de referência nos cortes bruscos de cena
detectados e nos limites da trajetória da marca d'água.
Isso evita inserir tomadas sem relação ou uma marca d'água de outro canto na mesma janela de
inferência temporal, uma causa comum de rasgos e reconstruções fantasma.

### ProPainter — opcional de alta qualidade

O ProPainter usa propagação e inpainting de vídeo baseado em transformers para casos de
movimento e textura mais difíceis.
Seu pacote verificado sob demanda tem aproximadamente **0,19 GiB** e não está incluído no ZIP
inicial. Revise e aceite os termos não comerciais da Licença S-Lab 1.0 antes de instalá-lo:

```powershell
.\python\python.exe -m framemend.model_packs install propainter --accept-noncommercial
```

### DiffuEraser — experimental

O DiffuEraser acrescenta refinamento por difusão depois de um resultado prévio do ProPainter.
Seu próprio pacote verificado adiciona aproximadamente **8,86 GiB**; com a dependência do
ProPainter, o download opcional totaliza cerca de **9,05 GiB**.
O adaptador portátil usa o SDPA nativo do PyTorch, recortes acotados na resolução original e
descarga para a CPU por bloco, oferecendo um caminho viável em uma GPU de 16 GB, embora essa
descarga o torne extremamente lento.

```powershell
.\python\python.exe -m framemend.model_packs install diffueraser --accept-noncommercial
```

**Estado da validação:** manifestos de modelos, downloads retomáveis, isolamento de
dependências, importações de adaptadores, limites de clipe e integração da descarga para CPU têm cobertura
automatizada.
Com Diffusers 0.40.0, uma inferência CUDA sintética acotada passou em uma RTX 5070 Ti no
menor recorte aceito pelo backend acima de 256 pixels: 22 quadros em 264×264 com PCM de
dois passos.
A carga do modelo levou 24.643 segundos e a inferência levou 19.186 segundos.
Os pixels fora da máscara correspondiam exatamente; o pico de alocação/reservação de PyTorch
foi de **5.716.349.440/5.989.466.112 bytes**, e ambos os contadores voltaram a 33.554.432
bytes após o desmantelamento.
O uso total informado pelo driver foi de 5.093 MiB antes e 4.969 MiB depois da sonda.
Foi uma sonda sintética mínima; não é uma validação representativa da qualidade visual, da
duração nem da estabilidade com vídeo real.
DiffuEraser permanece experimental e extremamente lento; use E2FGVI-HQ ou ProPainter para
trabalho confiável.

### Unblend — recuperação precisa sob a sua própria marca

O Unblend não repinta a área marcada. Ele subtrai a marca translúcida, repara o que o
codificador de vídeo alterou nas bordas dela e nunca altera pixels fora da marca.
Funciona apenas com a marca de uma conta e precisa do perfil privado e medido dessa
marca em `models/unblend`; o FrameMend não inclui nem baixa nenhum. Sem um perfil, a
interface web não lista o mecanismo.

O Unblend lê primeiro o nome da conta na marca. Clipes com a marca de outra conta são
recusados e ficam intactos, e clipes sem marca passam sem recodificação. Ele aceita
arquivos originais de 1280×704 e 704×1280 a 30 fps, de até cerca de 15 segundos. Não
carrega o detector nem pacotes de modelos e, por isso, não exige confirmação de licença;
a cobertura da máscara não o afeta.

Em um teste medido com a imagem verdadeira conhecida (1.184 quadros), a precisão nos
pixels da marca foi de 44,1 dB PSNR, contra 24,8 dB do ProPainter e 24,2 dB do
DiffuEraser. É um resultado para a marca de uma conta, não um benchmark geral.

## Cobertura da máscara e estabilização temporal

A interface Web oferece uma opção de **Cobertura da máscara** para cada mecanismo de limpeza:

- **Conservadora** estabiliza as detecções verificadas sem preenchimento predefinido adicional.
  Preserva o máximo possível da imagem original, mas pode deixar bordas fracas da marca d'água.
- **Padrão** é a configuração recomendada e usada por padrão. Aplica suavização robusta das
  caixas dentro de cada cena, recupera somente lacunas curtas sustentadas pelas detecções e
  acrescenta uma margem moderada ajustada à resolução.
- **Mais ampla** usa uma janela temporal maior, cobre lacunas compatíveis um pouco mais longas
  e expande mais a máscara para nomes de usuário persistentes ou bordas translúcidas. Isso
  exige que o mecanismo reconstrua uma área maior da imagem original.

Cada predefinição impede que uma detecção isolada crie uma trajetória por toda a tomada,
para em cortes bruscos de cena e saltos na posição da marca d'água e se recusa a preencher
lacunas longas não suportadas.
A opção Mais ampla não melhora a sensibilidade do YOLO; ela altera a recuperação temporal
limitada e expande as
máscaras em torno das detecções retidas.

## Limpeza e ampliação opcionais com NVIDIA (RC.9)

O RC.9 separa NVIDIA Denoise, Deblur e ampliação em controles independentes. Tudo é
executado dentro deste aplicativo portátil PyTorch/Gradio; **ComfyUI não é necessário**.
Cada estágio da NVIDIA requer Windows de 64 bits, o tempo de execução do CPython 3.13.15,
uma GPU da GeForce RTX da NVIDIA com suporte CUDA funcional e um driver NVIDIA atual
compatível.
Os drivers Studio e Game Ready podem funcionar; o Studio é a recomendação conservadora para
cargas criativas longas, mas a categoria do driver por si só não garante
estabilidade.

- **Denoise:** desativado por padrão. Quando ativado, tem intensidade Baixa (padrão), Média,
  Alta ou Ultra.
- **Deblur:** desativado independentemente por padrão, também com intensidade Baixa (padrão),
  Média, Alta ou Ultra.
- Ambos os efeitos de limpeza podem ser habilitados juntos. A IU então mostra um aviso
  avançado sobre perda de textura, halos, artefatos de anel e processamento excessivo.
- **Upscale:** desativado por padrão.
- **Destino:** UHD por padrão, com opções FHD, QHD, UHD e 1.5x/2x/3x/4x que preservam a
  proporção. A fonte nunca é deformada nem reduzida para cumprir um destino.
- **Modelo de ampliação:** **Standard High** por padrão; Standard Ultra, Clean-source High e
  Clean-source Ultra também estão disponíveis. Os modos Standard são adequados para vídeos
  comprimidos comuns; os modos Clean-source destinam-se a entradas já limpas e com alta taxa
  de bits.
- **Codec:** Auto por padrão. Auto seleciona H.264 quando ambas as dimensões de saída são no
  máximo 4096 pixels e HEVC quando uma delas passa de 4096. A escolha explícita de H.264
  acima desse limite é rejeitada com orientação; qualquer dimensão acima de 8192 também é
  rejeitada.

O controle de termos da NVIDIA aparece sempre que a limpeza ou a ampliação é selecionada.
O primeiro uso requer a aceitação explícita do [NVIDIA Software License
Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/),
[Termos do produto
AI](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/),
e da [Open Model
License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).
O aplicativo então baixa e verifica o wheel oficial fixado [`nvidia-vfx`
0.1.0.1](https://pypi.org/project/nvidia-vfx/).
Seu download de aproximadamente 468 MiB se expande para cerca de 793 MiB sob `user_data`; o
ZIP público reduzido não redistribui o wheel, as DLLs nem os modelos da NVIDIA.

As opções de processamento e nomes de saída são:

| Processamento | Saída |
| --- | --- |
| Apenas remoção da marca d'água | `*_clean` |
| Denoise direta / Deblur | `*_dn` / `*_db` |
| Denoise direto + Deblur | `*_dn_db` |
| Ampliação direta | `*_up` |
| Limpeza direta + ampliação | `*_dn_up` / `*_db_up` |
| Denoise direto + Deblur + ampliação | `*_dn_db_up` |
| Marca d'água + limpeza | `*_clean_dn` / `*_clean_db` |
| Marca d'água + Denoise + Deblur | `*_clean_dn_db` |
| Marca d'água + ampliação | `*_clean_up` |
| Marca d'água + uma limpeza + ampliação | `*_clean_dn_up` / `*_clean_db_up` |
| Marca d'água + ambas as limpezas + ampliação | `*_clean_dn_db_up` |

Os sufixos compactos são `_clean` (remoção da marca d'água), `_dn` (Denoise), `_db`
(Deblur), e `_up` (Upscale), sempre em ordem de processamento.
Os manifestos de recuperação existentes continuam a usar os nomes exatos de arquivos legados
registrados.

A remoção da marca d'água pode ser desativada para executar somente Denoise, somente Deblur,
as duas limpezas, somente ampliação ou qualquer sequência compatível de limpeza e ampliação.
O aplicativo rejeita apenas lotes em que a remoção da marca d'água, os dois efeitos de limpeza
e a ampliação estejam todos desativados.

Quando a remoção da marca d'água é ativada, todos os vídeos são limpos sequencialmente. Por
padrão, cada mestre nativo `*_clean` é publicado primeiro.
Desmarque **Manter mestre sem marca d'água** para omitir o arquivo gerado depois que o
resultado derivado da NVIDIA for validado e uma nova validação forte confirmar que o arquivo
`_clean` gerado permanece inalterado. O FrameMend nunca remove um arquivo que o usuário tenha
substituído ou editado.
O detector e o mecanismo de limpeza são então totalmente liberados antes que um worker da
NVIDIA isolado seja iniciado. Para cada quadro, ele executa rigorosamente:

```text
decode → optional Denoise → optional Deblur → optional Upscale → one download/final encode
```

Denoise → Deblur → Upscale é uma inferência de engenharia FrameMend.
NVIDIA documenta Denoise e Deblur como operações de mesma resolução e identifica Deblur como
útil antes da super-resolução, mas não determina a ordem dos dois efeitos de limpeza.
Aplicar Deblur a material com ruído pode amplificar artefatos; inspecione com cuidado um
resultado que use as duas limpezas.

A limpeza precede a ampliação, mas nenhum intermediário de limpeza da NVIDIA é salvo quando
a ampliação vem depois. O mestre nativo `*_clean` é mantido por padrão.
Se a opção de retenção for desmarcada, o FrameMend remove somente esse arquivo gerado depois
de validar o resultado derivado da NVIDIA e de uma nova validação forte confirmar que o
arquivo `_clean` gerado não mudou. Ele nunca remove um arquivo que o usuário tenha substituído
ou editado. Em caso de falha, cancelamento ou erro fatal na configuração da NVIDIA, o mestre
limpo validado preservado é exibido como alternativa e continua recuperável.
Com a remoção da marca d'água desativada, o worker recebe diretamente a fonte intacta.

A saída H.264 usa NVENC quando a verificação prévia é bem-sucedida; HEVC usa o codificador HEVC
NVENC correspondente e a marcação `hvc1` para a compatibilidade MP4.
Se a verificação prévia do NVENC falhar, o console e os logs informam claramente a troca para
x264 ou x265 por software. Os resultados derivados da NVIDIA continuam **com perdas** mesmo
quando o contêiner é MKV.
Áudio, metadados, capítulos e fluxos auxiliares compatíveis são preservados quando o contêiner
de saída permite.

O Video Super Resolution pode reconstruir detalhes finos plausíveis; não pode recuperar
informações que nunca estiveram presentes na fonte.
A API de Python da NVIDIA é aplicada por quadro; por isso, esta integração não afirma ter
consciência temporal.
Mantenha o original e, quando a remoção da marca d'água estiver ativada, o mestre nativo
`*_clean` como fontes de arquivo/edição.
Inspecione os resultados derivados quanto a rostos, texto, linhas finas, movimento rápido,
suavização excessiva e artefatos de anel. A ampliação melhora a apresentação, não a precisão
da remoção da marca d'água.

O caminho inicial da NVIDIA aceita entradas SDR de 8 bits, pixels quadrados, sem rotação e com
taxa de quadros constante.
Fontes HDR ou de 10 bits, com taxa de quadros variável, rotacionadas e anamórficas são ignoradas em vez
de convertidas ou deformadas silenciosamente.
Para entradas aceitas, o pipeline RGB usa faixa de cor e matriz de conversão explícitas,
determinadas pela fonte, em vez dos padrões implícitos do FFmpeg.
Consulte a [API de Python da NVIDIA](https://docs.nvidia.com/maxine/vfx-python/latest/api.html)
e a documentação do [Video Super Resolution](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
para conhecer as restrições subjacentes da API e dos filtros.

A implementação anterior, com dois efeitos de limpeza e ampliação, passou pelo teste acotado do RC.8
limitado em 2026-08-03 em um RTX 5070 Ti.
A nova sequência de três efeitos do RC.9, Denoise → Deblur → Upscale, passou separadamente pela
matriz [limitada RTX 5070 Ti](docs/validation/rc9-rtx-5070-ti.md) na mesma data: três
três execuções consecutivas da sequência completa, modos somente de limpeza, HEVC acima de
4096, cancelamento e recuperação, verificações de áudio e cadência, encerramento do worker e
liberação da VRAM foram concluídos sem OOM nem redefinição do driver.
A inspeção visual sintética encontrou alisamento visível da borda e halo/anelamento leve
após a cadeia completa, de modo que o caminho combinado permanece uma opção avançada,
dependente da fonte, em vez de uma recomendação universal de qualidade.

## Qualidade da saída e preservação da fonte

A interface Web usa **Alta qualidade — recomendado** por padrão. Em sistemas CUDA, isso
utiliza NVENC P7, CQ16, análise multipass em resolução completa e nenhum limite de taxa de
bits derivado da fonte.
Ainda é H.264 e, portanto, continua com perdas, mas nenhum redimensionamento nem ampliação é
aplicado durante a codificação da remoção da marca d'água.
A limpeza e ampliação opcionais da NVIDIA usam uma única codificação final própria. O perfil
remoção balanceada de marca d'água mantém o comportamento P6/CQ18, menor e mais rápido.

**Mestre sem perdas** armazena os quadros BGR limpos como FFV1 nível 3 em MKV.
Ele não introduz outra geração de vídeo com perdas, mas os arquivos são muito grandes e o
suporte de reprodução nativo do Windows/browser é limitado; VLC, mpv, FFmpeg, ou um editor
capaz de FFV1 é recomendado.

Quando o detector não encontra nenhuma marca d'água em nenhum quadro decodificado, uma
saída normal é copiada byte-for-byte para seu nome `_clean` do mesmo contêiner em vez de ser
decodificada e codificada novamente.
Se o mestre MKV sem perdas for selecionado, os fluxos originais são remultiplexados sem perdas em
MKV sem reencodificação.
Para vídeos editados, o áudio de origem compatível é copiado em stream sem reencodificação;
a conversão para AAC é usada apenas quando o contêiner de saída não aceita o codec de
áudio original.

## Processamento de vídeo em lote

Use **Procurar e adicionar vídeos** para abrir o seletor de vários arquivos do Windows.
Segure Ctrl ou Shift para selecionar vários arquivos, clique no botão novamente para
adicionar outra seleção, ou arraste vários arquivos MP4, MOV, AVI ou MKV na lista.
Deixe **Remover marcas d'água** ativado para limpar o lote ou desative-o para limpeza direta
da NVIDIA, ampliação ou ambas. Em seguida, clique em **Processar vídeos
selecionados** uma vez.

A pasta permanente é mostrada na interface Web. Lotes portáteis são armazenados em:

```text
<portable-folder>\user_data\gradio_outputs\
b_YYYYMMDD_HHMMSS_xxxxxx\
```

A interface Web executada a partir do código-fonte usa por padrão
`<repository>\gradio_outputs\b_YYYYMMDD_HHMMSS_xxxxxx\`, ou para o mesmo caminho abaixo de
`FRAMEMEND_DATA_DIR` quando essa variável está definida.
A CLI compatível usa por padrão `user_data\cli_outputs\b_<timestamp>_<id>\`; `--output-dir`
seleciona um diretório de lote e `--output` requer exatamente uma entrada resolvida.

Quando a remoção é ativada, os vídeos são executados sequencialmente para manter a memória
da GPU estável enquanto o detector e o limpador selecionado permanecem carregados para a
fase de limpeza.
No modo direto NVIDIA, nenhum deles é carregado: as entradas originais são entregues a um
trabalhador NVIDIA isolado, que carrega o efeito ou efeitos selecionados uma vez para a fila
e sai depois.
Assim que um vídeo termina, ele aparece na lista de arquivos completados e permanece na
pasta de saída exibida.
As saídas limpas normais retêm o sufixo do contêiner fonte, como `name_clean.mp4` ou
`name_clean.mov`; os mestres sem perdas usam `name_clean.mkv`.
Sufixos numéricos são acrescentados apenas em caso de colisão. A interface Web não espera
mais nem cria um ZIP combinado dos resultados.

Quando a remoção da marca d'água e alguma etapa da NVIDIA estão ativadas, o aplicativo cria as
saídas limpas nativas, descarrega o removedor e processa todos os itens bem sucedidos em uma
fase NVIDIA.
Ela mantém esses mestres por padrão; desmarque a opção de retenção para manter apenas
os derivados NVIDIA validados, depois que uma nova validação forte também confirmar que o
arquivo `_clean` gerado não mudou. O sufixo exato segue a tabela acima.
Não é salvo nenhum intermediário NVIDIA somente para limpeza.

Quando a remoção da marca d'água é desativada, as entradas originais vão diretamente para o
estágio ou estágios NVIDIA selecionados.
Não há nenhum intermediário `name_clean.*`, e todos os originais permanecem intactos.

Use **Parar lote atual** para solicitar o cancelamento sem esperar o restante da fila da GPU.
Durante o processamento da NVIDIA, o supervisor verifica esse sinal e encerra com segurança
a árvore de processos do worker; todas as saídas concluídas, mestres nativos limpos e
entradas originais permanecem disponíveis.
Um cancelamento ou erro fatal na configuração da NVIDIA exibe de forma consistente os mestres
limpos validados preservados como alternativas e os mantém recuperáveis.
Se uma limpeza ou um download verificado estiver em andamento, ele será interrompido de
forma cooperativa no
próximo ponto seguro.

### Recuperação interrompida do lote

O pipeline compartilhado pela interface Web e pela CLI grava atomicamente um
`batch_state.json` de esquema 3 após a
configuração e após cada item ou estágio validado.
Ele registra configurações exatas, impressões digitais, saídas pretendidas, validações
concluídas, falhas, cancelamento e trabalho pendente.
Em uma inicialização posterior, o painel localizado **Recuperar lote interrompido** aparece
apenas quando existe um manifesto recuperável.

A recuperação é sempre manual. **Retomar** restaura exatamente as configurações salvas,
revalida as saídas existentes, mantém arquivos concluídos válidos e repete apenas o trabalho pendente
ou interrompido.
**Descartar** marca o lote como abandonado sem apagar fontes, saídas, logs nem o manifesto. Um item
posterior falhado nunca remove um resultado validado anteriormente.
Os novos manifestos armazenam uma identidade SHA-256 forte para cada fonte. Uma regravação
apenas por timestamp é aceita apenas quando os bytes ainda correspondem a essa identidade.
O caminho de compatibilidade web legado do RC.11 está limitado a um cache de upload de
conteúdo configurado do Gradio e verifica seu resumo criptográfico salvo; caminhos arbitrários e
mudanças de caminho, tamanho ou conteúdo permanecem rejeitados.
Os manifestos recuperáveis dos esquemas 1 e 2 permanecem carregáveis e são atualizados
atomicamente para o esquema 3 na próxima gravação. Usuários da CLI executam
`framemend recover`.

Enquanto a recuperação é executada, Retomar, Descartar e o seletor estão desativados e uma
um bloqueio de execução única no servidor rejeita duplicatas.
Os detalhes de validação e falha limitada são mostrados na área de status.
Apenas os arquivos recém-concluídos pela tentativa atual são publicados na interface Web; saídas
validadas anteriormente permanecem na pasta indicada sem serem reapresentadas.

As pastas de lote padrão e da interface Web mantêm `batch_state.json` ao lado da mídia.
Os destinos reutilizados do CLI `--output-dir` ou `--output` mantêm registros de recuperação
sem colisões em `.fm-b\<batch-id>.json`; use
`framemend recover --root <output-folder>` para listá-los.
Os registros legados `processed_*\batch_state.json` e
`.framemend-batches\<batch-id>\batch_state.json` permanecem legíveis no lugar; a recuperação
nunca renomea suas saídas validadas.

## Linha de comando compatível e pipeline Python

Usuários da versão portátil executam **`framemend-cli.bat`**. Usuários de pacotes instalados
ou do código-fonte executam `framemend` ou `python -m framemend`. Os comandos compatíveis são:

- `framemend process`
- `framemend recover`
- `framemend doctor`
- `framemend models status|install`
- `framemend licenses [--json]`
- `framemend web [--open-browser]`

`process` aceita vários arquivos ou diretórios, examina diretórios sem recursão a
menos que `--recursive` seja fornecido, e permite remover marcas d'água, aplicar um ou ambos
os efeitos de limpeza, ampliar e executar todas as sequências compatíveis.
A CLI nunca aceita termos de componentes implicitamente. Consulte a [referência completa da CLI
completa](docs/cli-reference.md) para flags, regras de saída, exemplos, recuperação e
códigos de saída.

A interface Web, a CLI e a API em lote para Python são adaptadores sobre `framemend.pipeline`.
O RC.9 rompeu de forma limpa com o namespace anterior: não há camada de compatibilidade para
importar `sorawm`, alias `SoraWM` nem fallback para variáveis de ambiente `SORAWM_*`.
Os dados de lote recuperáveis existentes são migrados para preservação de dados, não para
compatibilidade com API. Veja o [guia do desenvolvedor](docs/developer-guide.md).

## Idiomas da interface Web

O seletor no topo da página local fornece:

- English (`en`, default)
- Russian / Русский (`ru`)
- Ukrainian / Українська (`uk`)
- German / Deutsch (`de`)
- Modern Choctaw / Chahta Anumpa (`cho`)
- Simplified Chinese / 简体中文 (`zh-Hans`)
- Traditional Chinese / 繁體中文 (`zh-Hant`)
- Japanese / 日本語 (`ja-JP`)
- Korean / 한국어 (`ko-KR`)
- Latin American Spanish / Español — Latinoamérica (`es-419`)
- Brazilian Portuguese / Português — Brasil (`pt-BR`)
- French / Français (`fr-FR`)
- Thai / ไทย (`th-TH`)
- Vietnamese / Tiếng Việt (`vi-VN`)

Esses são os catorze idiomas selecionáveis no aplicativo.
O inglês permanece como padrão; o chinês simplificado e o tradicional podem ser escolhidos
separadamente, em vez de serem inferidos a partir do navegador ou do idioma do sistema
operacional.

A [página de lançamento do Sora 2](https://openai.com/index/sora-2/) da OpenAI documenta o
lançamento inicial nos Estados Unidos e no Canadá, mas não publica números de popularidade
por país. Uma [reportagem contemporânea do TechCrunch](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
registrou que o lançamento histórico para Android abrangeu Estados Unidos, Canadá, Japão,
Coreia do Sul, Taiwan, Tailândia e Vietnã. A OpenAI também publicou informações localizadas
sobre o Sora 2 em
[japonês](https://openai.com/ja-JP/index/sora-2/),
[coreano](https://openai.com/ko-KR/index/sora-2/),
[espanhol latino-americano](https://openai.com/es-419/index/sora-2/),
[português do Brasil](https://openai.com/pt-BR/index/sora-2/),
[francês](https://openai.com/fr-FR/index/sora-2/),
[tailandês](https://openai.com/th-TH/index/sora-2/) e
[vietnamita](https://openai.com/vi-VN/index/sora-2/). Esse conjunto de idiomas atende a
mercados de lançamento e a um público mais amplo; não é um ranking verificado de popularidade
nem prova de endosso ou lançamento específico em algum país. Essas páginas localizadas da
OpenAI agora informam que a experiência Sora original foi descontinuada em 26 de abril de
2026, portanto não comprovam disponibilidade atual do produto.

A localização de Choctaw utiliza ortografia contemporânea da Nação Choctaw onde está
disponível um equivalente documentado e retém termos técnicos em inglês claros onde nenhum
termo de software padronizado poderia ser verificado.
A revisão comunitária é bem-vinda.

## Instalação a partir do código-fonte

O lançador portátil acima é recomendado para usuários do Windows. Os desenvolvedores podem,
em vez disso, instalar a partir do código-fonte com [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

A linha de base reproduzível do código-fonte é CPython 3.13.15. Nos sistemas Windows/Linux x86-64
suportados, este projeto seleciona PyTorch 2.13.0 com CUDA 13.0.
O FFmpeg deve estar instalado ou ser colocado em `ffmpeg/` para um ambiente manual de código-fonte.

Execute o comando Web suportado sem abrir um navegador:

```bash
python -m framemend web
```

Adicione `--open-browser` somente quando quiser abrir o navegador. O `run.bat` portátil permanece o inicializador
orientado para o navegador.

Utilização em lote de Python suportada:

```python
from pathlib import Path

from framemend import BatchRequest, BatchSettings, process_batch

result = process_batch(
    BatchRequest(
        inputs=(Path("input.mp4"),),
        output_dir=Path("outputs"),
        settings=BatchSettings(
            watermark=True,
            cleaner="lama",
            preserve_clean_master=True,
            accept_unresolved_licenses=True,
        ),
    )
)

for output in result.outputs:
    print(output)
```

## Opções avançadas

Os padrões portáteis são apropriados para um RTX 5070 Ti. As variáveis de ambiente opcionais
incluem:

- `FRAMEMEND_DETECTION_BATCH_SIZE`
- `FRAMEMEND_INPAINT_BATCH_SIZE`
- `FRAMEMEND_UNBLEND_BATCH_SIZE`
- `FRAMEMEND_USE_NVENC=0` para forçar o software x264
- `FRAMEMEND_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `FRAMEMEND_MASK_COVERAGE=conservative|standard|wider`
- `FRAMEMEND_NVENC_PRESET`, `FRAMEMEND_NVENC_CQ` e `FRAMEMEND_NVENC_MULTIPASS`
- `FRAMEMEND_GRADIO_PORT` para solicitar uma porta local fixa
- `FRAMEMEND_E2FGVI_CLIP_LENGTH`
- `FRAMEMEND_E2FGVI_OVERLAP`
- `FRAMEMEND_E2FGVI_NEIGHBOR_STRIDE`
- `FRAMEMEND_E2FGVI_MAX_REFS`
- `FRAMEMEND_E2FGVI_ROI_MARGIN`
- `FRAMEMEND_E2FGVI_MASK_PADDING`
- `FRAMEMEND_E2FGVI_MAX_ROI_PIXELS`
- `FRAMEMEND_E2FGVI_BF16`
- `FRAMEMEND_E2FGVI_COMPILE`

## Conjunto de dados

O autor original publicou o conjunto de dados do detector rotulado em [Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset).

## Licença e avisos

> **Auditoria de conformidade técnica, não aconselhamento jurídico.** As entradas não resolvidas
> permanecem não resolvidas; FrameMend Portable v0.1.1 não é representada como totalmente
> autorizada.
> Aceitar termos ou reconhecer um aviso não concede permissão e não substitui uma revisão de
> direitos para a utilização e redistribuição pretendidas.

FrameMend Portable permanece um fork Apache-2.0 do SoraWatermarkCleaner por linkedlist771.
O arquivo [LICENSE](LICENSE) na raiz é preservado.
O FrameMend Portable é independente e não é afiliado nem endossado por linkedlist771,
OpenAI ou NVIDIA.
Componentes opcionais e de runtime mantêm suas próprias licenças e situações não resolvidas:

- O Ultralytics continua distribuído temporariamente sob AGPL-3.0, com o texto completo da
  AGPL e a localização da fonte incluídas. Os direitos de peso do detector permanecem não
  resolvidos; a postura de distribuição da AGPL não os resolve.
- A adaptação E2FGVI do FrameMend inclui fonte derivada do FuseFormer cuja revisão comparada
  não publica licença; o mapeamento da fonte do ProPainter/RAFT e do DiffuEraser não está
  totalmente preenchido. Esses componentes permanecem `unverified`. Os componentes de
  Stable Diffusion têm seus próprios termos OpenRAIL, e o NVIDIA VFX exige termos separados da NVIDIA
  separados.
- O código LaMa/Big-LaMa e o código SpyNet/OpenMMLab e a proveniência do peso são
  registrados separadamente. Uma licença de código não é automaticamente uma licença para
  pesos do modelo; as entradas permanecem `unverified` onde os direitos de peso não são
  estabelecidos de forma independente.
- O repositório fixado dos pesos PCM não declara nenhuma licença. Sua situação não está
  resolvido, não é o Apache-2.0.
- A compilação portátil do FFmpeg é GPL. FullOffline continua sendo uma ferramenta de
  desenvolvimento local e não é um ativo de lançamento público.

Revise o escopo de licenças e fontes em [LICENSE_SCOPE.md](LICENSE_SCOPE.md), o arquivo
completo [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), o manifesto legível por máquina
[THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json) e a [auditoria técnica de licenças
do v0.1.0](docs/license-audit/windows-cuda-v0.1.0.md), datada, antes de usar,
redistribuir ou implantar comercialmente.

## Citação

Por favor, conserve a citação do projeto original:

```bibtex
@misc{sorawatermarkcleaner2025,
  author = {linkedlist771},
  title = {SoraWatermarkCleaner},
  year = {2025},
  url = {https://github.com/linkedlist771/SoraWatermarkCleaner}
}
```

## Agradecimentos

- **linkedlist771** pelo projeto e detector originais do SoraWatermarkCleaner
- **Andrei Pemberton** ([@andreipemberton](https://github.com/andreipemberton)) e
  **Coda Lilitari** (colaboradora de programação com IA) pelo
  runtime portátil para Windows deste fork, otimização CUDA para a série RTX 50, fila em
  lote com publicação progressiva, catorze idiomas selecionáveis na interface Web, integração
  de quatro mecanismos, segurança temporal por cena e trajetória, pacotes opcionais de
  modelos verificados, limpeza e ampliação sequenciais com NVIDIA VFX, recuperação de lotes
  interrompidos, perfis de saída que preservam a fonte, caminho NVENC e melhorias de confiabilidade
- [IOPaint](https://github.com/Sanster/IOPaint) para a integração do LaMa na qual se baseia
  o caminho de execução focado
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI) para a arquitetura de pintura temporal
- [ProPainter](https://github.com/sczhou/ProPainter) e
  [DiffuEraser](https://github.com/lixiaowen-xw/DiffuEraser) para as suas arquiteturas
  opcionais de pintura por vídeo
- [NVIDIA Video
  Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html) para
  o tempo de execução opcional de Super Resolução de Vídeo com licença separada. Este
  projeto não é endossado pela NVIDIA nem afiliado a ela.
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) para detecção de objetos
