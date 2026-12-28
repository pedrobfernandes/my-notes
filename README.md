# My Notes

**My Notes** é uma aplicação desktop para Linux, desenvolvida em Python e GTK 4, destinada à criação e organização de notas e how-tos.

A aplicação permite escrever notas em Markdown, organizá-las através de tags, marcar favoritas, pesquisar, visualizar o conteúdo formatado e exportar notas para PDF.

O objetivo é oferecer uma aplicação simples, prática e integrada no ambiente de trabalho Linux com GTK.

## 📸 Screenshots

### Janela principal

![Janela principal](screenshots/img-01.png)

### Editar

![Edição](screenshots/img-04.png)

### Gerir etiquetas

![Gerir etiquetas](screenshots/img-06.png)

### Tema escuro

![Tema escuro](screenshots/img-02.png)

## Funcionalidades

- Criar, editar e eliminar notas.
- Escrever notas utilizando Markdown.
- Acesso à documentação de Markdown do GitHub diretamente a partir das janelas de criação e edição de notas.
- Alternar entre o modo de edição e a pré-visualização.
- Tema claro e escuro — permite alternar entre temas na área de visualização das notas, guardando a preferência para as próximas utilizações.
- **Suporte a dois idiomas** — Interface disponível em português e inglês, com deteção automática do idioma através da variável de ambiente `LANG`.
- Organizar notas através de tags.
- Pesquisar notas pelo título.
- Filtrar notas por tags.
- Marcar notas como favoritas.
- Exportar notas para PDF.
- Criar backups da base de dados.
- Restaurar notas e tags a partir de backups.
- Eliminar todas as notas e tags.
- Realçar automaticamente blocos de código.
- Atalhos de teclado para operações comuns.

## Tecnologias utilizadas

- **Python 3** — linguagem de programação.
- **GTK 4** — interface gráfica.
- **PyGObject** — integração entre Python e GTK.
- **WebKitGTK 6.0** — apresentação do conteúdo Markdown.
- **SQLite3** — armazenamento de notas e tags.
- **markdown-it-py** — conversão de Markdown para HTML.
- **Highlight.js** — realce de sintaxe nos blocos de código.

## Dependências

Antes de instalar a aplicação, é necessário ter as seguintes dependências disponíveis no sistema:

- Python 3.
- GTK 4.
- PyGObject — integração entre Python e GTK. com suporte a GTK 4.
- WebKitGTK 6.0.
- markdown-it-py.

Os nomes dos pacotes podem variar consoante a distribuição Linux utilizada. Consulta os repositórios e a documentação da tua distribuição para instalar as dependências correspondentes.

O markdown-it-py é uma dependência Python e pode ser instalado através do pip, caso ainda não esteja disponível no ambiente Python utilizado pela aplicação:

```bash
pip install markdown-it-py
```

Em algumas distribuições Linux, poderá ser necessário utilizar o ambiente Python do sistema ou um ambiente virtual, dependendo das políticas de gestão de pacotes da distribuição.

Os ficheiros necessários do Highlight.js já estão incluídos no projeto, juntamente com a respetiva licença BSD 3-Clause.

**Nota:** o instalador do My Notes não verifica nem instala dependências automaticamente. Estas devem ser instaladas antes de executar a aplicação.

## Instalação

O My Notes foi preparado para ser instalado no diretório pessoal do utilizador, sem necessidade de permissões de administrador (`root`).

1. Obtém o código do projeto através do GitHub.
2. Abre um terminal e entra na pasta `dist`:

```bash
cd my-notes/dist
```

3. Torna o instalador executável:

```bash
chmod +x install.sh
```

4. Executa a instalação:

```bash
./install.sh
```

O instalador prepara automaticamente os ficheiros e os atalhos necessários.

### Localização dos ficheiros

A aplicação é instalada nos seguintes diretórios:

| Conteúdo | Localização |
|---|---|
| Ficheiros da aplicação | `~/.local/share/my-notes-app/` |
| Dados e base de dados | `~/.local/share/my-notes/` |
| Lançador | `~/.local/bin/my-notes` |
| Desinstalador | `~/.local/bin/uninstall-my-notes` |
| Atalho de aplicações | `~/.local/share/applications/` |
| Ícone | `~/.local/share/icons/hicolor/256x256/apps/` |

Depois da instalação, o My Notes fica disponível no menu de aplicações do ambiente de trabalho.

Também pode ser iniciado através do terminal:

```bash
my-notes
```

## Utilização

A interface principal disponibiliza as operações mais comuns:

- **Nova:** cria uma nota.
- **Editar:** abre a nota selecionada para edição.
- **Eliminar:** elimina a nota selecionada.
- **Filtrar:** permite filtrar notas através das tags.
- **Mais ações:** disponibiliza a gestão de tags, backup, restauro e eliminação de todas as notas.

### Markdown

As notas podem ser escritas utilizando a sintaxe Markdown.

A aplicação disponibiliza uma pré-visualização do conteúdo formatado, incluindo tabelas, listas, ligações, blocos de código e outros elementos Markdown.

Os blocos de código incluem realce de sintaxe e uma opção para copiar o respetivo conteúdo.

Está também disponível um botão de ajuda que abre a documentação de Markdown do GitHub no navegador predefinido do sistema.

### Favoritos

As notas podem ser marcadas como favoritas. Estas aparecem no início da lista, antes das restantes notas.

### Exportação para PDF

É possível exportar a nota selecionada para PDF através da opção **Exportar PDF**.

### Backup e restauro

A aplicação permite criar backups da base de dados num ficheiro ZIP.

Durante o restauro, é criado automaticamente um backup de segurança da base de dados existente antes da substituição dos dados.

## Armazenamento dos dados

As notas e as tags são armazenadas localmente numa base de dados SQLite.

A localização dos dados é:

```text
~/.local/share/my-notes/
```

Os dados são independentes dos ficheiros da aplicação.

Isto significa que desinstalar o My Notes não elimina as notas nem os backups existentes.

## Desinstalação

Para desinstalar o My Notes, executa no terminal:

```bash
uninstall-my-notes
```

O desinstalador remove os ficheiros da aplicação, os atalhos e o ícone.

**As notas e os backups são preservados**, mesmo depois da desinstalação.

Se voltares a instalar a aplicação, os dados existentes continuam disponíveis.

## Desenvolvimento

O código-fonte está organizado em módulos Python, separando a interface gráfica, a gestão das notas, a base de dados, os backups, a apresentação Markdown e outras funcionalidades.

A estrutura permite desenvolver e melhorar a aplicação de forma modular, sem concentrar toda a lógica num único ficheiro.

A pasta `dist/` contém os ficheiros preparados para distribuição e instalação.

## Ambiente de desenvolvimento

O My Notes foi desenvolvido e testado em:

- MX Linux 25.3 (Ambiente XFCE).
- Python 3.13.5.
- GTK 4.18.6.
- PyGObject 3.50.0
- WebKitGTK 6.0.

A aplicação destina-se a ambientes Linux com suporte para GTK 4 e WebKitGTK 6.0.
