# Camada 2 — Contratação pública: integração com a plataforma

*Versão 0.1 · Junho 2026*

## O que foi acrescentado

Uma vertente de **despesa/contratação pública** para a camada de transparência municipal, complementar à vertente de deliberações descrita em [concelhos.md](concelhos.md). Onde `concelhos.md` cobre *o que os órgãos decidem* (atas, votações), esta vertente cobre *para onde vai o dinheiro* (contratos), com indicadores de risco e cruzamento com fundos europeus.

Entregáveis:

- `app/contratos.html` — página gerada, auto-contida, no tema da plataforma.
- `app/template_contratos.html` — template (fonte) com placeholder `__DATA__`.
- `etl/build_contratos.py` — gerador (espelha `etl/build_app.py`).
- `etl/contratos/` — pipeline de dados (normalização, indicadores, cruzamento, SQLite).
- `data/processed/contratos_2026.json` — dados processados que alimentam a página.
- `democracy_contratos_2026.sqlite` — base analítica completa (consulta SQL).

## Avaliação da integração com o UI

A integração é **boa e de baixo atrito**, porque a página seguiu as convenções existentes em vez de introduzir um padrão novo:

- **Mesmo modelo de geração:** `template_*.html` com placeholders → `build_*.py` injeta os dados processados → `app/*.html`. Idêntico ao fluxo `template.html`/`build_app.py` da camada 1.
- **Mesma identidade visual:** reutiliza a paleta do template parlamentar (verde `--acc:#1f6f54`, header `#10241c`, cartões e tabelas com os mesmos tokens CSS).
- **Sem dependências externas:** os gráficos são HTML/CSS/SVG inline (barras), sem CDN — coerente com o princípio "abre direto no browser, sem servidor". *(O `dashboard_contratos_2026.html` na raiz usa Chart.js via CDN; é uma versão standalone para análise, não a versão integrada.)*
- **Mesma estrutura de pastas:** dados em `data/processed/`, ETL em `etl/`, página em `app/`.

Pontos em que a integração ainda não está completa, com a ação concreta:

1. **Navegação entre páginas.** As páginas `index.html`, `evolucao.html` e `contratos.html` ainda não se ligam entre si. Ação mínima: acrescentar uma barra de navegação no `<header>` dos templates. Exemplo a colocar em `app/template.html`, `app/template_evolucao.html` e `app/template_contratos.html`:

   ```html
   <nav class="nav">
     <a href="index.html">Parlamento</a>
     <a href="evolucao.html">Evolução</a>
     <a href="contratos.html">Contratação</a>
   </nav>
   ```

   Como o `index.html` é gerado, basta editar o template e correr `python3 etl/build_app.py L17`.

2. **INE per-capita por concelho.** A tabela `concelho_contratos` (e a coluna €/habitante na página) está pronta mas por preencher. Falta a população residente por município (INE, Censos 2021). A junção é trivial (`concelho` → `população`); o que falta é o ficheiro: obter o indicador correto da API do INE (`smi.ine.pt` para o código do indicador de população residente por município) ou o CSV dos Censos 2021, gravar em `data/raw/ine_pop_municipio.csv` e fazer `UPDATE concelho_contratos SET populacao_ine=..., valor_per_capita=valor_total/populacao_ine`. Não foi preenchido com valores estimados para não comprometer o rigor.

3. **Configuração de fontes.** Os URLs dos contratos e do PT2030 deviam passar para `etl/config.py` (como já acontece com os JSON da AR), centralizando as fontes oficiais.

4. **Atualização.** Os contratos BASE atualizam **quinzenalmente**; o PT2030 mensalmente. Recomenda-se uma tarefa agendada que volte a correr o pipeline e regenere `contratos.html`.

5. **Camada 3 (participação).** A base SQLite dos contratos é independente da BD de `participacao/`; se se quiser que propostas cidadãs referenciem contratos concretos, é preciso uma chave partilhada (por exemplo `idcontrato`).

## O que a página mostra (2026, ano em curso)

Visão geral, sinais de risco (proximidade de limiares legais; possível fracionamento), cruzamento com Portugal 2030 e despesa por concelho. Números verificados:

- 95.955 contratos · 8.450.621.151,57 € (deduplicado) · 3.213 entidades · 18.222 fornecedores.
- Ajuste direto: 40.601 contratos = 1.396.241.706,62 € (16,5% do valor).
- 3.613 contratos a 95–100% de um limiar legal; 681 pares com sinal de fracionamento.
- 1.102 fornecedores (6,0% dos que têm NIF válido) são também beneficiários do Portugal 2030 — €625M em contratos e €619M de fundo PT2030 pago concentrados nessas entidades.

## Caveats

Os indicadores são **sinais para investigação**, não prova de irregularidade. Fornecedores com NIF não divulgado (`-`) são excluídos do cruzamento por NIF. Fontes: Portal BASE/IMPIC e Portugal 2030/AD&C via [dados.gov.pt](https://dados.gov.pt/) (domínio público), a citar sempre.
