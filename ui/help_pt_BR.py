"""
ui/help_pt_BR.py

Texto de ajuda em português do Brasil para o menu de ajuda da interface (tradução de ui/help_text.py).
As âncoras (primeira coluna de SECTIONS) são idênticas em todos os idiomas.
"""

from __future__ import annotations

SECTIONS = [
    ("was", "O que o programa faz?"),
    ("schnellstart", "Início rápido"),
    ("scan", "O que é varrido?"),
    ("erkennung", "Como uma entrada é reconhecida como “órfã”?"),
    ("score", "A pontuação"),
    ("zusatz", "Log de pacotes e data de modificação"),
    ("stufen", "Níveis: Comprovado, Provável, Incerto"),
    ("kategorien", "Categorias"),
    ("oberflaeche", "A interface"),
    ("pruefen", "Verificar entradas (Verificar...)"),
    ("schutz", "Proteção, lista de permissões e lista de bloqueio"),
    ("loeschen", "Excluir e restaurar"),
    ("config", "Arquivo de configuração"),
    ("konsole", "Modos de console"),
    ("grenzen", "Limites e cuidados"),
    ("pakete", "Pacotes órfãos"),
    ("faq", "Perguntas frequentes"),
]


HELP_HTML = """
<h1>orphan-detector - Ajuda</h1>

<p>
<a href="#was">O que o programa faz?</a> &middot;
<a href="#schnellstart">Início rápido</a> &middot;
<a href="#scan">O que é varrido?</a> &middot;
<a href="#erkennung">Reconhecimento</a> &middot;
<a href="#score">Pontuação</a> &middot;
<a href="#zusatz">Log de pacotes</a> &middot;
<a href="#stufen">Níveis</a> &middot;
<a href="#kategorien">Categorias</a> &middot;
<a href="#oberflaeche">Interface</a> &middot;
<a href="#pruefen">Verificar</a> &middot;
<a href="#schutz">Proteção</a> &middot;
<a href="#loeschen">Excluir / Restaurar</a> &middot;
<a href="#config">Configuração</a> &middot;
<a href="#konsole">Console</a> &middot;
<a href="#grenzen">Limites</a> &middot;
<a href="#pakete">Pacotes</a> &middot;
<a href="#faq">FAQ</a>
</p>

<hr>

<a name="was"></a>
<h2>O que o programa faz?</h2>
<p>
Quando você desinstala um programa, as configurações, caches e dados dele
muitas vezes ficam para trás no diretório pessoal - por exemplo em
<code>~/.config</code>, <code>~/.cache</code> ou <code>~/.local/share</code>.
Esses restos são chamados de <b>entradas órfãs</b> (ingl. <i>orphans</i>).
Eles ocupam espaço e deixam as pastas confusas. Não se trata
<b>de</b> <i>pacotes</i> órfãos (como com <code>pacman -Qdt</code>), mas de
arquivos e pastas no seu diretório pessoal.
</p>
<p>
O <b>orphan-detector</b> procura exatamente esses restos. O programa compara os
nomes das pastas e arquivos dos seus diretórios de usuário com tudo o que está
instalado no seu sistema e dá a cada entrada uma <b>pontuação</b> que indica
o quanto ela provavelmente é órfã. Depois você pode percorrer os
resultados, filtrá-los, selecioná-los e <b>movê-los para a lixeira</b>
- nada é excluído definitivamente, e tudo pode ser restaurado.
</p>
<p>
Importante: o programa <b>adivinha</b> com base em nomes. Ele não conhece o conteúdo
das pastas e não sabe se você ainda precisa delas. Você decide o que será
excluído. Leia também a seção
<a href="#grenzen">Limites e cuidados</a>.
</p>

<a name="schnellstart"></a>
<h2>Início rápido</h2>
<ol>
<li>Clique em <b>Varrer</b> à direita. A varredura não começa automaticamente. Ela roda
    em segundo plano, a interface continua utilizável e a barra de progresso
    mostra o andamento.</li>
<li>Após a varredura, os resultados aparecem na tabela, ordenados por
    nível (<b>Órfão comprovado</b>, <b>Provável</b>, <b>Incerto</b>) e pontuação.
    Com a caixa de seleção <b>Exibir</b> você define quais níveis ficam visíveis,
    com o campo de busca você filtra por nome.</li>
<li>Clique em uma entrada. No campo de detalhes à direita você vê o tamanho, o número de
    arquivos, a última modificação e por que a entrada foi avaliada assim. Em caso de
    dúvida, <b>Verificar entrada...</b> examina a entrada a fundo.</li>
<li>Marque na primeira coluna as entradas que devem sair - ou use
    <b>Selecionar todos os visíveis</b>.</li>
<li>Clique em <b>Excluir (para a lixeira)</b>, confira a lista na
    caixa de confirmação e confirme.</li>
<li>Se você se enganou: <b>Lixeira / Restaurar</b> devolve as
    entradas ao local original.</li>
</ol>

<a name="scan"></a>
<h2>O que é varrido?</h2>
<p>Somente as pastas em que os programas guardam suas configurações, caches
e dados são varridas (os locais padrão XDG; elas seguem as variáveis de ambiente
<code>XDG_CONFIG_HOME</code>, <code>XDG_CACHE_HOME</code>,
<code>XDG_DATA_HOME</code> e <code>XDG_STATE_HOME</code>, se definidas).
Seus próprios arquivos - por exemplo <code>~/Downloads</code>,
<code>~/Documents</code> ou <code>~/Pictures</code> - <b>não</b> são
varridos e nunca são sugeridos:</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Pasta (padrão)</th><th>Categoria</th></tr>
<tr><td><code>~/.config</code></td><td>config</td></tr>
<tr><td><code>~/.cache</code></td><td>cache</td></tr>
<tr><td><code>~/.local/share</code></td><td>data</td></tr>
<tr><td><code>~/.local/state</code></td><td>state</td></tr>
<tr><td><code>~/.var/app</code></td><td>flatpak</td></tr>
<tr><td><code>~/snap</code></td><td>snap</td></tr>
</table>
<p>Além disso, são varridas as pastas de dados dos <b>aplicativos Flatpak</b>
(<code>~/.var/app</code>, uma pasta por ID do aplicativo) e dos <b>pacotes Snap</b>
(<code>~/snap</code>, uma pasta por nome do pacote). Aqui só vale a
<b>comparação exata</b>: se o aplicativo ou pacote não está mais instalado,
a pasta é um resquício (nível “Órfão comprovado”); se está instalado, a
pasta nem é exibida. Se a consulta ao <code>flatpak</code> ou ao
<code>snap</code> falhar, o programa não sugere nada para essas pastas.</p>
<p>Vale o seguinte:</p>
<ul>
<li><b>Somente o nível superior.</b> Cada entrada direta de uma pasta de varredura
    (por exemplo <code>~/.config/vlc</code>) é tratada como <i>uma</i> unidade
    e avaliada pelo próprio nome. O conteúdo não é decomposto em
    arquivos individuais - apenas tamanho e número de arquivos são calculados.</li>
<li><b>Links simbólicos são ignorados.</b></li>
<li>Entradas chamadas <code>.git</code>, <code>__pycache__</code>,
    <code>.cache</code> e <code>.tmp</code> são ignoradas.</li>
<li>Os dados do próprio programa (<code>orphan-detector</code>, também a antiga
    pasta <code>orphan-cleaner</code>) e a
    lixeira do sistema (<code>Trash</code>) nunca são sugeridos.</li>
<li>Cada varredura avalia todas as entradas de novo. Uma pasta órfã
    não desaparece, portanto, só porque não mudou desde a última varredura.</li>
</ul>

<a name="erkennung"></a>
<h2>Como uma entrada é reconhecida como “órfã”?</h2>
<p>
Primeiro o programa reúne o que está instalado no seu sistema:
</p>
<ul>
<li><b>Pacotes</b> do gerenciador de pacotes da distribuição (<code>pacman</code> no Arch, <code>dpkg</code> no Debian/Ubuntu, <code>rpm</code> no Fedora/openSUSE), além de
    <b>aplicativos Flatpak</b> e <b>pacotes Snap</b>, se essas ferramentas
    estiverem presentes.</li>
<li><b>Entradas de desktop</b> (arquivos <code>.desktop</code> cujo programa ainda
    existe) de
    <code>/usr/share/applications</code>, <code>/usr/local/share/applications</code>,
    das pastas de exportação do Flatpak e de <code>~/.local/share/applications</code>. Deles
    são lidos o nome exibido, o nome do arquivo e o programa realmente iniciado
    (linha <code>Exec=</code>). Assim se reconhece, por exemplo, que o
    pacote <code>code</code> pertence à pasta <code>~/.config/Code</code>.</li>
<li><b>Arquivos executáveis</b> em todas as pastas da variável <code>PATH</code>.</li>
<li><b>Arquivos AppImage</b> (<code>*.AppImage</code>) nas pastas usuais:
    <code>~/Applications</code>, <code>~/AppImages</code>, <code>~/Apps</code>,
    <code>~/Downloads</code>, <code>~/Desktop</code>, <code>~/bin</code>,
    <code>~/.local/bin</code>, <code>/opt</code> e a pasta de destino do
    AppImageLauncher (cada uma com um nível de subpastas; mais pastas por meio de
    <code>appimage_dirs</code> no <a href="#config">arquivo de configuração</a>).
    Do nome do arquivo é lido o nome do programa sem versão e arquitetura:
    <code>Obsidian-1.5.3-x86_64.AppImage</code> corresponde à pasta
    <code>~/.config/obsidian</code>. Um AppImage existente conta como
    programa instalado.</li>
</ul>
<p>
Depois o nome de cada entrada encontrada é <b>normalizado</b>
(minúsculas, sem hífens, sublinhados, pontos e espaços) e
verificado nesta ordem:
</p>
<ol>
<li><b>Correspondência exata</b> com um pacote, um aplicativo Flatpak, uma
    entrada de desktop, um arquivo executável ou um alias → a entrada
    <b>certamente ainda está em uso</b>.</li>
<li><b>Pasta do fabricante</b>: alguns programas guardam dados com o nome do
    fabricante (por exemplo <code>mozilla</code> para Firefox ou
    Thunderbird, <code>google</code> para Chrome, <code>jetbrains</code> para as
    IDEs da JetBrains). Uma pequena lista embutida associa esses nomes aos
    programas; se um deles estiver instalado, a pasta é considerada em
    uso.</li>
<li><b>Arquivos de sistema do KDE/Plasma</b>: arquivos de configuração conhecidos da
    interface Plasma (por exemplo <code>kdeglobals</code> ou
    <code>kwinrc</code>) são considerados em uso - mas só se o Plasma
    estiver realmente instalado.</li>
<li><b>Pasta de sistema/desktop conhecida</b>: pastas como <code>dconf</code>,
    <code>fontconfig</code>, <code>gtk-3.0</code> ou <code>pulse</code> fazem parte
    da infraestrutura e nunca são sugeridas.</li>
<li><b>Arquivos KDE <code>&lt;programa&gt;rc</code> e
    <code>&lt;programa&gt;staterc</code></b>: programas como a calculadora ou o
    editor de texto guardam configurações e estado da janela em arquivos como
    <code>kcalcrc</code> ou <code>kcalcstaterc</code>. Se o programa correspondente
    (aqui <code>kcalc</code>) estiver instalado, o arquivo é considerado em uso.</li>
<li><b>Correspondência de parte do nome</b>: se o nome de um pacote instalado está contido no
    nome da pasta (ou vice-versa), isso também conta como correspondência certa. Para isso,
    os nomes precisam ter pelo menos 6 caracteres, para que nomes curtos como
    <code>at</code> não sejam “encontrados” por engano em nomes alheios.</li>
<li><b>Semelhança (fuzzy)</b>: se nada disso se aplicar, calcula-se a semelhança
    do nome com todos os pacotes instalados. Um nome semelhante é
    um indício, mas não uma prova - por isso ele apenas reduz a pontuação.</li>
</ol>
<p>
Entradas com correspondência certa (1 a 6) <b>nem são exibidas</b>,
pois comprovadamente ainda estão em uso. A tabela contém apenas
candidatos para os quais nenhuma associação desse tipo foi encontrada.
</p>

<a name="score"></a>
<h2>A pontuação</h2>
<p>
A pontuação vai de <b>0 a 100</b> e significa: <i>Quão certo o
programa está de que a entrada é órfã?</i>
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Pontuação</th><th>Significado</th></tr>
<tr><td><b>100</b></td><td>Nada no sistema se refere a este nome e
    ele também não se parece com nenhum pacote instalado. Muito provavelmente um
    resquício de verdade.</td></tr>
<tr><td><b>75</b></td><td>Semelhança fraca com um pacote instalado
    (semelhança de nome a partir de 75 %).</td></tr>
<tr><td><b>50</b></td><td>Semelhança média (a partir de 85 %) - pode pertencer a um
    programa instalado.</td></tr>
<tr><td><b>20</b></td><td>Semelhança alta (a partir de 92 %) - provavelmente só outra
    grafia de um programa instalado.</td></tr>
<tr><td><b>0</b></td><td>Correspondência certa - não é exibida.</td></tr>
</table>
<p>
Quanto maior a pontuação, mais tranquilamente você pode remover a entrada. Em valores
intermediários vale a pena olhar o campo de detalhes com atenção antes de excluir algo.
Além disso entram em jogo o <b>log de pacotes</b> e a <b>data de modificação</b>:
um pacote comprovadamente desinstalado aumenta a pontuação, uma pasta modificada recentemente
a reduz - detalhes na seção
<a href="#zusatz">Log de pacotes e data de modificação</a>. Os valores acima
valem para a comparação pura de nomes.
</p>
<p>
<b>A pontuação ordena, o nível decide:</b> você não precisa definir nenhum limite.
A partir da pontuação e de outras verificações, o programa deriva automaticamente
um <a href="#stufen">nível</a> (Órfão comprovado / Provável / Incerto).
A pontuação continua visível como coluna e ordena dentro do nível.
</p>

<a name="zusatz"></a>
<h2>Log de pacotes e data de modificação</h2>
<p>
A comparação de nomes sozinha é apenas uma suposição. Por isso o programa
recorre, depois da comparação, a mais dois indícios que alteram a pontuação. Ambos
atuam somente em entradas que ainda não foram associadas com certeza a um programa
instalado.
</p>
<h3>1. O log de pacotes (prova de uma desinstalação)</h3>
<p>
O log de pacotes da distribuição (Arch: <code>/var/log/pacman.log</code>, Debian/Ubuntu: <code>/var/log/dpkg.log</code> e arquivos rotacionados, openSUSE: <code>/var/log/zypp/history</code>, Fedora: <code>/var/log/dnf.rpm.log</code>) registra cada instalação e remoção
de pacotes. Se uma pasta tem o nome de um pacote que, segundo o log, foi <b>removido
por último</b> e hoje não está instalado (também variantes como
<code>foo-bin</code> ou <code>foo-git</code> para uma pasta <code>foo</code>, e nos
arquivos KDE o nome sem <code>rc</code>/<code>staterc</code>: <code>kjotsstaterc</code>
pertence ao pacote <code>kjots</code>), isso é
uma prova direta de um resquício:
</p>
<ul>
<li>A pontuação é elevada para <b>pelo menos 90</b> - mas só se ela não
    já for muito baixa (abaixo de 51). Um nome muito parecido com o de um pacote
    <i>instalado</i> pode indicar um pacote renomeado; nesse caso o
    programa fica cauteloso.</li>
<li>O campo de detalhes mostra a justificativa, por exemplo
    “Desinstalado de acordo com o log de pacotes: foo-bin (2026-03-05)”.</li>
<li>Com a mesma pontuação, resquícios comprovados aparecem mais acima na tabela.</li>
</ul>
<p>
Se o log não existir ou não puder ser lido, o programa trabalha como antes apenas com a
comparação de nomes.
</p>
<h3>2. A data de modificação (redução de pastas modificadas recentemente)</h3>
<p>
Uma pasta em que se escreveu recentemente provavelmente ainda é usada por
alguma coisa - por exemplo por um programa que você instalou à mão e que o
programa desconhece. O que vale é o <b>arquivo mais recente da pasta</b>, não só a data da
própria pasta:
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Última modificação</th><th>Desconto na pontuação</th></tr>
<tr><td>nos últimos 7 dias</td><td>-40</td></tr>
<tr><td>nos últimos 30 dias</td><td>-25</td></tr>
<tr><td>nos últimos 90 dias</td><td>-10</td></tr>
<tr><td>há mais tempo</td><td>sem desconto</td></tr>
</table>
<p>
A pontuação nunca cai abaixo de 1, então a entrada continua visível com uma
configuração de exibição baixa. <b>Exceção:</b> se o log de pacotes comprova a
desinstalação e a pasta não foi modificada depois, o desconto
não se aplica - a última modificação é então apenas o último sinal de vida do programa antes da
desinstalação (tag “Não modificado desde a desinstalação”). Se a
pasta foi modificada <i>depois</i> da desinstalação, o desconto se aplica e o
campo de detalhes avisa isso.
</p>
<p>
A coluna <b>Última modificação</b> usa a mesma data. A data de acesso
(atime) não é usada de propósito: até a simples listagem de uma pasta
- o que este programa faz ao varrer - pode atualizá-la; depois da
primeira varredura tudo pareceria “recém-usado”.
</p>

<a name="stufen"></a>
<h2>Níveis: Comprovado, Provável, Incerto</h2>
<p>
Em vez de um controle numérico, o programa <b>atribui automaticamente cada candidato
a um nível durante a varredura</b>. A classificação usa a pontuação e, para os
candidatos restantes, verifica ainda processos em execução, arquivos de inicialização e arquivos de
configuração. O nível aparece em cores na coluna <b>Nível</b>; a
<b>pontuação</b> continua como coluna e ordena as entradas dentro de um
nível.
</p>
<table border="1" cellpadding="4" cellspacing="0">
<tr><th>Nível</th><th>Significado</th></tr>
<tr><td><b>Órfão comprovado</b></td><td>Existe uma <b>prova concreta</b> de um
    resquício <i>e</i> nada indica uso. As provas são: o log de pacotes mostra a desinstalação; o aplicativo Flatpak/Snap de uma pasta de dados não está mais instalado; uma entrada de inicialização aponta para um programa que não
    existe mais; ou arquivos de configuração citam caminhos do sistema que não existem
    mais.</td></tr>
<tr><td><b>Provável</b></td><td>Sem prova firme, mas também sem programa instalado de
    nome parecido (pontuação de pelo menos 80), não modificado
    recentemente, sem uso.</td></tr>
<tr><td><b>Incerto</b></td><td>Sinais contraditórios: modificado nos últimos 30 dias
    ou depois da desinstalação, nome parecido com o de um
    programa instalado, em execução, ou uma entrada ativa de inicialização automática/serviço
    aponta para um programa existente.</td></tr>
</table>
<h3>Exibição e exclusão: a caixa de seleção “Exibir”</h3>
<p>No alto da barra você define quais níveis vê:</p>
<ul>
<li><b>Somente resquícios comprovados</b> - o mais seguro.</li>
<li><b>Comprovados + prováveis</b> - padrão.</li>
<li><b>Todos os candidatos</b> - mostra também entradas incertas, para que você mesmo
    possa verificá-las.</li>
</ul>
<p>
A seleção <b>vale também para a exclusão</b>: o que você vê pode ser excluído;
entradas de um nível oculto são ignoradas, e o programa
avisa isso em uma mensagem. O valor inicial vem do
<a href="#config">arquivo de configuração</a> (<code>default_view</code>).
</p>
<h3>O que é verificado além disso</h3>
<ul>
<li><b>Arquivos de inicialização</b> em <code>~/.config/autostart</code>,
    <code>~/.local/share/applications</code> e
    <code>~/.config/systemd/user</code>: cada inicializador indica o programa que
    inicia. Se ele não existe mais, o próprio inicializador é um resquício e
    comprova a desinstalação; esses inicializadores <b>não</b> contam mais como “programa
    instalado”. Se o programa ainda existe, isso indica uso
    (nível Incerto). Se o destino não puder ser avaliado com segurança (wrappers como
    <code>env</code> ou <code>flatpak</code>, variáveis no caminho), o inicializador não é
    contado nem a favor nem contra a entrada.</li>
<li><b>Processos em execução</b> (somente os seus): se um processo tem sua
    pasta de trabalho ou arquivos abertos na pasta, ou roda com o
    mesmo nome, a entrada está em uso (nível Incerto).</li>
<li><b>Referências em arquivos de configuração</b>: até 150 arquivos de texto pequenos por
    candidato são examinados em busca de caminhos do sistema como <code>/usr/bin/foo</code> ou
    <code>/opt/foo</code>. Se faltar pelo menos metade dos caminhos citados,
    isso conta como prova de um resquício.</li>
<li><b>Pastas de sistema e desktop conhecidas</b> como <code>dconf</code>,
    <code>fontconfig</code>, <code>gtk-3.0</code>, <code>pulse</code>,
    <code>systemd</code> ou <code>autostart</code> não pertencem a um único
    programa. Elas nunca são sugeridas.</li>
</ul>
<p>
Junto com o <a href="#zusatz">log de pacotes e a data de modificação</a> surge assim
uma classificação que dispensa limites. Ela continua sendo um
<b>auxílio à decisão</b>: mesmo “Órfão comprovado” só significa “não pertence mais a nenhum
programa instalado”, não “pode excluir sem pensar”. Principalmente pastas da
categoria <i>data</i> podem conter dados pessoais - o programa avisa disso
na caixa de confirmação.
</p>

<a name="kategorien"></a>
<h2>Categorias</h2>
<ul>
<li><b>config</b> - configurações de programas (<code>~/.config</code>);
    <b>risco médio</b>: na reinstalação as configurações se perdem.</li>
<li><b>cache</b> - armazenamento temporário; <b>risco baixo</b>, pois pode ser reconstruído
    (<code>~/.cache</code>).</li>
<li><b>data</b> - dados de programas, por exemplo bancos de dados, históricos,
    jogos salvos (<code>~/.local/share</code>). <b>Risco mais alto</b>: é aqui que mais provavelmente
    há algo valioso. Ao excluir, o programa avisa expressamente
    sobre entradas de <i>data</i>.</li>
<li><b>state</b> - estado de execução como logs e históricos
    (<code>~/.local/state</code>).</li>
<li><b>flatpak</b> - dados de aplicativos Flatpak (<code>~/.var/app</code>, uma pasta por
    ID do aplicativo). Contém configurações <i>e</i> dados do usuário do aplicativo; é um resquício somente se
    o aplicativo não estiver mais instalado. Ao excluir, o programa avisa como com
    <i>data</i>.</li>
<li><b>snap</b> - dados de pacotes Snap (<code>~/snap</code>, uma pasta por
    nome do pacote); as mesmas regras de <i>flatpak</i>.</li>
</ul>

<a name="oberflaeche"></a>
<h2>A interface</h2>
<h3>Barra superior</h3>
<ul>
<li><b>Campo de busca</b> - filtra a tabela ao vivo por nome ou categoria.</li>
<li><b>Exibir</b> - escolhe os níveis visíveis: somente resquícios comprovados,
    comprovados + prováveis (padrão) ou todos os candidatos. A seleção vale também
    para a exclusão. A barra de status mostra quantos candidatos há por nível.</li>
<li><b>Selecionar todos os visíveis</b> - marca todas as entradas visíveis no momento conforme
    busca e nível. Entradas protegidas são ignoradas.</li>
</ul>
<h3>Tabela</h3>
<ul>
<li><b>Caixa de seleção</b> - marcar a entrada para exclusão.</li>
<li><b>Nível, Pontuação, Caminho, Categoria, Última modificação, Tamanho, Elementos</b> - um clique
    no título da coluna ordena; se você passar o mouse sobre um
    título, aparece uma breve explicação.</li>
<li>A coluna <b>Caminho</b> mostra o local; caminhos muito longos são encurtados no
    meio, o caminho completo aparece na dica e no campo de detalhes.</li>
<li><b>Linhas cinzas</b> estão protegidas (lista de permissões) e não podem
    ser marcadas.</li>
<li>O <b>clique direito</b> em uma entrada abre o menu: <b>Verificar...</b> e
    <b>Proteger</b>.</li>
</ul>
<h3>Barra lateral</h3>
<ul>
<li><b>Varrer</b> - inicia a busca. Enquanto ela roda, o botão fica
    bloqueado.</li>
<li><b>Verificar entrada...</b> - examina a entrada selecionada a fundo,
    veja <a href="#pruefen">Verificar entradas</a>.</li>
<li><b>Excluir (para a lixeira)</b> - move as entradas marcadas para a
    lixeira. Se nada estiver marcado, a entrada atualmente selecionada é
    usada.</li>
<li><b>Lixeira / Restaurar</b> - abre a visualização da lixeira.</li>
<li><b>Barra de progresso</b> (visível só durante uma varredura) e <b>barra de status</b> - mostram o andamento e o resultado
    da varredura.</li>
<li><b>Selecionadas: n entradas (tamanho)</b> - número e tamanho total das
    entradas marcadas, ou seja, o espaço que vai para a
    lixeira na exclusão.</li>
<li><b>Campo de detalhes</b> - mostra nome, <b>local</b> (pasta) e caminho completo,
    <b>tamanho</b> com o número de itens, nível, pontuação, categoria, última
    modificação e a <b>justificativa</b> da avaliação, por exemplo
    “O nome é 88 % semelhante a um pacote instalado” ou “Desinstalado
    de acordo com o log de pacotes”. Se só consta “Nenhum programa instalado com nome
    parecido encontrado”, nada indica uso.</li>
</ul>

<a name="pruefen"></a>
<h2>Verificar entradas (Verificar...)</h2>
<p>
A pontuação é uma pré-classificação rápida de todas as entradas. Para entradas de que você
não tem certeza, existe uma <b>verificação individual</b> aprofundada. Ela
substitui a verificação manual no terminal (<code>pacman -Qs</code>,
<code>grep</code> no log de pacotes, <code>which</code>, <code>ls -la</code>).
</p>
<p>
<b>Como iniciar:</b> selecione uma entrada e clique em <b>Verificar entrada...</b>, ou
clique direito → <b>Verificar...</b>. A verificação roda em segundo plano; em pastas
muito grandes pode levar alguns segundos.
</p>
<p>
<b>Pesquisar na internet:</b> não sabe o que é uma pasta? Selecione uma entrada e clique em
<b>Pesquisar na internet...</b> (ou clique direito → <b>Pesquisar na internet...</b>). O programa consulta os
repositórios oficiais do Arch e o AUR com o nome da pasta e mostra nome, descrição e links dos resultados.
Também é possível abrir uma pesquisa na web no navegador. <b>Apenas o nome da pasta</b> é enviado - sem
caminhos, sem nomes de arquivo, sem conteúdos - e somente quando você mesmo chama a função. Um pacote
com o mesmo nome é um indício, não uma prova.
</p>
<p>O que é verificado:</p>
<ul>
<li><b>Pacotes instalados</b> (pacman/dpkg/rpm): existe um pacote com exatamente este nome
    ou pacotes com nomes parecidos?</li>
<li><b>Flatpak e Snap</b>: há um aplicativo com este nome instalado?</li>
<li><b>Programa no PATH</b>: existe um programa executável com este nome?</li>
<li><b>Entrada do menu iniciar</b> (arquivo <code>.desktop</code>) com este nome?</li>
<li><b>Log de pacotes</b>: primeira instalação, último evento e - se o
    pacote foi removido por último - a data da desinstalação.</li>
<li><b>Conteúdo da pasta</b>: número de arquivos, tamanho total, as maiores entradas,
    o arquivo mais recente e sua data.</li>
<li><b>Referências em arquivos de configuração</b>: arquivos de configuração costumam citar
    caminhos do sistema do programa, como <code>/usr/bin/foo</code> ou
    <code>/opt/foo</code>. Se esses caminhos não existem mais, é um
    forte indício de resquício. Caminhos existentes, por outro lado, não dizem nada
    (<code>/usr/bin/env</code> sempre existe) e só são mencionados de forma
    neutra. São lidos até 150 arquivos de texto pequenos.</li>
<li><b>Processos em execução</b>: há um processo com este nome em execução, ou algum deles
    tem arquivos ou sua pasta de trabalho nesta pasta? Então a entrada
    está em uso no momento. (Só podem ser verificados os seus próprios processos.)</li>
</ul>
<p>
Cada achado é marcado em cores como <b>A favor</b> (resquício), <b>Mais a favor</b>,
<b>Mais contra</b>, <b>Contra</b> ou <b>Info</b>. No alto
há uma <b>avaliação geral</b>:
</p>
<ul>
<li><b>Melhor manter</b> - pelo menos uma prova forte de uso atual
    (pacote instalado, Flatpak, programa no PATH, entrada do menu iniciar, processo
    em execução).</li>
<li><b>Indica fortemente um resquício</b> - provas de desinstalação ou de
    caminhos do sistema ausentes, e nada indica uso.</li>
<li><b>Indica mais um resquício</b> - apenas sinais fracos (nenhum pacote
    correspondente, sem alterações há muito tempo).</li>
<li><b>Misto / Incerto</b> - sinais contraditórios ou insuficientes.</li>
</ul>
<p>
A avaliação é um <b>auxílio à decisão, não uma garantia</b>. Com o
botão <b>Abrir pasta</b> você vê o conteúdo no gerenciador de arquivos.
</p>
<p>
Há ainda o <b>teste prático</b>: exclua (para a lixeira) e faça
uma nova varredura depois de alguns dias. Se uma pasta reaparecer sozinha,
um programa a criou de novo - ela não era órfã, e você pode
trazê-la de volta da lixeira.
</p>

<a name="schutz"></a>
<h2>Proteção, lista de permissões e lista de bloqueio</h2>
<p>
Com um <b>clique direito → “Proteger (adicionar à lista de permissões)”</b> você coloca o
nome da pasta na <b>lista de permissões</b>. Entradas protegidas
</p>
<ul>
<li>são exibidas em cinza,</li>
<li>não podem ser marcadas e são ignoradas por “Selecionar todos os visíveis”,</li>
<li>são <b>sempre</b> recusadas na exclusão - não importa o quão alta seja a pontuação.</li>
</ul>
<p>
A lista de permissões é salva no <a href="#config">arquivo de configuração</a>
e vale também para todas as varreduras futuras. O nome da pasta é comparado em
minúsculas; uma proteção para <code>Steam</code> vale, portanto, independentemente de
em qual pasta de varredura a entrada esteja.
</p>
<p>
A <b>lista de bloqueio</b> é a contrapartida: nomes nela podem ser processados na exclusão mesmo
que seu nível esteja oculto na exibição atual. Ela só pode
ser mantida à mão no arquivo de configuração. A lista de permissões sempre
tem precedência sobre a lista de bloqueio.
</p>

<a name="loeschen"></a>
<h2>Excluir e restaurar</h2>
<p>
<b>Excluir aqui significa: mover para a lixeira.</b> O programa não exclui
nada definitivamente. O procedimento:
</p>
<ol>
<li>Cada entrada selecionada é verificada contra as regras de proteção (lista de permissões,
    lista de bloqueio, nível de exibição escolhido). Entradas recusadas são listadas e
    ignoradas.</li>
<li>Para as demais aparece uma <b>caixa de confirmação</b> com o número,
    o tamanho total e os caminhos com o nível (os primeiros 15). Só depois de “Sim” acontece
    alguma coisa; “Não” vem pré-selecionado. Se a seleção contiver entradas de <i>data</i>,
    aparece um claro <b>aviso</b> com o tamanho, assim como para
    entradas “Incerto”.</li>
<li>As entradas são movidas para a <b>lixeira conforme o padrão Freedesktop</b>
    (<code>~/.local/share/Trash</code>). De cada entrada é guardado o
    caminho original. Se a lixeira já tiver uma entrada
    com o mesmo nome, um contador é anexado automaticamente.</li>
<li>Depois a barra de status mostra um resumo, inclusive de eventuais
    erros.</li>
</ol>
<p>
Em <b>Lixeira / Restaurar</b> você vê as entradas excluídas com a
data de exclusão. Selecione uma ou mais (Ctrl / Shift) e clique em
<b>Restaurar</b>: elas voltam ao <b>local original</b>.
Se lá já existir algo com o mesmo nome, <b>nada é
sobrescrito</b> - a entrada fica na lixeira e você recebe uma
mensagem de erro. Quando tiver certeza de que não precisa mais de algo, você esvazia
a lixeira como de costume pelo gerenciador de arquivos - só então o
espaço é realmente liberado.
</p>

<a name="config"></a>
<h2>Arquivo de configuração</h2>
<p>
As configurações ficam em <code>~/.config/orphan-detector/config.toml</code>.
Se o arquivo não existir ou não puder ser lido, os valores padrão são usados.
Versões anteriores se chamavam <i>orphan-cleaner</i> e guardavam o arquivo em
<code>~/.config/orphan-cleaner/</code>. Na primeira inicialização, se ainda não houver nada
no novo local, ele é <b>copiado</b> automaticamente - lista de permissões e
configurações são mantidas, a pasta antiga permanece inalterada e não é
varrida.
Exemplo:
</p>
<pre>
dry_run = true
confirm_delete = true
default_view = "likely"
language = "pt_BR"
appimage_dirs = ["~/Programas"]
whitelist = ["steam", "wine"]
blacklist = []
</pre>
<ul>
<li><code>default_view</code> - nível de exibição ao iniciar o programa:
    <code>"confirmed"</code> (somente comprovados), <code>"likely"</code> (comprovados +
    prováveis, padrão) ou <code>"all"</code>. A seleção no programa
    vale para a sessão atual.</li>
<li><code>language</code> - idioma da interface:
    <code>"de"</code>, <code>"en"</code>, <code>"fr"</code>, <code>"it"</code>,
    <code>"es"</code> ou <code>"pt_BR"</code>. É definido no menu
    <i>Idioma</i> e salvo automaticamente.</li>
<li><code>appimage_dirs</code> - pastas adicionais em que ficam seus arquivos
    AppImage, por exemplo <code>["~/Programas"]</code>. As pastas padrão
    (veja <a href="#erkennung">Reconhecimento</a>) são sempre examinadas.</li>
<li><code>min_delete_score</code> / <code>max_delete_score</code> - vêm do
    antigo controle de pontuação e não são mais usados; arquivos antigos com estas
    linhas continuam funcionando.</li>
<li><code>whitelist</code> - nomes que nunca são excluídos. Também é preenchida por
    “Proteger” no menu do clique direito.</li>
<li><code>blacklist</code> - nomes que podem ser excluídos independentemente do
    nível de exibição.</li>
<li><code>dry_run</code> e <code>confirm_delete</code> são opções de segurança
    da configuração.</li>
</ul>
<p>
Valores fora de 0-100 (por exemplo de uma versão antiga) são automaticamente redefinidos para os
valores padrão ao carregar.
</p>

<a name="konsole"></a>
<h2>Modos de console</h2>
<p>Sem argumentos, <code>python orphan_detector.py</code> inicia a interface
gráfica. Para scripts e testes existem também modos de console puros que
não excluem nada:</p>
<ul>
<li><code>python orphan_detector.py --report</code> - relatório de texto com resumo
    (número por nível) e as 20 primeiras entradas com nível, pontuação e justificativa.</li>
<li><code>python orphan_detector.py --json</code> - todos os resultados como JSON.</li>
<li><code>--limit N</code> - limita a saída aos primeiros N resultados.</li>
<li><code>python orphan_detector.py --verify ~/.config/foo</code> - verifica uma
    única pasta a fundo (como <b>Verificar...</b> na GUI) e mostra o
    resultado como texto.</li>
<li><code>python orphan_detector.py --version</code> - mostra o número da versão.</li>
</ul>

<a name="grenzen"></a>
<h2>Limites e cuidados</h2>
<ul>
<li><b>É uma heurística.</b> A pontuação se baseia em nomes, no log de pacotes e
    na data de modificação, não no conteúdo. Uma pontuação alta significa “nada
    do que está instalado corresponde ao nome” - não “sem importância”. Programas
    que guardam seus dados com um nome incomum podem ser avaliados por engano
    muito alto.</li>
<li><b>Não instalado não significa inútil.</b> Programas instalados manualmente ou
    compilados por conta própria que não constam em nenhum gerenciador de pacotes nem no
    <code>PATH</code> não são reconhecidos como instalados. AppImages só são encontrados se
    o arquivo estiver em uma das pastas examinadas (veja <code>appimage_dirs</code>).
    Os dados de outros programas aparecem, do contrário, como “órfãos”.</li>
<li><b>Fontes reconhecidas:</b> o gerenciador de pacotes da distribuição (pacman, dpkg ou rpm), Flatpak, Snap, arquivos AppImage,
    entradas de desktop e <code>PATH</code>. Outros sistemas de pacotes (por exemplo caches
    de helpers do AUR, Nix, Homebrew) não são considerados separadamente, desde que seus
    programas não sejam visíveis por entradas de desktop ou pelo <code>PATH</code>.</li>
<li><b>Distribuições suportadas:</b> Arch (também Manjaro, EndeavourOS, CachyOS ...), Debian (também Ubuntu, Linux Mint, Pop!_OS ...), Fedora (também RHEL, Rocky, AlmaLinux ...) e openSUSE/SLES. A família é detectada a partir de <code>/etc/os-release</code> e determina a consulta de pacotes (<code>pacman</code>, <code>dpkg</code>, <code>rpm</code>), o log de pacotes e as fontes da pesquisa online (Arch/AUR ou Repology). Em outras distribuições (por exemplo NixOS ou Void) não há lista de pacotes: só contam Flatpak, Snap, entradas de desktop e <code>PATH</code>, e a pontuação é menos significativa. Os formatos de log do Fedora (dnf) e do openSUSE (zypp) foram testados apenas de forma limitada; se um log não puder ser lido, o programa continua sem essa prova.</li>
<li><b>Somente o nível superior</b> das pastas de varredura é avaliado. Em
    <code>~/.var/app</code> e <code>~/snap</code> é uma pasta por aplicativo;
    suas subpastas não são examinadas individualmente.</li>
<li><b>Dados e jogos salvos:</b> verifique com especial cuidado as entradas da categoria <i>data</i>
    antes de excluir - ali costumam estar coisas que não podem ser
    recriadas.</li>
<li><b>Log de pacotes:</b> ele só conhece pacotes instalados pelo gerenciador de pacotes,
    e só até onde o log retroage (se foi apagado ou
    rotacionado, faltam desinstalações mais antigas). Um pacote que apenas foi <i>renomeado</i>
    aparece ali como “removido” - por isso o programa não eleva a pontuação em
    nomes muito parecidos.</li>
<li><b>Verificar...</b> é um auxílio à decisão: mesmo com a avaliação “Indica
    fortemente um resquício”, na dúvida olhe o conteúdo.</li>
<li><b>Antes de excluir</b>, confira sempre a lista na caixa de confirmação. Na
    dúvida: proteja primeiro, decida depois - ou exclua e desfaça com
    a restauração.</li>
</ul>

<a name="pakete"></a>
<h2>Pacotes órfãos</h2>
<p>Além da busca no diretório pessoal, o programa pode encontrar e remover
<b>pacotes órfãos</b>: pacotes instalados como dependência de que nada mais precisa.
Abra em <i>Pacotes órfãos...</i> ou pelo botão de mesmo nome. Disponível
apenas em distribuições que usam pacman.</p>
<p>Como remover pacotes exige direitos de administrador e não pode ser desfeito por uma
lixeira, aplicam-se regras mais rígidas:</p>
<ol>
<li><b>Dois níveis.</b> <i>Órfão seguro</i>: nada precisa do pacote, nem de forma opcional.
    <i>Necessário apenas de forma opcional</i>: um programa instalado o usa para um recurso
    extra (p. ex. suporte a GPU). Esses pacotes ficam ocultos, nunca vêm pré-selecionados e
    precisam ser exibidos deliberadamente. Pacotes externos (AUR) são marcados e também não
    vêm pré-selecionados.</li>
<li><b>Verificação detalhada.</b> Ao selecionar, o programa mostra descrição, tamanho,
    motivo da instalação e quem requer o pacote ou o usa de forma opcional.</li>
<li><b>Cascata (opção).</b> Por padrão, remove-se exatamente o que está marcado. Com "Remover também as dependências que não são mais necessárias", saem também as dependências de que depois nada precisa <i>estritamente</i> - o uso opcional não conta, então toda uma pilha (p. ex. ROCm) pode sumir. A simulação mostra isso antes.</li>
<li><b>Simulação.</b> Antes da remoção, calcula-se o que <i>realmente</i> desapareceria,
    incluindo dependências que se tornam desnecessárias. Se um pacote instalado
    explicitamente ou do núcleo do sistema fosse afetado, a remoção é recusada.</li>
<li><b>Confirmação.</b> Você vê a lista, os avisos e o comando exato e precisa confirmar
    explicitamente.</li>
<li><b>Backup e restauração.</b> A lista é salva antes
    (<code>~/.local/state/orphan-detector/removed-packages/</code>). <i>Restaurar...</i>
    instala os pacotes novamente, marcados como dependências; os externos só se o arquivo
    ainda estiver no cache de pacotes.</li>
<li><b>Verificação final.</b> Depois, o programa confere se os pacotes realmente sumiram e
    oferece um novo escaneamento para achar restos no diretório pessoal.</li>
</ol>
<p>Para apenas ver, sem alterar nada: <code>orphan_detector.py --packages</code>.</p>

<a name="faq"></a>
<h2>Perguntas frequentes</h2>
<p><b>Por que a tabela mostra poucas entradas após a varredura?</b><br>
Por padrão ficam visíveis “Comprovados + prováveis”. Escolha no alto em
<b>Exibir</b> “Todos os candidatos” para ver também as entradas incertas. A
barra de status informa o número de entradas por nível. Atenção: a seleção vale também
para a exclusão - com “Todos os candidatos” você deve verificar cada entrada com
especial cuidado.</p>

<p><b>Posso excluir “Órfão comprovado” sem preocupação?</b><br>
É o nível mais seguro, mas não uma garantia. “Órfão” só significa: não pertence mais a
nenhum programa instalado. A pasta ainda pode conter dados que
você quer manter - principalmente em <i>data</i>. A lixeira torna os erros
corrigíveis.</p>

<p><b>Por que uma entrada é “Incerto”?</b><br>
O campo de detalhes informa os motivos: por exemplo modificado nos últimos 30 dias,
em execução, uma entrada de inicialização automática aponta para um programa
existente ou o nome é muito parecido com o de um pacote instalado. Com
<b>Verificar...</b> você pode examinar isso mais de perto.</p>

<p><b>Um programa que uso aparece como “órfão”. O que fazer?</b><br>
Clique direito → “Proteger”. O nome vai para a lista de permissões e nunca mais é
sugerido para exclusão.</p>

<p><b>Uma pasta de um programa desinstalado não está na lista.</b><br>
Então o programa encontrou uma correspondência certa, por exemplo porque existe um pacote de nome
parecido, uma entrada de desktop ou um arquivo no <code>PATH</code>,
ou porque o nome aparece como parte de um nome instalado. Essas
entradas são ocultadas de propósito para não sugerir nada importante.</p>

<p><b>A exclusão é definitiva?</b><br>
Não. Tudo vai primeiro para a lixeira e pode ser recuperado por
“Lixeira / Restaurar” até você esvaziar a lixeira.</p>

<p><b>A varredura demora muito.</b><br>
Para cada entrada o tamanho é calculado recursivamente. Em pastas muito grandes
(por exemplo caches com muitos arquivos) isso pode demorar. A varredura roda em
segundo plano, a interface continua utilizável.</p>

<p><b>Onde vejo por que uma entrada foi avaliada assim?</b><br>
No campo de detalhes à direita (seção “Justificativa”), depois de clicar na entrada na
tabela.</p>

<p><b>Como posso verificar um resultado?</b><br>
Selecione a entrada e clique em <b>Verificar entrada...</b> (ou clique direito →
Verificar...). O programa então consulta pacotes, log de pacotes, processos em execução,
conteúdo da pasta e referências em arquivos de configuração e dá uma
avaliação. Detalhes na seção <a href="#pruefen">Verificar entradas</a>.</p>

<p><b>Por que uma entrada diz “modificado recentemente” e a pontuação é
mais baixa que o esperado?</b><br>
Foi gravado um arquivo nessa pasta há pouco tempo. Isso indica
uso atual e reduz a pontuação. Se o pacote foi desinstalado de acordo com o log de pacotes
antes e a pasta não foi modificada depois, o
desconto não se aplica.</p>

<p><b>Como mudo o idioma?</b><br>
Menu <i>Idioma</i>. A mudança vale imediatamente e é
lembrada.</p>

<p><b>Meu programa AppImage aparece como “órfão”.</b><br>
O programa só encontra arquivos AppImage nas pastas usuais. Se o seu arquivo estiver
em outro lugar, adicione a pasta em <code>appimage_dirs</code> no
<a href="#config">arquivo de configuração</a> - ou proteja a entrada com
clique direito → “Proteger”.</p>

<p><b>Por que o programa mostra pastas de <code>~/.var/app</code> ou <code>~/snap</code>?</b><br>
É ali que ficam os dados dos aplicativos Flatpak e dos pacotes Snap. Se o aplicativo for
desinstalado, a pasta muitas vezes permanece. A categoria se chama <i>flatpak</i>
ou <i>snap</i>; elas podem conter dados do usuário, por isso o programa avisa ao
excluir.</p>
"""
